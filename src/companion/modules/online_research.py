"""Online Intelligence — Phase 10.

Responsibilities (PRD §6, Phase 10):
- Detect internet availability.
- Perform web searches using a free, public source (DuckDuckGo HTML).
- Optionally drive the user's browser with Playwright.
- Collect page content from top results.
- Summarise findings with the local AI model and cite sources.
- Explain honestly when internet is unavailable.
- Never send local private data as part of a search.

Design decisions (TD-015):
- Search parsing: requests + stdlib HTMLParser/regex against
  https://html.duckduckgo.com/html/ — no API key, zero budget.
- Browser automation: Playwright with the installed Chrome channel
  (channel="chrome"), falling back to requests-only search when the
  browser is unavailable. Never downloads a browser automatically.
- Summarisation: local Ollama chat model (qwen2.5:3b) with only the
  user's query and public search snippets — no memory or app data.
- All network work runs in daemon threads; UI gets results via callbacks.
"""

from __future__ import annotations

import base64
import html
import json
import logging
import re
import threading
import time
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from typing import Callable

logger = logging.getLogger("companion.online_research")

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

DEFAULT_SEARCH_URL = "https://html.duckduckgo.com/html/"
BING_SEARCH_URL = "https://www.bing.com/search"
OLLAMA_BASE = "http://127.0.0.1:11434"
OLLAMA_CHAT_URL = f"{OLLAMA_BASE}/api/chat"
OLLAMA_TAGS_URL = f"{OLLAMA_BASE}/api/tags"

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36"
)

CONNECT_TIMEOUT = 4
REQUEST_TIMEOUT = 15
SUMMARY_TIMEOUT = 120
MAX_PAGE_CHARS = 3000


# ---------------------------------------------------------------------------
# Internet availability
# ---------------------------------------------------------------------------

def check_internet(timeout: float = CONNECT_TIMEOUT) -> bool:
    """Return True when a basic HTTPS request to a public site succeeds."""
    for url in ("https://html.duckduckgo.com/", "https://www.google.com/"):
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": USER_AGENT}, method="HEAD"
            )
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                if resp.status < 500:
                    return True
        except Exception as exc:
            logger.debug("Internet check failed for %s: %s", url, exc)
    return False


# ---------------------------------------------------------------------------
# HTML parsing helpers
# ---------------------------------------------------------------------------

