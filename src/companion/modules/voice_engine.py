"""Voice Engine — Phase 6: offline wake-word, speech recognition, TTS.

Responsibilities (Module 5 per PRD §15.2):
- Wake-word detection: Whisper-based continuous listener that triggers on
  "hey shubh" (or any configurable phrase). No external model needed beyond
  the already-loaded faster-whisper model.
- Speech recognition: faster-whisper (local Whisper, GPU-accelerated).
- Text-to-speech: piper-tts (local neural TTS, offline).
- Run every audio operation in background daemon threads.
- Emit callbacks so the Qt UI and character animations stay in sync.

Design decisions (TD-011 update):
- Wake phrase: "hey shubh" — detected by running faster-whisper tiny on 2-second
  rolling audio windows. No separate model or training required. The same Whisper
  instance used for STT is reused for wake detection (loaded once, shared).
- Wake-phrase matching is fuzzy (lowercase substring + edit-distance fallback)
  so minor pronunciation variation ("hey shub", "hey shuba") still triggers.
- After wake detection: 8-second capture window ends on 1.5 s trailing silence.
- STT: faster-whisper tiny, CUDA/int8 (RTX 3050), CPU/int8 fallback.
- TTS: piper-tts en_US-ryan-medium, in-memory PCM via io.BytesIO → sounddevice.
- Push-to-talk: ChatPanel calls start_listening() directly (bypasses wake detection).
- All subsystems fail independently — TTS failure does not break STT.
"""

from __future__ import annotations

import io
import logging
import os
import queue
import re
import site
import threading
import time
from pathlib import Path
from typing import Callable

import numpy as np

logger = logging.getLogger("companion.voice_engine")

# ---------------------------------------------------------------------------
# Configuration defaults
# ---------------------------------------------------------------------------

WHISPER_MODEL_SIZE = "tiny"
WHISPER_DEVICE     = "cuda"
WHISPER_COMPUTE    = "int8"

PIPER_VOICE        = "en_US-ryan-medium"

SAMPLE_RATE        = 16000   # Hz — Whisper standard
CHANNELS           = 1
DTYPE              = "int16"

# Wake-word detection
WAKE_PHRASE        = "hey shubh"      # primary trigger phrase
WAKE_PHRASE_ALT    = ["hey shub", "hey shuba", "hey sub"]   # accepted variants
WAKE_WINDOW_SEC    = 3.0              # audio window fed to Whisper for detection
WAKE_STRIDE_SEC    = 0.45             # how often the window slides
# NOTE: No initial prompt for wake OR command STT. Prompting with phrase lists
# like "Hey Shubh." or "Commands: open YouTube..." caused Whisper to hallucinate
# "Hey Shubh." / "YouTube." / "YouTube open Spotify." on quiet or noisy audio.
COMMAND_MODEL      = "small.en"       # strong English/Indian-English accuracy on RTX 3050 (~0.6 GB VRAM)
FALLBACK_COMMAND_MODEL = "base.en"
COMMAND_PROMPT: str | None = None

# Post-wake recording
RECORD_SECONDS          = 8      # max recording after wake word
SILENCE_THRESHOLD_RMS   = 300    # minimum RMS below this = silence
SILENCE_DURATION        = 1.2    # seconds of silence to end recording
SPEECH_RMS_GATE         = 0.018  # fallback RMS gate if Silero VAD is unavailable
WAKE_RING_WAIT          = 0.9    # seconds to check wake window for a one-breath command

PIPER_MODELS_DIR = Path(__file__).resolve().parents[3] / "data" / "piper_models"


def _enable_cuda_dlls() -> None:
    """Add pip-installed NVIDIA DLL folders so Whisper can use the GPU.

    CTranslate2 loads cuBLAS/cuDNN by name. The DLLs come from the optional
    nvidia-cublas-cu12 and nvidia-cudnn-cu12 packages in the venv; adding
    their folders to PATH before the first load makes CUDA work on Windows.
    """
    if os.name != "nt":
        return
    roots: list[str] = []
    try:
        roots.extend(site.getsitepackages())
    except Exception:
        pass
    try:
        roots.append(site.getusersitepackages())
    except Exception:
        pass
    dirs: list[str] = []
    for sp in roots:
        nv = Path(sp) / "nvidia"
        if not nv.is_dir():
            continue
        for sub in nv.iterdir():
            for candidate in (sub / "bin", sub / "lib"):
                if candidate.is_dir():
                    dirs.append(str(candidate))
    if not dirs:
        return
    for d in dirs:
        try:
            os.add_dll_directory(d)  # type: ignore[attr-defined]
        except (AttributeError, OSError):
            pass
    os.environ["PATH"] = os.pathsep.join(dirs) + os.pathsep + os.environ.get("PATH", "")


