"""Sherpa article -> video package agent.

Pipeline (fixed order, code-controlled):
  1. fetch      read the article (or one FAQ answer) from its URL
  2. classify   bucket A (explainer) / B (craft) / FAQ short / out of scope
  3. extract    core idea, key points, examples, figures, caveats (each with a source quote)
  4. screenplay VO, BGM, SFX, visual notes per scene, in the bucket's house style
  5. storyboard shots with timing, frames, on-screen text, motion, transitions
  6. factcheck  deterministic number check + claim-by-claim check against the article
  7. revise     one repair pass if anything is unsupported, then re-check
  8. write      packages/<bucket>_<slug>.md

Usage:
  python sherpa_video_agent.py https://sherpa.pocketfm.com/academy/earn/get-paid
  python sherpa_video_agent.py --all-bucket A          # every Bucket A article in buckets.json
  python sherpa_video_agent.py "https://sherpa.pocketfm.com/academy/faqs?answer=can-i-write-under-a-pen-name"
  python sherpa_video_agent.py --offline <url>         # steps 1-2 only, no API calls

Needs: pip install pydantic ; OPENROUTER_API_KEY in the environment. Calls go through OpenRouter.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent          # project folder
PROMPTS = Path(__file__).resolve().parent / "prompts"
OUT = ROOT / "packages"
MODEL = "anthropic/claude-haiku-5.5"      # testing; switch to anthropic/claude-opus-5.5 for production
BASE = "https://sherpa.pocketfm.com"

# ---------------------------------------------------------------- 1. fetch


class _TextParser(HTMLParser):
    SKIP = {"script", "style", "nav", "footer", "header", "svg"}
    BLOCK = {"p", "li", "h1", "h2", "h3", "h4", "tr", "div", "br", "table", "blockquote"}

    def __init__(self):
        super().__init__()
        self.out: list[str] = []
        self.skip = 0

    def handle_starttag(self, tag, attrs):
        if tag in self.SKIP:
            self.skip += 1
        elif tag in ("h2", "h3"):
            self.out.append("\n\n## ")
        elif tag == "li":
            self.out.append("\n- ")
        elif tag in ("td", "th"):
            self.out.append(" | ")
        elif tag in self.BLOCK:
            self.out.append("\n")

    def handle_endtag(self, tag):
        if tag in self.SKIP:
            self.skip -= 1
        elif tag in self.BLOCK:
            self.out.append("\n")

    def handle_data(self, data):
        if not self.skip:
            self.out.append(data)


@dataclass
class Article:
    url: str
    slug: str
    section: str
    title: str
    subtitle: str
    text: str
    is_faq: bool = False
    words: int = field(init=False)

    def __post_init__(self):
        self.words = len(self.text.split())


def _get(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (sherpa-video-agent)"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8", "replace")


def _clean(raw: str) -> str:
    p = _TextParser()
    p.feed(raw)
    text = html.unescape("".join(p.out))
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n\s*\n\s*\n+", "\n\n", text)
    # drop site chrome that survives the parser
    for junk in ("You need to enable JavaScript to run this app.", "Spinner Gradient Icon", "Loading",
                 "Share the link to this article with a friend.", "Was this article helpful?"):
        text = text.replace(junk, "")
    return text.strip()


def fetch(url: str) -> Article:
    u = urllib.parse.urlparse(url)
    parts = [p for p in u.path.split("/") if p]          # ['academy', section, slug]
    qs = urllib.parse.parse_qs(u.query)
    raw = _get(url)
    if "answer" in qs:                                    # a single FAQ answer
        return _fetch_faq(url, raw, qs["answer"][0])
    if len(parts) < 3 or parts[0] != "academy":
        raise SystemExit(f"Not a Sherpa Academy article URL: {url}")
    title = re.search(r"<title>(.*?)</title>", raw, re.S)
    desc = re.search(r'name="description" content="([^"]*)"', raw)
    title_s = html.unescape(title.group(1)).replace(" – Pocket FM", "").strip() if title else parts[2]
    text = _clean(raw)
    # keep from the title onward, stop at the "Up next" footer
    start = text.find(title_s)
    text = text[start:] if start >= 0 else text
    text = re.split(r"\n\s*Up next", text)[0]
    return Article(url, parts[2], parts[1], title_s, html.unescape(desc.group(1)) if desc else "", text)


def _fetch_faq(url: str, raw: str, answer_slug: str) -> Article:
    lines = [l.strip() for l in _clean(raw).split("\n") if l.strip()]
    # questions are the lines whose slug matches answer_slug
    def slugify(s):
        return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")
    for i, line in enumerate(lines):
        if slugify(line)[:60] == answer_slug[:60]:
            body = []
            for l in lines[i + 1:]:
                if l.startswith("Did this answer help"):
                    break
                body.append(l)
            return Article(url, answer_slug, "faqs", line, body[0] if body else "", "\n".join(body), is_faq=True)
    raise SystemExit(f"FAQ answer '{answer_slug}' not found on the FAQ page")


# ---------------------------------------------------------------- 2. classify

A_SECTIONS = {"getting-started", "earn"}
B_SECTIONS = {"build-characters", "genre-guides", "plan-your-story", "write-your-episodes", "learn-from-the-hits"}
OUT_SECTIONS = {"editor-live", "writer-stories"}
A_OVERRIDES = {"how-listeners-find-your-story", "share-your-story-outside-the-app", "why-listeners-drop"}


def classify(a: Article) -> str:
    """Rule-based first (matches content_buckets.md); buckets.json wins if the URL is listed."""
    listed = ROOT / "buckets.json"
    if listed.exists():
        for row in json.loads(listed.read_text()):
            if row["url"].rstrip("/") == a.url.split("?")[0].rstrip("/") and not a.is_faq:
                return {"A_getting_started": "A", "B_writer_craft": "B"}.get(row["bucket"], "OUT")
    if a.is_faq:
        return "FAQ"
    if a.section in OUT_SECTIONS or a.words < 150:
        return "OUT"
    if a.section in A_SECTIONS or a.slug in A_OVERRIDES:
        return "A"
    if a.section in B_SECTIONS or a.section == "grow-your-audience":
        return "B"
    return "UNKNOWN"   # new section: a human decides (see content_buckets.md rule)


# ---------------------------------------------------------------- model calls (OpenRouter)

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
SPEND = {"usd": 0.0, "calls": 0, "in": 0, "out": 0}
PRICES = {"anthropic/claude-haiku-5.5": (0.10, 0.50), "anthropic/claude-opus-5.5": (4.0, 20.0)}  # $/M tokens


def _call(system: str, user: str, step: str, effort: str, response_format: dict | None = None,
          max_tokens: int = 32000) -> str:
    """One chat completion through OpenRouter (stdlib only). Tracks cost from OpenRouter's usage report."""
    import os
    import time
    import urllib.error
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        raise SystemExit("OPENROUTER_API_KEY is not set in this shell (open a new terminal, or run via `zsh -ic`).")
    body = {
        "model": MODEL,
        "max_tokens": max_tokens,
        "reasoning": {"effort": effort},
        "usage": {"include": True},
        "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}],
    }
    if response_format:
        body["response_format"] = response_format
    req = urllib.request.Request(
        OPENROUTER_URL, data=json.dumps(body).encode(), method="POST",
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json",
                 "X-Title": "sherpa-video-agent"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=600) as r:
                data = json.loads(r.read())
            break
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "replace")[:500]
            if e.code in (429, 500, 502, 503, 504) and attempt < 2:
                time.sleep(5 * (attempt + 1))
                continue
            raise RuntimeError(f"{step}: OpenRouter HTTP {e.code}: {detail}") from None
    if "error" in data:
        raise RuntimeError(f"{step}: OpenRouter error: {data['error']}")
    choice = data["choices"][0]
    u = data.get("usage") or {}
    SPEND["calls"] += 1
    SPEND["in"] += u.get("prompt_tokens", 0)
    SPEND["out"] += u.get("completion_tokens", 0)
    cost = u.get("cost")
    if not cost:   # estimate from list prices if OpenRouter omits it or reports 0
        pin, pout = PRICES.get(MODEL, (0, 0))
        cost = (u.get("prompt_tokens", 0) * pin + u.get("completion_tokens", 0) * pout) / 1e6
    SPEND["usd"] += float(cost)
    print(f"    {step}: {u.get('prompt_tokens', 0)} in / {u.get('completion_tokens', 0)} out tokens, "
          f"${float(cost):.6f}", file=sys.stderr)
    reason = choice.get("finish_reason") or choice.get("native_finish_reason")
    if reason in ("length", "max_tokens"):
        raise RuntimeError(f"{step}: output hit max_tokens; raise the limit")
    if reason in ("content_filter", "refusal"):
        raise RuntimeError(f"{step}: model declined")
    return (choice["message"].get("content") or "").strip()