class _TextExtractor(HTMLParser):
    """Strip tags and collect visible text."""

    _SKIP = {"script", "style", "noscript", "svg", "head"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._skip_depth = 0
        self._parts: list[str] = []

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag in self._SKIP:
            self._skip_depth += 1
        elif tag in ("p", "br", "div", "li", "h1", "h2", "h3", "h4", "tr"):
            self._parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in self._SKIP and self._skip_depth > 0:
            self._skip_depth -= 1

    def handle_data(self, data: str) -> None:
        if self._skip_depth == 0:
            self._parts.append(data)

    def text(self) -> str:
        raw = "".join(self._parts)
        raw = html.unescape(raw)
        lines = [re.sub(r"\s+", " ", line).strip() for line in raw.splitlines()]
        return "\n".join(line for line in lines if line)


def _html_to_text(markup: str) -> str:
    parser = _TextExtractor()
    try:
        parser.feed(markup)
    except Exception:
        pass
    return parser.text()


def _parse_ddg_html(markup: str, max_results: int = 5) -> list[dict]:
    """Parse DuckDuckGo HTML search results into {title, url, snippet} dicts."""
    results: list[dict] = []
    # Each result block has class "result__body"; extract anchors with class
    # "result__a" and snippets with class "result__snippet".
    blocks = re.split(r'class="[^"]*result__body[^"]*"', markup)[1:]
    for block in blocks:
        m_link = re.search(
            r'<a[^>]*class="[^"]*result__a[^"]*"[^>]*>(.*?)</a>',
            block, re.DOTALL,
        )
        if not m_link:
            continue
        tag = m_link.group(0).split(">", 1)[0]
        m_href = re.search(r'href="([^"]+)"', tag)
        if not m_href:
            continue
        href = html.unescape(m_href.group(1))
        title = html.unescape(re.sub(r"<[^>]+>", "", m_link.group(1))).strip()
        url = _clean_ddg_url(href)
        m_snip = re.search(
            r'class="[^"]*result__snippet[^"]*"[^>]*>(.*?)</(?:a|div)>',
            block, re.DOTALL,
        )
        snippet = ""
        if m_snip:
            snippet = html.unescape(re.sub(r"<[^>]+>", "", m_snip.group(1))).strip()
            snippet = re.sub(r"\s+", " ", snippet)
        if url and title:
            results.append({"title": title, "url": url, "snippet": snippet})
        if len(results) >= max_results:
            break
    return results


def _clean_ddg_url(href: str) -> str:
    """Convert DuckDuckGo redirect links to the real destination URL."""
    if href.startswith("//"):
        href = "https:" + href
    if "duckduckgo.com/l/" in href or href.startswith("/l/"):
        try:
            query = urllib.parse.urlparse(href).query
            params = urllib.parse.parse_qs(query)
            if "uddg" in params:
                return urllib.parse.unquote(params["uddg"][0])
        except Exception:
            pass
    return href


# ---------------------------------------------------------------------------
# HTTP helpers
# ---------------------------------------------------------------------------

def _decode_bing_url(href: str) -> str:
    """Decode Bing redirect links (bing.com/ck/a?...&u=a1<base64>)."""
    if "bing.com/ck/a" not in href:
        return href
    try:
        params = urllib.parse.parse_qs(urllib.parse.urlparse(href).query)
        encoded = params.get("u", [""])[0]
        if encoded.startswith("a1"):
            encoded = encoded[2:]
        encoded += "=" * (-len(encoded) % 4)
        return base64.urlsafe_b64decode(encoded).decode("utf-8", errors="replace")
    except Exception:
        return href


def _parse_bing_html(markup: str, max_results: int = 5) -> list[dict]:
    """Parse Bing search results into {title, url, snippet} dicts."""
    results: list[dict] = []
    blocks = re.findall(r'<li class="b_algo".*?</li>', markup, re.DOTALL)
    for block in blocks:
        m_link = re.search(
            r'<h2[^>]*>\s*<a[^>]*href="([^"]+)"[^>]*>(.*?)</a>', block, re.DOTALL
        )
        if not m_link:
            continue
        url = _decode_bing_url(html.unescape(m_link.group(1)))
        title = html.unescape(re.sub(r"<[^>]+>", "", m_link.group(2))).strip()
        m_snip = re.search(r'<p[^>]*>(.*?)</p>', block, re.DOTALL)
        snippet = ""
        if m_snip:
            snippet = html.unescape(re.sub(r"<[^>]+>", "", m_snip.group(1))).strip()
            snippet = re.sub(r"\s+", " ", snippet)
        if url.startswith("http") and title:
            results.append({"title": title, "url": url, "snippet": snippet})
        if len(results) >= max_results:
            break
    return results


def _http_get_text(url: str, timeout: float = REQUEST_TIMEOUT) -> str | None:
    try:
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": USER_AGENT,
                "Accept-Language": "en-US,en;q=0.9",
                "Accept": "text/html,application/xhtml+xml",
            },
        )
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            charset = resp.headers.get_content_charset() or "utf-8"
            return resp.read(2_000_000).decode(charset, errors="replace")
    except Exception as exc:
        logger.debug("GET %s failed: %s", url, exc)
        return None