def _synthesise_pcm(voice, text: str) -> bytes:
    """Synthesise *text* to 16-bit PCM bytes using a PiperVoice instance.

    piper-tts >= 1.9 exposes ``voice.synthesize(text)`` which yields
    AudioChunk objects with an ``audio_int16_bytes`` property.
    """
    parts: list[bytes] = []
    for chunk in voice.synthesize(text):
        audio = getattr(chunk, "audio_int16_bytes", None)
        if audio is None and hasattr(chunk, "audio_int16_array"):
            audio = chunk.audio_int16_array.tobytes()
        if audio:
            parts.append(audio)
    return b"".join(parts)


def _has_speech(
    audio: np.ndarray,
    *,
    threshold: float = 0.45,
    min_speech_ms: int = 120,
) -> bool:
    """Return True when *audio* (mono float32, 16 kHz) contains human speech.

    Uses faster-whisper's bundled Silero VAD to block ambient noise/music from
    reaching Whisper (which otherwise hallucinates looping text continuously).
    Falls back to a simple RMS threshold if Silero VAD is unavailable.
    """
    if audio.size == 0:
        return False
    rms = float(np.sqrt(np.mean(audio * audio)))
    if rms < 0.004:
        return False
    try:
        from faster_whisper.vad import VadOptions, get_speech_timestamps

        opts = VadOptions(
            threshold=threshold,
            min_speech_duration_ms=min_speech_ms,
            min_silence_duration_ms=200,
        )
        segments = get_speech_timestamps(audio, opts)
        return bool(segments)
    except Exception as exc:
        logger.debug("Silero VAD unavailable (%s); falling back to RMS gate.", exc)
        return rms >= SPEECH_RMS_GATE


# ---------------------------------------------------------------------------
# Fuzzy phrase matcher
# ---------------------------------------------------------------------------

# Words Whisper commonly produces for "shubh" only. Loose sound-alikes
# like "sup", "ssup", "shup" are NOT wake words: "hey sup" is normal
# speech and must never wake the companion.
_WAKE_WORDS = {
    "shubh", "shub", "shuba", "shubha", "shubham", "shubhu", "shubhi",
    "shubam", "shubb", "shubba", "shoob", "subh", "sub", "subha", "shoobh",
    "shoop", "chub", "jub",
}
# Only clear call words count before the name. Small words like "a" or "ok"
# are left out so normal speech cannot trigger the assistant.
_HEY_TOKENS = {"hey", "hay", "hi", "hello"}
_WAKE_ROOTS = ("shub", "subh", "shoob")
_WAKE_SKELETONS = {"shb", "shbh", "shv"}


def _wake_token(word: str, require_hey: bool = False) -> bool:
    """Return True when *word* sounds like the name "shubh"."""
    w = re.sub(r"[^a-z]", "", word.lower())
    if not w or len(w) > 12:
        return False
    if w in _WAKE_WORDS:
        return True
    if w.startswith(_WAKE_ROOTS) or "shub" in w or "subh" in w:
        return True
    # Consonant skeleton: shubh -> shb, shove -> shv, shubler -> shblr
    skeleton = "".join(ch for ch in w if ch not in "aeiouy")
    if skeleton in _WAKE_SKELETONS:
        return True
    # Short, conservative edit-distance fallback only beside a clear hey-like
    # call word. This catches common Whisper substitutions such as
    # "shove", "shub", "shuv", "shoob", and "shupa" without matching a bare
    # name or a normal word on its own.
    if require_hey:
        for known in ("shubh", "shub", "shuba", "shubha", "shoobh", "subh"):
            if _edit_distance(w, known) <= 1:
                return True
    return False


def _wake_match_index(tokens: list[str]) -> int | None:
    """Return index of the wake-name token in *tokens*, or None."""
    for i, token in enumerate(tokens):
        prev = tokens[i - 1] if i > 0 else ""
        if _wake_token(token):
            return i
        if prev in _HEY_TOKENS and _wake_token(token, require_hey=True):
            return i
    return None


def _phrase_detected(transcript: str, phrase: str, alts: list[str]) -> bool:
    """Return True if transcript contains a hey-like word + name (like Alexa).

    A bare "shubh" is not enough: the wake phrase needs a leading call word
    so normal speech that mentions the name does not start listening.
    """
    t = transcript.lower().strip()
    if not t:
        return False
    words = re.findall(r"[a-z']+", t)
    # Alexa-style: a hey-like token immediately before a shubh-like token.
    # The name token must look or sound like "shubh" (strict). No fuzzy
    # edit-distance window, because that fired on normal sentences.
    for i in range(len(words) - 1):
        if words[i] in _HEY_TOKENS and _wake_token(words[i + 1], require_hey=True):
            return True
    # Fused mishearings like "Payshub" or "Heysub".
    for word in words:
        for hey in _HEY_TOKENS:
            if word.startswith(hey) and len(word) > len(hey) + 1:
                if _wake_token(word[len(hey):], require_hey=True):
                    return True
    # Exact configured phrase or explicit alternatives (they already include "hey")
    if phrase and re.search(r"\b" + re.escape(phrase.lower()) + r"\b", t):
        return True
    for alt in alts:
        if alt and re.search(r"\b" + re.escape(alt.lower()) + r"\b", t):
            return True
    return False


