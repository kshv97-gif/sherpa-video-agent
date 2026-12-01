# Sherpa video agent

Turns a [Sherpa Academy](https://sherpa.pocketfm.com/academy) article into a video-ready package: an article breakdown, a 3–4 minute screenplay (VO, BGM, SFX, visual notes), a shot-by-shot storyboard, and a fact-check that flags anything not supported by the article.

## How it works

One agent handles every article:

1. **Read** the article (or a single FAQ answer) from its URL.
2. **Bucket** it ([content_buckets.md](content_buckets.md)):
   - **A, getting started / explainer:** platform, earnings, process. Styled after Zerodha Varsity explainers.
   - **B, writer craft:** how to write. Covers the top 3–4 points in depth and points to the article for the rest. Styled after a writing-craft YouTube channel ([style_guide_bucket_B.md](style_guide_bucket_B.md)).
   - **FAQ:** one video under a minute per question.
3. **Extract** the core idea, key points, examples and figures, each with a verbatim quote.
4. **Write the screenplay** in the bucket's house style ([style_guide_bucket_A.md](style_guide_bucket_A.md)).
5. **Fact-check** every claim against the article, then do one rewrite if anything is unsupported.
6. **Storyboard** the approved screenplay.
7. **Run automatic checks:** every figure on screen must appear in the article, and every scene's voiceover pace must be 115–165 wpm.

## Run

```bash
python3 -m venv agent/.venv && agent/.venv/bin/pip install pydantic
export OPENROUTER_API_KEY=sk-or-...
agent/.venv/bin/python agent/sherpa_video_agent.py https://sherpa.pocketfm.com/academy/earn/get-paid
```

More options are in [agent/README.md](agent/README.md).

## Repo layout

| Path | What |
|---|---|
| `agent/` | The pipeline and its prompts |
| `packages/` | Generated packages. The two `A_how-to-earn…` / `A_where-your-money…` files are hand-written references |
| `content_buckets.md`, `buckets.json` | How every Academy article is bucketed |
| `style_guide_bucket_A.md` | House style for explainers and FAQ shorts |
| `style_guide_bucket_B.md` | House style for craft videos |