def search_web(query: str, max_results: int = 5,
               search_url: str = DEFAULT_SEARCH_URL) -> list[dict]:
    """Search via ddgs (free, no API key), falling back to Bing/DDG HTML."""
    results: list[dict] = []
    # 1) Primary: ddgs library (handles bot-headers & multiple engines cleanly)
    try:
        from ddgs import DDGS

        with DDGS() as ddgs:
            raw = list(ddgs.text(query, max_results=max_results))
        for item in raw:
            url = (item.get("href") or item.get("url") or "").strip()
            title = (item.get("title") or "").strip()
            snippet = re.sub(r"\s+", " ", (item.get("body") or item.get("snippet") or "")).strip()
            if url.startswith("http") and title:
                results.append({"title": title, "url": url, "snippet": snippet})
            if len(results) >= max_results:
                break
    except Exception as exc:
        logger.debug("ddgs search failed (%s); falling back to HTML search.", exc)

    # 2) Fallback: Bing HTML, then DuckDuckGo HTML
    if not results:
        bing_url = BING_SEARCH_URL + "?" + urllib.parse.urlencode({"q": query, "count": 10})
        markup = _http_get_text(bing_url)
        if markup:
            results = _parse_bing_html(markup, max_results=max_results)
    if not results:
        url = search_url + "?" + urllib.parse.urlencode({"q": query})
        markup = _http_get_text(url)
        if markup:
            results = _parse_ddg_html(markup, max_results=max_results)
    logger.info("Web search '%s' → %d results", query[:60], len(results))
    return results


def _job_board_results(query: str) -> list[dict]:
    """Build real job-board search links for job queries (with filters)."""
    q = (query or "").strip()
    keywords = re.sub(
        r"\b(?:find|search|for me|please|jobs?|openings?|vacanc(?:y|ies)|"
        r"with filters?|with filter|current|latest)\b",
        " ", q, flags=re.IGNORECASE,
    )
    keywords = re.sub(r"\s+", " ", keywords).strip(" .,?!")
    location = ""
    m = re.search(r"\bin\s+([A-Za-z ]+)$", keywords, re.IGNORECASE)
    if m:
        location = m.group(1).strip()
        keywords = keywords[: m.start()].strip()
    kw_slug = keywords.replace(" ", "-").lower() if keywords else ""
    kw_enc = urllib.parse.quote_plus(keywords or "jobs")
    loc_enc = urllib.parse.quote_plus(location)
    links = [
        (
            "LinkedIn Jobs" + (f" — {keywords}" if keywords else "") + (f" in {location}" if location else ""),
            "https://www.linkedin.com/jobs/search/?" + urllib.parse.urlencode(
                {"keywords": keywords or "jobs", "location": location}
            ),
            "Search and filter jobs by role, location, experience and date posted on LinkedIn.",
        ),
        (
            "Indeed Jobs" + (f" — {keywords}" if keywords else "") + (f" in {location}" if location else ""),
            "https://in.indeed.com/jobs?q=" + kw_enc + ("&l=" + loc_enc if location else ""),
            "Search open jobs with filters for salary, remote work and experience on Indeed.",
        ),
        (
            "Naukri Jobs" + (f" — {keywords}" if keywords else "") + (f" in {location}" if location else ""),
            ("https://www.naukri.com/" + kw_slug + "-jobs" if kw_slug else "https://www.naukri.com/"),
            "Browse jobs in India with filters for location, experience and salary on Naukri.",
        ),
    ]
    return [{"title": t, "url": u, "snippet": s} for t, u, s in links]


def fetch_page_text(url: str, max_chars: int = MAX_PAGE_CHARS) -> str:
    """Fetch a web page and return cleaned visible text (trimmed)."""
    markup = _http_get_text(url)
    if not markup:
        return ""
    text = _html_to_text(markup)
    return text[:max_chars].strip()


# ---------------------------------------------------------------------------
# Playwright browser automation
# ---------------------------------------------------------------------------

