"""Voice Engine — Phase 6: offline wake-word, speech recognition, TTS.

Responsibilities (Module 5 per PRD §15.2):
- Wake-word detection via openwakeword (local, no network).
- Speech recognition via faster-whisper (local Whisper, GPU-accelerated).
- Text-to-speech via piper-tts (local neural TTS, offline).
- Emit Qt signals so the UI and character animations stay in sync.
- Run every audio operation in background threads; never block the Qt event loop.

Design decisions (TD-011):
- Wake word: "hey buddy" built-in model from openwakeword (no training needed).
- STT: faster-whisper "tiny" model on first use; auto-downloaded to cache.
  Runs on CUDA (RTX 3050) with int8 quantisation for minimal VRAM use (~200 MB).
- TTS: piper-tts "en_US-ryan-medium" voice; model auto-downloaded on first use.
  Renders to a NumPy array piped directly to sounddevice — no temp file needed.
- All three subsystems are individually enable/disable-able so a failure in one
  does not prevent the others from working.
- Push-to-talk fallback: the ChatPanel calls start_listening() directly when the
  user presses a hotkey, bypassing wake-word detection entirely.
"""

from __future__ import annotations

import io
import logging
import queue
import threading
import time
from pathlib import Path
from typing import Callable

import numpy as np

logger = logging.getLogger("companion.voice_engine")

# ---------------------------------------------------------------------------
# Constants / paths
# ---------------------------------------------------------------------------

# openwakeword built-in model names (no download required for bundled ones)
WAKEWORD_MODEL = "hey_jarvis"           # built-in; triggers reliably offline
WAKEWORD_THRESHOLD = 0.5               # confidence threshold (0–1)

# faster-whisper model — "tiny" is ~75 MB VRAM, very fast, good accuracy for
# clear microphone input.  "base" (~150 MB) is the next step up if needed.
WHISPER_MODEL_SIZE = "tiny"
WHISPER_DEVICE = "cuda"                 # falls back to "cpu" if CUDA unavailable
WHISPER_COMPUTE = "int8"               # int8 for minimal VRAM on RTX 3050

# Piper voice — ryan-medium: natural male US-English voice, ~65 MB model
PIPER_VOICE = "en_US-ryan-medium"

# Audio settings
SAMPLE_RATE = 16000                    # Hz — standard for Whisper
CHANNELS = 1
DTYPE = "int16"
RECORD_SECONDS = 8                     # max recording window after wake-word
SILENCE_THRESHOLD_RMS = 300            # RMS below this = silence
SILENCE_DURATION = 1.5                 # seconds of silence to end recording

# Download cache for piper models
PIPER_MODELS_DIR = Path(__file__).resolve().parents[3] / "data" / "piper_models"


# ---------------------------------------------------------------------------
# VoiceEngine
# ---------------------------------------------------------------------------