def generate(system: str, user: str, step: str, effort: str = "high") -> str:
    """Long-form markdown generation. Reasoning counts toward max_tokens on OpenRouter, so leave room."""
    return _call(system, user, step, effort, max_tokens=64000)


def _strict(schema: dict) -> dict:
    """JSON-schema strict mode: every object closed and fully required; inline $defs."""
    defs = schema.pop("$defs", {})

    def fix(node):
        if isinstance(node, dict):
            if "$ref" in node:
                return fix(dict(defs[node["$ref"].split("/")[-1]]))
            node = {k: fix(v) for k, v in node.items() if k != "title"}
            if node.get("type") == "object":
                node["additionalProperties"] = False
                node["required"] = list(node.get("properties", {}))
            return node
        if isinstance(node, list):
            return [fix(n) for n in node]
        return node
    return fix(schema)


def structured(system: str, user: str, schema, step: str):
    """Schema-constrained JSON, validated with pydantic; one retry on invalid output."""
    fmt = {"type": "json_schema",
           "json_schema": {"name": schema.__name__, "strict": True, "schema": _strict(schema.model_json_schema())}}
    last = None
    for _ in range(2):
        raw = _call(system, user, step, "high", response_format=fmt, max_tokens=32000)
        raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw)
        try:
            return schema.model_validate_json(raw)
        except Exception as e:  # pydantic.ValidationError
            last = e
            print(f"    {step}: invalid JSON, retrying", file=sys.stderr)
    raise RuntimeError(f"{step}: model output failed schema validation: {last}")