def browser_search(query: str, headless: bool = False) -> dict:
    """Open Chrome with Playwright, search DuckDuckGo, and read results.

    Returns {"ok": bool, "results": [...], "error": str}. Falls back to
    requests-only search when Playwright or Chrome is unavailable.
    """
    try:
        from playwright.sync_api import sync_playwright

        with sync_playwright() as p:
            browser = None
            try:
                browser = p.chromium.launch(channel="chrome", headless=headless)
            except Exception:
                try:
                    browser = p.chromium.launch(headless=headless)
                except Exception as exc:
                    raise RuntimeError(f"No usable browser: {exc}") from exc
            page = browser.new_page(user_agent=USER_AGENT)
            page.goto(
                BING_SEARCH_URL + "?" + urllib.parse.urlencode({"q": query}),
                timeout=30_000,
                wait_until="domcontentloaded",
            )
            page.wait_for_timeout(1500)
            items = page.eval_on_selector_all(
                'li.b_algo',
                """els => els.slice(0, 5).map(el => {
                    const a = el.querySelector('h2 a');
                    const s = el.querySelector('p');
                    return {
                        title: a ? a.innerText.trim() : '',
                        url: a ? a.href : '',
                        snippet: s ? s.innerText.trim() : ''
                    };
                })""",
            )
            if not headless:
                page.wait_for_timeout(4000)
            browser.close()
            results = [r for r in items if r.get("url") and r.get("title")]
            if not results:
                raise RuntimeError("Browser search returned no results")
            return {"ok": True, "results": results, "error": ""}
    except Exception as exc:
        logger.info("Browser search unavailable (%s); using HTTP search.", exc)
        results = search_web(query)
        if results:
            return {"ok": True, "results": results, "error": ""}
        return {"ok": False, "results": [], "error": str(exc)}


# ---------------------------------------------------------------------------
# Local LLM summarisation
# ---------------------------------------------------------------------------

def _select_chat_model(ollama_base: str = OLLAMA_BASE) -> str | None:
    try:
        req = urllib.request.Request(
            f"{ollama_base.rstrip('/')}/api/tags", headers={"User-Agent": USER_AGENT}
        )
        with urllib.request.urlopen(req, timeout=CONNECT_TIMEOUT) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        names = [m.get("name", "") for m in data.get("models", [])]
    except Exception:
        return None
    for pref in ("qwen2.5:3b", "qwen3:4b", "llama3.2:3b", "qwen2:1.5b"):
        for name in names:
            if name == pref or name.startswith(pref.split(":")[0]):
                return name
    # Avoid picking a vision-only model for text summarisation if possible
    for name in names:
        if "llava" not in name and "moondream" not in name:
            return name
    return None


def summarise_with_sources(
    query: str, results: list[dict], *, ollama_base: str = OLLAMA_BASE
) -> str:
    """Use the local chat model to summarise search results with sources.

    Falls back to a plain snippet summary if Ollama is unavailable.
    """
    source_lines = []
    for i, item in enumerate(results, 1):
        source_lines.append(
            f"[{i}] {item['title']}\nURL: {item['url']}\n{item.get('snippet', '')}"
        )
    source_block = "\n\n".join(source_lines)
    fallback = (
        f"Here are the top search results for: {query}\n\n"
        + "\n\n".join(
            f"[{i}] {item['title']} — {item['url']}"
            + (f"\n{item['snippet']}" if item.get("snippet") else "")
            for i, item in enumerate(results, 1)
        )
    )

    model = _select_chat_model() if ollama_base == OLLAMA_BASE else _select_chat_model(ollama_base)
    if not model:
        return fallback

    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a helpful research assistant. Summarise the search "
                    "results in a short, clear answer. Use only the provided "
                    "results. Cite sources with [1], [2], etc. Never invent facts."
                ),
            },
            {
                "role": "user",
                "content": f"Question: {query}\n\nSearch results:\n{source_block}",
            },
        ],
        "stream": False,
        "options": {"num_predict": 384, "temperature": 0.3},
    }
    try:
        req = urllib.request.Request(
            f"{ollama_base.rstrip('/')}/api/chat",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=SUMMARY_TIMEOUT) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        answer = (data.get("message", {}).get("content") or "").strip()
    except Exception as exc:
        logger.warning("Local summarisation failed: %s", exc)
        answer = ""

    if not answer:
        answer = fallback
    else:
        # Always append references so sources are visible
        refs = "\n".join(
            f"[{i}] {item['title']} — {item['url']}"
            for i, item in enumerate(results, 1)
        )
        answer += f"\n\nSources:\n{refs}"
    return answer


# ---------------------------------------------------------------------------
# OnlineResearcher
# ---------------------------------------------------------------------------