def _collapse_repeated_words(text: str) -> str:
    """Remove adjacent repeated word groups like "open notepad open notepad"."""
    if not text:
        return ""
    words = text.split()
    if len(words) < 2:
        return text
    changed = True
    while changed and len(words) > 1:
        changed = False
        for n in range(min(8, len(words) // 2), 0, -1):
            i = 0
            while i + 2 * n <= len(words):
                a = [w.lower().strip(".,!?;:") for w in words[i:i + n]]
                b = [w.lower().strip(".,!?;:") for w in words[i + n:i + 2 * n]]
                if a == b and any(a):
                    del words[i + n:i + 2 * n]
                    changed = True
                else:
                    i += 1
    return " ".join(words)


def _dedupe_repeats(transcript: str) -> str:
    """Collapse repeated phrases Whisper sometimes outputs on noisy audio."""
    if not transcript:
        return ""
    parts = [p.strip() for p in re.split(r"(?<=[.!?,;])\s+|,\s*", transcript) if p.strip()]
    out: list[str] = []
    for part in parts:
        key = re.sub(r"[^a-z0-9 ]", "", part.lower()).strip()
        if out:
            prev_key = re.sub(r"[^a-z0-9 ]", "", out[-1].lower()).strip()
            if key and key == prev_key:
                continue
            # Drop a part that is only a small tail-repeat of the previous one
            if key and prev_key.endswith(key) and len(key) >= 4:
                continue
        out.append(part)
    return _collapse_repeated_words(" ".join(out))


# Words that only mean "wake up / hello" and are not a real command.
_FILLER_WORDS = {
    "hey", "hi", "hello", "yo", "ok", "okay", "sup", "ssup", "shup",
    "shubh", "shub", "shubham", "sub", "subh", "wake", "up", "come",
    "on", "please", "so", "um", "uh", "hmm", "hm", "man", "bro",
    "what's", "whats", "what", "is", "going", "there", "you", "thank",
}

# The first word of a typical command or question.
_COMMAND_STARTS = {
    "open", "launch", "start", "run", "play", "watch", "search", "find",
    "look", "google", "close", "quit", "kill", "type", "write", "create",
    "make", "delete", "remove", "set", "remind", "calculate", "calc",
    "compute", "take", "screenshot", "volume", "mute", "pause", "resume",
    "next", "previous", "skip", "show", "switch", "lock", "copy", "paste",
    "cut", "undo", "save", "scroll", "refresh", "tell", "explain", "describe",
    "read", "say", "give", "what", "what's", "whats", "who", "when", "where",
    "why", "how", "which", "can", "could", "would", "will", "do", "does",
    "is", "are", "translate", "summarize", "summarise", "check", "call",
}


def _filler_only(text: str) -> bool:
    """Return True when text has no real words left after removing fillers."""
    words = re.findall(r"[a-z']+", (text or "").lower())
    meaningful = [w for w in words if w not in _FILLER_WORDS]
    return not meaningful


def _looks_like_command(text: str) -> bool:
    """Return True if text starts like a spoken command or question."""
    words = re.findall(r"[a-z']+", (text or "").lower())
    if not words:
        return False
    if words[0] in _COMMAND_STARTS:
        return True
    # Short follow-ups like "python" or "yes" are valid when a conversation
    # is already going, but for the wake window only command-like text counts.
    return False


def _strip_hey_prefix(transcript: str) -> str:
    """Remove leading call-word fillers like 'Hey,' or misheard 'He should'."""
    if not transcript:
        return ""
    s = transcript.strip()
    s = re.sub(
        r"^(?:(?:hey|hi|ok|okay|yo)\b[,\s:;!?\-]*|shubh\b[,\s:;!?\-]*|please\b[,\s]*)+",
        "", s, flags=re.IGNORECASE,
    )
    s = re.sub(
        r"^(?:he\s+should|here'?s\s+your|hi\s+job|hey\s+should|hey\s+job)\s+"
        r"(?=(?:open|launch|start|close|exit|quit|play|search|find|tell|what|show|volume|mute|pause|resume|next|previous|take|lock|copy|paste|undo|save|scroll|refresh|remind|create|make|delete|type)\b)",
        "", s, flags=re.IGNORECASE,
    )
    return s.strip()


def _strip_asr_wake_echo(transcript: str) -> str:
    """Remove a common fused wake-word misrecognition before a clear request."""
    match = re.match(r"^(?:you\s*tube)\b[\s,.:;!?\-]+", transcript, re.IGNORECASE)
    if match:
        remainder = transcript[match.end():].strip()
        if _looks_like_command(remainder):
            return remainder
    return transcript.strip()


def strip_wake_phrase(transcript: str, phrase: str = WAKE_PHRASE,
                      alts: list[str] | None = None) -> str:
    """Remove the wake phrase (and a leading "hey") from a transcript."""
    if not transcript:
        return ""
    words = list(re.finditer(r"[A-Za-z']+", transcript))
    idx = _wake_match_index([m.group(0) for m in words])
    if idx is not None:
        end = words[idx].end()
        rest = transcript[end:]
        return re.sub(r"^[\s,.:;!?\-]+", "", rest).strip()
    # Fallback: plain phrase removal
    low = transcript.lower()
    for candidate in [phrase] + list(alts or []):
        pos = low.find(candidate)
        if pos >= 0:
            rest = transcript[pos + len(candidate):]
            return re.sub(r"^[\s,.:;!?\-]+", "", rest).strip()
    return transcript.strip()


def _edit_distance(a: str, b: str) -> int:
    """Levenshtein distance between two strings."""
    if len(a) < len(b):
        a, b = b, a
    if not b:
        return len(a)
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        curr = [i]
        for j, cb in enumerate(b, 1):
            curr.append(min(prev[j] + 1, curr[j - 1] + 1,
                            prev[j - 1] + (ca != cb)))
        prev = curr
    return prev[-1]


# ---------------------------------------------------------------------------
# VoiceEngine
# ---------------------------------------------------------------------------

class VoiceEngine:
    """Wake-word detection, STT, and TTS in background threads.

    Callbacks (set by the UI; called from background threads):
        on_wake_word()          — wake phrase detected
        on_listening_start()    — mic opened for full capture
        on_listening_end()      — capture finished
        on_transcript(text)     — STT result ready
        on_tts_start()          — TTS about to play
        on_tts_end()            — TTS playback finished
        on_error(message)       — subsystem error

    Usage::
        engine = VoiceEngine(config)
        engine.on_transcript = lambda t: brain.send_message(t, callback=cb)
        engine.start()
        engine.start_wake_word_detection()
        engine.speak("Hello!")
        engine.stop()
    """

    def __init__(self, config=None) -> None:
        self._config = config
        self._running = False

        self._whisper  = None
        self._wake_whisper = None
        self._command_whisper = None
        self._piper    = None
        self._stt_ready = False
        self._tts_ready = False
        self._ww_ready  = False

        # Configurable wake phrase
        self._wake_phrase = WAKE_PHRASE
        self._wake_window = WAKE_WINDOW_SEC
        if config is not None:
            self._wake_phrase = str(config.get("voice.wake_phrase", WAKE_PHRASE))
            try:
                configured = float(config.get("voice.wake_window_sec", WAKE_WINDOW_SEC))
                self._wake_window = max(2.0, min(4.0, configured))
            except (TypeError, ValueError):
                self._wake_window = WAKE_WINDOW_SEC
        self._wake_alts = WAKE_PHRASE_ALT

        # Callbacks
        self.on_wake_word:       Callable[[], None]       | None = None
        self.on_listening_start: Callable[[], None]       | None = None
        self.on_listening_end:   Callable[[], None]       | None = None
        self.on_transcript:      Callable[[str], None]    | None = None
        self.on_tts_start:       Callable[[], None]       | None = None
        self.on_tts_end:         Callable[[], None]       | None = None
        self.on_error:           Callable[[str], None]    | None = None

        self._tts_queue: queue.Queue = queue.Queue()
        self._ww_thread: threading.Thread | None = None
        self._tts_thread: threading.Thread | None = None
        self._listening = False
        self._speaking  = False
        self._ptt_requested = False
        self._ptt_wait_for_speech = False
        self._ww_stream_active = False
        self._noise_floor = 0.012   # normalized RMS of room noise
        # After speech / wake handling, ignore audio until this timestamp so
        # TTS echo and leftover chunks cannot re-trigger the assistant.
        self._resume_after = 0.0
        self._last_queued_text = ""
        self._last_queued_at = 0.0
        # A follow-up is armed only after an explicitly requested voice reply.
        self._followup_pending = False
        self._followup_at = 0.0
        self._last_capture_was_followup = False

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    def start(self) -> None:
        """Load models in background threads (non-blocking)."""
        self._running = True
        threading.Thread(target=self._load_stt, daemon=True, name="voice-stt-load").start()
        threading.Thread(target=self._load_tts, daemon=True, name="voice-tts-load").start()
        self._tts_thread = threading.Thread(
            target=self._tts_worker, daemon=True, name="voice-tts"
        )
        self._tts_thread.start()

    def stop(self) -> None:
        self._running = False
        self._tts_queue.put(None)   # sentinel

    # ------------------------------------------------------------------
    # STT / Whisper loading  (shared by wake-word detection and full STT)
    # ------------------------------------------------------------------

    def _load_stt(self) -> None:
        try:
            from faster_whisper import WhisperModel
            import numpy as _np

            _enable_cuda_dlls()

            def _load(name: str, device: str, compute: str):
                m = WhisperModel(name, device=device, compute_type=compute)
                # Verify with a tiny transcription so a broken CUDA install
                # falls back to CPU instead of failing on every window.
                segments, _ = m.transcribe(
                    _np.zeros(8000, dtype=_np.float32),
                    language="en", beam_size=1, vad_filter=False,
                )
                list(segments)
                return m

            model = None
            used_name = ""
            # small.en is ~3.3x larger than base.en and vastly better on
            # Indian-English accents and app names (Discord, Task Manager, etc.)
            # while using only ~0.6 GB VRAM on the RTX 3050 6 GB.
            candidates = [
                (COMMAND_MODEL, "cuda", "float16"),
                (FALLBACK_COMMAND_MODEL, "cuda", "float16"),
                (COMMAND_MODEL, "cpu", "int8"),
                (FALLBACK_COMMAND_MODEL, "cpu", "int8"),
                (WHISPER_MODEL_SIZE, "cuda", "float16"),
                (WHISPER_MODEL_SIZE, "cpu", "int8"),
            ]
            for name, device, compute in candidates:
                try:
                    model = _load(name, device, compute)
                    used_name = name
                    logger.info(
                        "Whisper '%s' loaded (%s/%s) for wake and commands.",
                        name, device.upper(), compute,
                    )
                    break
                except Exception as exc:
                    logger.warning(
                        "Whisper '%s' (%s/%s) failed: %s",
                        name, device, compute, exc,
                    )
            if model is None:
                raise RuntimeError("No Whisper model could be loaded.")

            self._whisper = model
            self._wake_whisper = model
            self._command_whisper = model
            self._stt_ready = True
            self._ww_ready  = True
        except Exception as exc:
            logger.error("Failed to load Whisper: %s", exc)
            self._emit_error(f"Speech recognition failed to load: {exc}")

    # ------------------------------------------------------------------
    # TTS / Piper loading
    # ------------------------------------------------------------------

    def _load_tts(self) -> None:
        try:
            from piper_tts.voice import PiperVoice
            PIPER_MODELS_DIR.mkdir(parents=True, exist_ok=True)
            model_path = PIPER_MODELS_DIR / f"{PIPER_VOICE}.onnx"
            if not model_path.is_file():
                # piper-tts >= 1.9 downloads voices through download_voice()
                from piper_tts.download_voices import download_voice
                logger.info("Downloading Piper voice '%s' (~65 MB)…", PIPER_VOICE)
                download_voice(PIPER_VOICE, PIPER_MODELS_DIR)
            voice = PiperVoice.load(model_path)
            self._piper = voice
            self._tts_ready = True
            logger.info("Piper TTS voice '%s' loaded.", PIPER_VOICE)
        except Exception as exc:
            logger.error("Failed to load Piper TTS: %s", exc)
            self._emit_error(f"Text-to-speech failed to load: {exc}")

    # ------------------------------------------------------------------
    # Wake-word detection  (Whisper-based, no separate model)
    # ------------------------------------------------------------------

    def start_wake_word_detection(self) -> None:
        """Start continuous Whisper-based 'hey shubh' detection."""
        if self._ww_thread and self._ww_thread.is_alive():
            return
        self._ww_thread = threading.Thread(
            target=self._ww_loop, daemon=True, name="voice-wakeword"
        )
        self._ww_thread.start()
        logger.info(
            "Wake-word detection started (phrase: %r, window: %.1f s).",
            self._wake_phrase, self._wake_window,
        )

    def stop_wake_word_detection(self) -> None:
        self._running = False

    def _ww_loop(self) -> None:
        """Continuously record rolling windows and check for the wake phrase.

        One mic stream stays open for both wake detection and command capture.
        Opening a second stream while the first is active caused the capture
        to receive empty audio on Windows.
        """
        # Wait until Whisper is loaded (up to 60 s)
        deadline = time.time() + 60
        while not self._stt_ready and time.time() < deadline:
            time.sleep(0.5)
        if not self._stt_ready:
            logger.error("Whisper never loaded — wake-word detection aborted.")
            return

        try:
            import sounddevice as sd

            window_samples = int(SAMPLE_RATE * self._wake_window)
            stride_samples = int(SAMPLE_RATE * WAKE_STRIDE_SEC)
            last_heard_log = 0.0
            last_heard = ""
            last_chunk_at = time.time()
            last_level_log = 0.0
            ring: list[np.ndarray] = []
            ring_len = 0
            since_eval = 0
            audio_q: queue.Queue = queue.Queue()

            def _cb(indata, frames, time_info, status):
                audio_q.put(indata.copy())

            chunk_size = int(SAMPLE_RATE * 0.1)   # 100 ms chunks
            with sd.InputStream(
                samplerate=SAMPLE_RATE,
                channels=CHANNELS,
                dtype=DTYPE,
                blocksize=chunk_size,
                callback=_cb,
            ):
                self._ww_stream_active = True
                logger.info("Wake-word mic stream open. Listening for %r…", self._wake_phrase)

                def _drain() -> None:
                    while True:
                        try:
                            audio_q.get_nowait()
                        except queue.Empty:
                            break

                while self._running:
                    # Push-to-talk from the chat panel mic button
                    if (
                        self._ptt_requested
                        and not self._listening
                        and not self._speaking
                        and time.time() >= self._resume_after
                    ):
                        self._ptt_requested = False
                        _drain()
                        ring.clear()
                        ring_len = 0
                        since_eval = 0
                        self._listening = True
                        self._capture_from_queue(audio_q, self._ptt_wait_for_speech)
                        self._resume_after = max(self._resume_after, time.time() + 0.6)
                        continue

                    # Follow-up after a spoken reply: listen for a few seconds
                    # without needing "hey shubh" again.
                    if (
                        self._followup_pending
                        and not self._listening
                        and not self._speaking
                        and time.time() >= max(self._followup_at, self._resume_after)
                    ):
                        self._followup_pending = False
                        if time.time() <= self._followup_at + 8.0:
                            _drain()
                            ring.clear()
                            ring_len = 0
                            since_eval = 0
                            logger.info("Follow-up listening started (no wake word needed).")
                            self._listening = True
                            self._capture_from_queue(
                                audio_q, wait_for_speech=False,
                                no_speech_timeout=5.0,
                                is_followup=True,
                            )
                            self._resume_after = max(self._resume_after, time.time() + 0.6)
                            continue

                    # Skip while actively listening (full capture), speaking,
                    # or during the short post-speech cooldown. Drain every
                    # queued chunk so old audio (including TTS echo) is never
                    # re-transcribed after we re-arm.
                    if (
                        self._listening
                        or self._speaking
                        or time.time() < self._resume_after
                    ):
                        _drain()
                        ring.clear()
                        ring_len = 0
                        since_eval = 0
                        time.sleep(0.05)
                        continue

                    try:
                        chunk = audio_q.get(timeout=0.3)
                    except queue.Empty:
                        if time.time() - last_chunk_at > 10:
                            logger.warning(
                                "No mic audio received for %.0f s — check the microphone.",
                                time.time() - last_chunk_at,
                            )
                            last_chunk_at = time.time()
                        continue

                    last_chunk_at = time.time()
                    ring.append(chunk)
                    ring_len += len(chunk)
                    since_eval += len(chunk)

                    # Keep only the last WAKE_WINDOW_SEC of audio
                    while ring_len > window_samples and ring:
                        removed = ring.pop(0)
                        ring_len -= len(removed)

                    # Evaluate one window per stride, not on every chunk
                    if ring_len < window_samples or since_eval < stride_samples:
                        continue
                    since_eval = 0

                    audio = (
                        np.concatenate(ring, axis=0)
                        .flatten()
                        .astype(np.float32) / 32768.0
                    )

                    # Pre-gate ambient noise/silence with Silero VAD so Whisper
                    # never hallucinates looping text on room noise or burns GPU.
                    rms = float(np.sqrt(np.mean(audio * audio)))
                    now = time.time()
                    if now - last_level_log > 30:
                        last_level_log = now
                        logger.info("Wake mic level: rms=%.4f noise_floor=%.4f", rms, self._noise_floor)
                    if rms < 0.004:
                        continue
                    if not _has_speech(audio):
                        if rms < 0.025:
                            self._noise_floor = 0.95 * self._noise_floor + 0.05 * rms
                        continue

                    try:
                        wake_model = self._wake_whisper or self._whisper
                        segments, _ = wake_model.transcribe(
                            audio,
                            language="en",
                            beam_size=1,
                            vad_filter=True,
                            condition_on_previous_text=False,
                            no_speech_threshold=0.6,
                            log_prob_threshold=-1.5,
                            temperature=0.0,
                        )
                        segments = list(segments)
                        transcript = " ".join(s.text for s in segments).strip()
                    except Exception as exc:
                        logger.warning("Wake-word transcription error: %s", exc)
                        time.sleep(0.5)
                        continue

                    if transcript:
                        # Log every transcript (rate-limited) so wake problems
                        # can be diagnosed from the log.
                        now = time.time()
                        if transcript != last_heard and now - last_heard_log > 1.5:
                            last_heard = transcript
                            last_heard_log = now
                            logger.info("Wake mic heard: %r", transcript[:120])
                        else:
                            logger.debug("Wake window transcript: %r", transcript)

                    if _phrase_detected(transcript, self._wake_phrase, self._wake_alts):
                        segment_quality = "; ".join(
                            "avg_logprob=%.2f, no_speech_prob=%.2f"
                            % (segment.avg_logprob, segment.no_speech_prob)
                            for segment in segments
                        )
                        # Keep the whole window. The command may already be
                        # inside it ("hey shubh open notepad") or start right
                        # after it (still in the queue).
                        ring_audio = np.concatenate(ring, axis=0).flatten()
                        logger.info(
                            "Wake phrase %r detected in %r (%s); capturing command…",
                            self._wake_phrase,
                            transcript[:120],
                            segment_quality or "no segment confidence available",
                        )
                        ring.clear()
                        ring_len = 0
                        since_eval = 0
                        if self.on_wake_word:
                            self.on_wake_word()
                        self._listening = True
                        self._capture_from_queue(
                            audio_q, wait_for_speech=True,
                            initial_audio=ring_audio,
                        )
                        self._resume_after = max(
                            self._resume_after, time.time() + 1.0
                        )

        except Exception as exc:
            logger.error("Wake-word detection error: %s", exc)
            self._emit_error(f"Wake-word detection failed: {exc}")
        finally:
            self._ww_stream_active = False

    # ------------------------------------------------------------------
    # STT — push-to-talk / post-wake-word recording
    # ------------------------------------------------------------------

    def start_listening(self, wait_for_speech: bool = False) -> None:
        """Open mic, record until silence, run Whisper STT. Non-blocking.

        If the wake-word stream is already open, the wake loop performs the
        capture on that same stream (no second mic stream).
        """
        if self._listening:
            return
        if self._ww_stream_active:
            self._ptt_wait_for_speech = wait_for_speech
            self._ptt_requested = True
            return
        self._listening = True   # set before thread start to avoid races
        threading.Thread(
            target=self._record_and_transcribe,
            args=(wait_for_speech,),
            daemon=True,
            name="voice-record",
        ).start()

    def _transcribe_command(self, audio: np.ndarray) -> str:
        """Run command STT on mono float32 audio and clean the transcript."""
        cmd_model = self._command_whisper or self._whisper
        kwargs: dict = {
            "language": "en",
            "beam_size": 5,
            "vad_filter": True,
            "condition_on_previous_text": False,
            "no_speech_threshold": 0.6,
            "temperature": 0.0,
        }
        if COMMAND_PROMPT:
            kwargs["initial_prompt"] = COMMAND_PROMPT
        segments, _ = cmd_model.transcribe(audio, **kwargs)
        transcript = " ".join(s.text for s in segments).strip()
        transcript = _dedupe_repeats(transcript)
        transcript = strip_wake_phrase(
            transcript, self._wake_phrase, self._wake_alts
        )
        transcript = _strip_asr_wake_echo(transcript)
        transcript = _strip_hey_prefix(transcript)
        return transcript.strip()

    def _capture_from_queue(
        self,
        audio_q: queue.Queue,
        wait_for_speech: bool = False,
        initial_audio: np.ndarray | None = None,
        no_speech_timeout: float | None = None,
        is_followup: bool = False,
    ) -> None:
        """Capture a spoken command from an already-open mic stream queue.

        *initial_audio* holds the raw wake window (int16). It may already
        contain a one-breath command ("hey shubh open notepad"). If it does
        not, it is dropped and the capture waits for a fresh sentence.

        Caller must set ``self._listening = True`` before calling.
        """
        self._last_capture_was_followup = is_followup
        if self.on_listening_start:
            self.on_listening_start()

        try:
            if not self._stt_ready or self._whisper is None:
                self._emit_error("Speech recognition is still loading, please wait.")
                return

            logger.info("Full capture started (wait_for_speech=%s)…", wait_for_speech)
            frames: list[np.ndarray] = []
            has_ring = False
            if initial_audio is not None and len(initial_audio):
                frames.append(initial_audio.reshape(-1, 1))
                has_ring = True
            silence_since: float | None = None
            speech_seen = False   # new speech in the queue (not the wake window)
            start_time = time.time()
            max_rms = 0.0
            transcript = ""
            deadline = RECORD_SECONDS + (WAKE_RING_WAIT if wait_for_speech else 0.0)
            ring_deadline = time.time() + WAKE_RING_WAIT if has_ring else 0.0

            # Adaptive threshold based on the measured room noise floor
            silence_rms = max(
                SILENCE_THRESHOLD_RMS,
                min(self._noise_floor * 32768.0 * 1.6, 1800.0),
            )

            while self._running:
                now = time.time()
                try:
                    chunk = audio_q.get(timeout=0.15)
                except queue.Empty:
                    chunk = None

                if chunk is not None:
                    frames.append(chunk)
                    rms = float(np.sqrt(np.mean(chunk.astype(np.float32) ** 2)))
                    if rms > max_rms:
                        max_rms = rms
                    if rms >= silence_rms:
                        speech_seen = True
                        has_ring = False
                        silence_since = None
                    elif speech_seen:
                        if silence_since is None:
                            silence_since = now
                        elif now - silence_since >= SILENCE_DURATION:
                            break

                now = time.time()

                # The wake window may hold a one-breath command. Check it
                # once, shortly after the wake word; if it only holds the
                # wake phrase, drop it and wait for the user to speak.
                if has_ring and now >= ring_deadline:
                    has_ring = False
                    ring_audio = (
                        np.concatenate(frames, axis=0)
                        .flatten()
                        .astype(np.float32) / 32768.0
                    )
                    ring_text = self._transcribe_command(ring_audio)
                    logger.info("Wake window STT: %r", ring_text)
                    if ring_text and not _filler_only(ring_text) and _looks_like_command(ring_text):
                        transcript = ring_text
                        break
                    frames.clear()
                    silence_since = None

                if no_speech_timeout is not None and not speech_seen and not has_ring:
                    if now - start_time >= no_speech_timeout:
                        logger.info("Follow-up window ended with no speech.")
                        break

                if now - start_time >= deadline:
                    break

            if not transcript:
                if speech_seen and frames:
                    audio = (
                        np.concatenate(frames, axis=0)
                        .flatten()
                        .astype(np.float32) / 32768.0
                    )
                    logger.info(
                        "Captured %.1f s of audio (peak RMS %.0f); running STT…",
                        len(audio) / SAMPLE_RATE, max_rms,
                    )
                    transcript = self._transcribe_command(audio)
                else:
                    logger.info(
                        "No speech captured (peak RMS %.0f, threshold %.0f).",
                        max_rms, silence_rms,
                    )

            if transcript:
                wake_echo = re.sub(r"[.,!?;:]+$", "", transcript).strip()
                if (
                    wait_for_speech
                    and re.fullmatch(r"you\s*tube", wake_echo, re.IGNORECASE)
                ):
                    logger.info(
                        "Discarding wake-only ASR echo: %r", transcript[:120]
                    )
                    transcript = ""

            if transcript:
                logger.info("Transcript: %r", transcript)
                if self.on_transcript:
                    self.on_transcript(transcript)
            else:
                logger.info("Empty transcript — no speech detected.")

        except Exception as exc:
            logger.error("Recording/STT error: %s", exc)
            self._emit_error(f"Speech recognition error: {exc}")
        finally:
            self._listening = False
            self._resume_after = max(self._resume_after, time.time() + 1.0)
            if self.on_listening_end:
                self.on_listening_end()

    def _record_and_transcribe(self, wait_for_speech: bool = False) -> None:
        """Fallback capture with its own stream (used before wake loop starts)."""
        started = False
        try:
            import sounddevice as sd

            chunk_size = int(SAMPLE_RATE * 0.1)
            audio_q: queue.Queue = queue.Queue()

            def _cb(indata, frames_count, time_info, status):
                audio_q.put(indata.copy())

            with sd.InputStream(
                samplerate=SAMPLE_RATE,
                channels=CHANNELS,
                dtype=DTYPE,
                blocksize=chunk_size,
                callback=_cb,
            ):
                started = True
                self._capture_from_queue(audio_q, wait_for_speech)
        except Exception as exc:
            logger.error("Recording/STT error: %s", exc)
            self._emit_error(f"Speech recognition error: {exc}")
        finally:
            if not started:
                self._listening = False
                if self.on_listening_end:
                    self.on_listening_end()

    # ------------------------------------------------------------------
    # TTS
    # ------------------------------------------------------------------

    def speak(self, text: str, *, allow_followup: bool = False) -> None:
        """Queue text for TTS playback (non-blocking)."""
        if not text.strip():
            return
        # Never repeat the same line twice in a row by accident.
        now = time.time()
        if text == self._last_queued_text and now - self._last_queued_at < 1.5:
            logger.debug("Skipping duplicate TTS line: %r", text[:40])
            return
        self._last_queued_text = text
        self._last_queued_at = now
        self._tts_queue.put((text, allow_followup))

    def _tts_worker(self) -> None:
        while True:
            item = self._tts_queue.get()
            if item is None:
                break
            text, allow_followup = item
            self._do_speak(text, allow_followup=allow_followup)

    def _do_speak(self, text: str, *, allow_followup: bool = False) -> None:
        played = False
        try:
            import sounddevice as sd

            if not self._tts_ready or self._piper is None:
                # Retry once
                time.sleep(3)
                if not self._tts_ready or self._piper is None:
                    logger.warning("TTS not ready, dropping: %r", text[:40])
                    return

            self._speaking = True
            if self.on_tts_start:
                self.on_tts_start()

            pcm = _synthesise_pcm(self._piper, text)
            raw = np.frombuffer(pcm, dtype=np.int16).astype(np.float32) / 32768.0
            if raw.size == 0:
                return

            sr = self._piper.config.sample_rate
            sd.play(raw, samplerate=sr, blocking=True)
            sd.wait()
            played = True

        except Exception as exc:
            logger.error("TTS playback error: %s", exc)
            self._emit_error(f"Text-to-speech error: {exc}")
        finally:
            self._speaking = False
            # Hold off wake-word detection briefly so the mic does not hear
            # the tail of our own voice as a new command.
            self._resume_after = max(self._resume_after, time.time() + 1.5)
            self._followup_pending = allow_followup and played
            self._followup_at = time.time() + 1.6 if self._followup_pending else 0.0
            if self.on_tts_end:
                self.on_tts_end()

    def interrupt_speech(self) -> None:
        """Stop current TTS playback immediately."""
        try:
            import sounddevice as sd
            sd.stop()
            logger.info("TTS interrupted.")
        except Exception as exc:
            logger.debug("interrupt_speech: %s", exc)

    # ------------------------------------------------------------------
    # Properties
    # ------------------------------------------------------------------

    @property
    def stt_ready(self) -> bool:
        return self._stt_ready

    @property
    def tts_ready(self) -> bool:
        return self._tts_ready

    @property
    def wakeword_ready(self) -> bool:
        return self._ww_ready

    @property
    def is_listening(self) -> bool:
        return self._listening

    @property
    def is_speaking(self) -> bool:
        return self._speaking

    @property
    def last_capture_was_followup(self) -> bool:
        return self._last_capture_was_followup

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _emit_error(self, message: str) -> None:
        if self.on_error:
            self.on_error(message)