# ---------------------------------------------------------------- 3-7. LLM steps

def _prompt(name: str) -> str:
    return (PROMPTS / name).read_text()


def _style(bucket: str) -> str:
    f = {"A": "style_guide_bucket_A.md", "FAQ": "style_guide_bucket_A.md", "B": "style_guide_bucket_B.md"}[bucket]
    p = ROOT / f
    if not p.exists():
        raise SystemExit(f"{f} is missing. Bucket {bucket} needs its style guide before it can run.")
    return p.read_text()


def _example(bucket: str) -> str:
    ex = {"A": "A_where-your-money-comes-from.md", "FAQ": None, "B": None}[bucket]
    return (OUT / ex).read_text() if ex and (OUT / ex).exists() else ""


def _schemas():
    from pydantic import BaseModel

    class Quoted(BaseModel):
        item: str
        source_quote: str          # verbatim span from the article

    class Figure(BaseModel):
        value: str                 # e.g. "$200", "30%", "50,000 words"
        meaning: str
        source_quote: str
        asterisked_on_site: bool

    class Extraction(BaseModel):
        core_idea: str
        key_points: list[Quoted]
        examples: list[Quoted]
        figures: list[Figure]
        mistakes_to_avoid: list[Quoted]
        caveats_and_disclaimers: list[Quoted]
        opening_vignette: str      # "" if none
        top_items_list: str               # craft bucket: the ONE article list the picks come from, named as the article names it
        top_items_list_size: int          # how many items that list has in the article
        top_items_for_video: list[str]    # craft bucket: the 3-4 chosen; else all key points
        left_for_article: list[str]       # craft bucket: the rest
        uncertainties: list[str]          # anything ambiguous / conflicting / unexplained

    class Claim(BaseModel):
        scene: str
        claim: str
        verdict: str               # "supported" | "unsupported" | "framing" | "visual_device"
        source_quote: str          # "" when unsupported
        note: str

    class FactCheck(BaseModel):
        claims: list[Claim]
        flags: list[str]           # for the human reviewer
        passed: bool

    return Extraction, FactCheck


def extract(a: Article, bucket: str):
    Extraction, _ = _schemas()
    user = (f"BUCKET: {bucket}\nTITLE: {a.title}\nSUBTITLE: {a.subtitle}\nURL: {a.url}\n\n"
            f"<article>\n{a.text}\n</article>")
    return structured(_prompt("extract.md"), user, Extraction, "extract")