class OnlineResearcher:
    """Checks connectivity, runs searches, and summarises with sources.

    Usage::

        researcher = OnlineResearcher(config)
        researcher.research("latest AI news", callback=lambda text, err: ...)
    """

    def __init__(self, config=None) -> None:
        self._config = config
        self._max_results = int(config.get("online.max_results", 5)) if config else 5
        self._search_url = str(
            config.get("online.search_engine_url", DEFAULT_SEARCH_URL)
        ) if config else DEFAULT_SEARCH_URL
        self._timeout = float(config.get("online.timeout_sec", 15)) if config else 15.0
        self._ollama_base = (
            str(config.get("ai.ollama_base", OLLAMA_BASE)).rstrip("/")
            if config is not None
            else OLLAMA_BASE
        )
        self._enabled = bool(config.get("online.enabled", True)) if config else True
        self._browser_enabled = bool(
            config.get("online.browser_automation", True)
        ) if config else True
        self._lock = threading.Lock()
        self._busy = False
        self._last_check: tuple[float, bool] | None = None

    # ------------------------------------------------------------------
    # Internet availability (cached briefly)
    # ------------------------------------------------------------------

    def is_online(self, force: bool = False) -> bool:
        with self._lock:
            if not force and self._last_check is not None:
                ts, val = self._last_check
                if time.time() - ts < 20:
                    return val
        val = check_internet()
        with self._lock:
            self._last_check = (time.time(), val)
        return val

    # ------------------------------------------------------------------
    # Search
    # ------------------------------------------------------------------

    def search(self, query: str) -> list[dict]:
        return search_web(
            query, max_results=self._max_results, search_url=self._search_url
        )

    def browse(self, query: str, headless: bool = False) -> dict:
        if not self._browser_enabled:
            return {"ok": False, "results": [], "error": "Browser automation is disabled in config."}
        return browser_search(query, headless=headless)

    # ------------------------------------------------------------------
    # Research (background)
    # ------------------------------------------------------------------

    def research(
        self,
        query: str,
        *,
        callback: Callable[[str, str | None], None] | None = None,
        use_browser: bool = False,
    ) -> None:
        """Run search + fetch + summarise in a background thread."""
        query = (query or "").strip()
        if not query:
            if callback:
                callback("", "Please give me something to search for.")
            return
        if not self._enabled:
            if callback:
                callback("", "Online features are disabled in settings.")
            return

        with self._lock:
            if self._busy:
                if callback:
                    callback("", "A search is already running. Please wait.")
                return
            self._busy = True

        threading.Thread(
            target=self._research_worker,
            args=(query, callback, use_browser),
            daemon=True,
            name="online-research",
        ).start()

    def _research_worker(
        self,
        query: str,
        callback: Callable[[str, str | None], None] | None,
        use_browser: bool,
    ) -> None:
        try:
            if not self.is_online(force=True):
                if callback:
                    callback(
                        "",
                        "I cannot reach the internet right now. Please check your "
                        "connection. Local features still work offline.",
                    )
                return

            results: list[dict] = []
            if use_browser and self._browser_enabled:
                res = browser_search(query, headless=False)
                if res.get("ok"):
                    results = res["results"]
            if not results:
                results = self.search(query)

            # Job requests: always include direct job-board search links
            if "job" in query.lower():
                board_links = _job_board_results(query)
                existing = {item.get("url") for item in results}
                results = board_links + [r for r in results if r.get("url") not in existing]
                results = results[: max(self._max_results, 5)]

            if not results:
                if callback:
                    callback(
                        "",
                        "The web search returned no results. The search service may "
                        "be unavailable right now.",
                    )
                return

            # Enrich snippets with page text for better summaries (best effort)
            for item in results[:3]:
                page_text = fetch_page_text(item["url"], max_chars=1200)
                if page_text:
                    item["snippet"] = (
                        (item.get("snippet", "") + "\n" + page_text).strip()
                    )[:1800]

            answer = summarise_with_sources(query, results, ollama_base=self._ollama_base)
            if callback:
                callback(answer, None)
        except Exception as exc:
            logger.exception("Online research failed: %s", exc)
            if callback:
                callback("", f"Online research failed: {exc}")
        finally:
            with self._lock:
                self._busy = False