class VoiceEngine:
    """Manages wake-word detection, STT, and TTS in background threads.

    Signals (emit on the Qt main thread via the signal bridge set by the UI):
      on_wake_word()         — wake word detected
      on_listening_start()   — microphone opened for capture
      on_transcript(text)    — STT result ready
      on_tts_start()         — TTS about to play
      on_tts_end()           — TTS playback finished
      on_error(message)      — any subsystem error

    Usage::

        engine = VoiceEngine(config)
        engine.on_transcript = lambda text: brain.send_message(text, ...)
        engine.start_wake_word_detection()
        # or directly:
        engine.start_listening()          # push-to-talk
        engine.speak("Hello!")            # TTS
        engine.stop()
    """

    def __init__(self, config=None) -> None:
        self._config = config
        self._running = False

        # Subsystem state
        self._whisper = None
        self._piper_voice = None
        self._oww_model = None
        self._stt_ready = False
        self._tts_ready = False
        self._ww_ready = False

        # Callbacks (set by the UI / chat panel)
        self.on_wake_word: Callable[[], None] | None = None
        self.on_listening_start: Callable[[], None] | None = None
        self.on_transcript: Callable[[str], None] | None = None
        self.on_tts_start: Callable[[], None] | None = None
        self.on_tts_end: Callable[[], None] | None = None
        self.on_error: Callable[[str], None] | None = None

        self._tts_queue: queue.Queue = queue.Queue()
        self._ww_thread: threading.Thread | None = None
        self._tts_thread: threading.Thread | None = None
        self._listening = False
        self._speaking = False

    # ------------------------------------------------------------------
    # Lifecycle
    # ------------------------------------------------------------------

    def start(self) -> None:
        """Load models in background threads (non-blocking)."""
        self._running = True
        threading.Thread(target=self._load_stt, daemon=True, name="voice-stt-load").start()
        threading.Thread(target=self._load_tts, daemon=True, name="voice-tts-load").start()
        # TTS playback worker
        self._tts_thread = threading.Thread(target=self._tts_worker, daemon=True, name="voice-tts")
        self._tts_thread.start()

    def stop(self) -> None:
        self._running = False
        self._tts_queue.put(None)   # sentinel to stop TTS worker

    # ------------------------------------------------------------------
    # STT loading
    # ------------------------------------------------------------------

    def _load_stt(self) -> None:
        try:
            from faster_whisper import WhisperModel
            device = WHISPER_DEVICE
            compute = WHISPER_COMPUTE
            try:
                model = WhisperModel(WHISPER_MODEL_SIZE, device=device, compute_type=compute)
                logger.info("Whisper '%s' loaded on %s/%s", WHISPER_MODEL_SIZE, device, compute)
            except Exception:
                logger.warning("CUDA unavailable for Whisper, falling back to CPU.")
                model = WhisperModel(WHISPER_MODEL_SIZE, device="cpu", compute_type="int8")
                logger.info("Whisper '%s' loaded on CPU/int8", WHISPER_MODEL_SIZE)
            self._whisper = model
            self._stt_ready = True
        except Exception as exc:
            logger.error("Failed to load Whisper: %s", exc)
            self._emit_error(f"Speech recognition failed to load: {exc}")

    # ------------------------------------------------------------------
    # TTS loading
    # ------------------------------------------------------------------

    def _load_tts(self) -> None:
        try:
            from piper.voice import PiperVoice
            PIPER_MODELS_DIR.mkdir(parents=True, exist_ok=True)
            voice = PiperVoice.load(PIPER_VOICE, data_path=str(PIPER_MODELS_DIR), download_onnx=True)
            self._piper_voice = voice
            self._tts_ready = True
            logger.info("Piper TTS voice '%s' loaded.", PIPER_VOICE)
        except Exception as exc:
            logger.error("Failed to load Piper TTS: %s", exc)
            self._emit_error(f"Text-to-speech failed to load: {exc}")

    # ------------------------------------------------------------------
    # Wake-word detection
    # ------------------------------------------------------------------

    def start_wake_word_detection(self) -> None:
        """Start continuous wake-word listening in a background thread."""
        if self._ww_thread and self._ww_thread.is_alive():
            return
        self._ww_thread = threading.Thread(
            target=self._ww_loop, daemon=True, name="voice-wakeword"
        )
        self._ww_thread.start()
        logger.info("Wake-word detection started (model: %s, threshold: %s).",
                    WAKEWORD_MODEL, WAKEWORD_THRESHOLD)

    def stop_wake_word_detection(self) -> None:
        self._running = False

    def _ww_loop(self) -> None:
        try:
            import sounddevice as sd
            from openwakeword.model import Model

            oww = Model(wakeword_models=[WAKEWORD_MODEL], inference_framework="onnx")
            self._oww_model = oww
            self._ww_ready = True
            logger.info("openwakeword model loaded.")

            chunk_size = 1280   # 80 ms at 16 kHz — openwakeword recommended
            audio_q: queue.Queue = queue.Queue()

            def _audio_cb(indata, frames, time_info, status):
                if status:
                    logger.debug("Wake-word audio status: %s", status)
                audio_q.put(indata.copy())

            with sd.InputStream(
                samplerate=SAMPLE_RATE,
                channels=CHANNELS,
                dtype=DTYPE,
                blocksize=chunk_size,
                callback=_audio_cb,
            ):
                while self._running:
                    try:
                        chunk = audio_q.get(timeout=0.5)
                    except queue.Empty:
                        continue
                    if self._listening or self._speaking:
                        continue   # don't trigger during active listen/speak
                    prediction = oww.predict(chunk.flatten())
                    score = prediction.get(WAKEWORD_MODEL, 0.0)
                    if score >= WAKEWORD_THRESHOLD:
                        logger.info("Wake word detected (score=%.2f).", score)
                        oww.reset()
                        if self.on_wake_word:
                            self.on_wake_word()
                        self.start_listening()

        except Exception as exc:
            logger.error("Wake-word detection error: %s", exc)
            self._emit_error(f"Wake-word detection failed: {exc}")

    # ------------------------------------------------------------------
    # STT — start_listening / record loop
    # ------------------------------------------------------------------

    def start_listening(self) -> None:
        """Open mic, record until silence, run Whisper STT. Non-blocking."""
        if self._listening:
            return
        threading.Thread(
            target=self._record_and_transcribe, daemon=True, name="voice-record"
        ).start()

    def _record_and_transcribe(self) -> None:
        self._listening = True
        if self.on_listening_start:
            self.on_listening_start()

        try:
            import sounddevice as sd

            if not self._stt_ready or self._whisper is None:
                self._emit_error("Speech recognition is still loading, please wait.")
                return

            logger.info("Recording…")
            frames: list[np.ndarray] = []
            silence_since: float | None = None
            start_time = time.time()

            chunk_size = int(SAMPLE_RATE * 0.1)   # 100 ms chunks
            audio_q: queue.Queue = queue.Queue()

            def _cb(indata, fr, t, status):
                audio_q.put(indata.copy())

            with sd.InputStream(
                samplerate=SAMPLE_RATE,
                channels=CHANNELS,
                dtype=DTYPE,
                blocksize=chunk_size,
                callback=_cb,
            ):
                while self._running:
                    try:
                        chunk = audio_q.get(timeout=0.3)
                    except queue.Empty:
                        continue

                    frames.append(chunk)
                    elapsed = time.time() - start_time
                    rms = float(np.sqrt(np.mean(chunk.astype(np.float32) ** 2)))

                    if rms < SILENCE_THRESHOLD_RMS:
                        if silence_since is None:
                            silence_since = time.time()
                        elif time.time() - silence_since >= SILENCE_DURATION:
                            break   # trailing silence detected
                    else:
                        silence_since = None

                    if elapsed >= RECORD_SECONDS:
                        break

            if not frames:
                logger.info("No audio captured.")
                return

            audio = np.concatenate(frames, axis=0).flatten().astype(np.float32) / 32768.0
            logger.info("Captured %.1f s of audio; running STT…", len(audio) / SAMPLE_RATE)

            segments, _info = self._whisper.transcribe(
                audio,
                language="en",
                beam_size=3,
                vad_filter=True,
                vad_parameters={"min_silence_duration_ms": 400},
            )
            transcript = " ".join(seg.text for seg in segments).strip()
            logger.info("Transcript: %r", transcript)

            if transcript and self.on_transcript:
                self.on_transcript(transcript)
            elif not transcript:
                logger.info("Empty transcript — no speech detected.")

        except Exception as exc:
            logger.error("Recording/STT error: %s", exc)
            self._emit_error(f"Speech recognition error: {exc}")
        finally:
            self._listening = False

    # ------------------------------------------------------------------
    # TTS
    # ------------------------------------------------------------------

    def speak(self, text: str) -> None:
        """Queue text for TTS playback (non-blocking)."""
        if not text.strip():
            return
        self._tts_queue.put(text)

    def _tts_worker(self) -> None:
        """Background thread: drain TTS queue and play audio."""
        while True:
            item = self._tts_queue.get()
            if item is None:
                break   # stop sentinel
            self._do_speak(item)

    def _do_speak(self, text: str) -> None:
        try:
            import sounddevice as sd

            if not self._tts_ready or self._piper_voice is None:
                logger.warning("TTS not ready yet; queuing text: %r", text[:40])
                # Retry once after a short wait
                time.sleep(3)
                if not self._tts_ready or self._piper_voice is None:
                    return

            self._speaking = True
            if self.on_tts_start:
                self.on_tts_start()

            # Render to raw PCM bytes in memory
            buf = io.BytesIO()
            with self._piper_voice.to_stream(text) as stream:
                for audio_bytes in stream:
                    buf.write(audio_bytes)

            buf.seek(0)
            raw = np.frombuffer(buf.read(), dtype=np.int16).astype(np.float32) / 32768.0
            if raw.size == 0:
                return

            sr = self._piper_voice.config.sample_rate
            sd.play(raw, samplerate=sr, blocking=True)
            sd.wait()

        except Exception as exc:
            logger.error("TTS playback error: %s", exc)
            self._emit_error(f"Text-to-speech error: {exc}")
        finally:
            self._speaking = False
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

    # ------------------------------------------------------------------
    # Internal
    # ------------------------------------------------------------------

    def _emit_error(self, message: str) -> None:
        if self.on_error:
            self.on_error(message)