def screenplay(a: Article, bucket: str, ex) -> str:
    system = _prompt("screenplay.md") + "\n\n<style_guide>\n" + _style(bucket) + "\n</style_guide>"
    sample = _example(bucket)
    if sample:
        system += "\n\n<approved_example>\n" + sample.split("## 3. Storyboard")[0] + "\n</approved_example>"
    user = (f"BUCKET: {bucket}\nTITLE: {a.title}\nURL: {a.url}\n\n"
            f"<extraction>\n{ex.model_dump_json(indent=1)}\n</extraction>\n\n<article>\n{a.text}\n</article>")
    return generate(system, user, "screenplay")


def storyboard(a: Article, bucket: str, script: str) -> str:
    system = _prompt("storyboard.md") + "\n\n<style_guide>\n" + _style(bucket) + "\n</style_guide>"
    sample = _example(bucket)
    if sample and "## 3. Storyboard" in sample:
        system += "\n\n<approved_example>\n## 3. Storyboard" + sample.split("## 3. Storyboard")[1].split("## 4.")[0] + "\n</approved_example>"
    return generate(system, f"<screenplay>\n{script}\n</screenplay>", "storyboard", effort="medium")


def number_check(a: Article, package_text: str) -> list[str]:
    """Deterministic: every money/percent/word-count figure on screen must exist in the article."""
    norm = lambda s: s.replace(",", "")
    art = {norm(n) for n in re.findall(r"\d[\d,]*", a.text)}
    figs = re.findall(r"[$]\s?\d[\d,]*|\d[\d,]*\s?%|\d[\d,]*\s(?:words|days|hours|plays|listeners)", package_text)
    missing = sorted({f for f in figs if norm(re.search(r"\d[\d,]*", f).group()) not in art})
    return [f"Figure '{m}' appears in the package but not in the article" for m in missing]


def factcheck(a: Article, script: str, ex):
    _, FactCheck = _schemas()
    user = (f"<article>\n{a.text}\n</article>\n\n<extraction>\n{ex.model_dump_json(indent=1)}\n</extraction>\n\n"
            f"<screenplay>\n{script}\n</screenplay>")
    return structured(_prompt("factcheck.md"), user, FactCheck, "factcheck")


def revise(a: Article, bucket: str, script: str, fc) -> str:
    bad = [c for c in fc.claims if c.verdict == "unsupported"]
    user = ("Rewrite the screenplay so every unsupported claim below is removed or replaced with what the article "
            "actually says. This covers the VO, the visual notes and any on-screen text. "
            "Keep format, scene count and timing. Change nothing else.\n\n"
            f"<unsupported>\n{json.dumps([c.model_dump() for c in bad], indent=1)}\n</unsupported>\n\n"
            f"<article>\n{a.text}\n</article>\n\n<screenplay>\n{script}\n</screenplay>")
    return generate(_prompt("screenplay.md") + "\n\n" + _style(bucket), user, "revise")


WORDNUM = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10}


def numbering(script: str) -> list[str]:
    """Spoken 'Number one/two/...' in the VO must run 1..N with no gaps or repeats."""
    vo = " ".join(l[2:] for l in script.splitlines() if l.startswith("> "))
    said = [WORDNUM.get(w.lower(), int(w) if w.isdigit() else 0)
            for w in re.findall(r"\bNumber (\w+)\b", vo)]
    said = [n for n in said if n]
    if said and said != list(range(1, len(said) + 1)):
        return [f"Spoken point numbers run {said}; they should run 1 to {len(said)} in order"]
    return []


def pacing(script: str) -> list[str]:
    """VO words per scene vs its time range; Varsity pace is ~140-150 wpm."""
    issues = []
    for sc in re.split(r"### SCENE", script)[1:]:
        vo = " ".join(l[2:] for l in sc.splitlines() if l.startswith("> "))
        m = re.search(r"\((\d+):(\d\d)[–-](\d+):(\d\d)", sc)
        if not m or not vo:
            continue
        dur = (int(m[3]) * 60 + int(m[4])) - (int(m[1]) * 60 + int(m[2]))
        wpm = len(vo.split()) / dur * 60 if dur else 999
        held = "hold" in sc.splitlines()[0].lower()   # takeaways card holds on screen by design
        if wpm > 165 or (wpm < 115 and not held):
            issues.append(f"Scene{sc.splitlines()[0][:40]}: {wpm:.0f} wpm (target 115-165)")
    return issues


# ---------------------------------------------------------------- 8. write

def render(a: Article, bucket: str, ex, script: str, board: str, fc, auto_flags: list[str]) -> str:
    cell = lambda x: x.replace("|", "\\|").replace("\n", " ")   # a pipe inside a quote must not split the table
    rows = "\n".join(f"| {cell(c.scene)} | {cell(c.claim)} | {cell(c.source_quote) or '—'} | "
                     f"{'✅' if c.verdict == 'supported' else '◻️ ' + c.verdict if c.verdict in ('framing', 'visual_device') else '❌'} |"
                     for c in fc.claims)
    num = lambda xs: "\n".join(f"{i}. {x}" for i, x in enumerate(xs, 1)) or "(none)"
    flags = (f"**Automatic checks (numbers, pacing, unresolved claims)**\n{num(auto_flags)}\n\n"
             f"**Fact-checker flags**\n{num(fc.flags)}")
    kp = "\n".join(f"{i}. {k.item}" for i, k in enumerate(ex.key_points, 1))
    exs = "\n".join(f"- {e.item}" for e in ex.examples) or "- (none in article)"
    left = ("\n**In the article only (not in the video):** " + "; ".join(ex.left_for_article)) if ex.left_for_article else ""
    return f"""# Video package: {a.title}

| | |
|---|---|
| Source | {a.url} ({a.words:,} words) |
| Bucket | {bucket} |
| Generated by | sherpa_video_agent.py · {MODEL} |

---

## 1. Article breakdown

**Core idea.** {ex.core_idea}

**Key points**
{kp}

**Examples in the article**
{exs}
{left}

---

{script.strip()}

---

{board.strip()}

---

## 4. Fact-check and flags

| Scene | Claim | Article source | Status |
|---|---|---|---|
{rows}

**⚠️ Flags for a human reviewer**

{flags}
"""


def run(url: str, offline: bool = False) -> Path | None:
    a = fetch(url)
    bucket = classify(a)
    print(f"→ {a.title}  [{a.section}] {a.words} words  bucket={bucket}", file=sys.stderr)
    if offline:
        print(a.text[:1500])
        return None
    if bucket in ("OUT", "UNKNOWN"):
        print(f"  skipped: bucket {bucket} (see content_buckets.md)", file=sys.stderr)
        return None
    ex = extract(a, bucket)
    script = screenplay(a, bucket, ex)
    fc = factcheck(a, script, ex)
    for attempt in (1, 2):   # up to two repair passes
        if fc.passed and not any(c.verdict == "unsupported" for c in fc.claims):
            break
        print(f"  unsupported claims found; revision {attempt} of 2", file=sys.stderr)
        script = revise(a, bucket, script, fc)
        fc = factcheck(a, script, ex)
    board = storyboard(a, bucket, script)
    auto = number_check(a, script + board) + numbering(script) + pacing(script)
    if any(c.verdict == "unsupported" for c in fc.claims):
        auto.insert(0, "UNRESOLVED: unsupported claims remain after two revisions. Do not produce until fixed.")
    OUT.mkdir(exist_ok=True)
    path = OUT / f"{bucket}_{a.slug}.md"
    path.write_text(render(a, bucket, ex, script, board, fc, auto))
    print(f"  wrote {path.relative_to(ROOT)}  (running total: {SPEND['calls']} calls, ${SPEND['usd']:.6f})", file=sys.stderr)
    return path


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url", nargs="?")
    ap.add_argument("--all-bucket", choices=["A", "B"])
    ap.add_argument("--offline", action="store_true", help="fetch + classify only, no API calls")
    ap.add_argument("--skip-existing", action="store_true")
    args = ap.parse_args()
    if args.all_bucket:
        key = {"A": "A_getting_started", "B": "B_writer_craft"}[args.all_bucket]
        urls = [r["url"] for r in json.loads((ROOT / "buckets.json").read_text()) if r["bucket"] == key]
    elif args.url:
        urls = [args.url]
    else:
        ap.error("give a URL or --all-bucket")
    for u in urls:
        slug = u.rstrip("/").split("/")[-1]
        if args.skip_existing and list(OUT.glob(f"*_{slug}.md")):
            continue
        try:
            run(u, args.offline)
        except Exception as e:  # keep the batch going; report at the end of the line
            print(f"  FAILED {u}: {e}", file=sys.stderr)


if __name__ == "__main__":
    main()
