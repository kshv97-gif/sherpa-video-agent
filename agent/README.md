# Sherpa video agent

Turns a Sherpa Academy URL into a video package: an article breakdown, a screenplay, a storyboard, and a fact-check.

```
fetch → classify → extract → screenplay → fact-check → (revise once) → storyboard → number + pacing checks → packages/<bucket>_<slug>.md
```

| File | Role |
|---|---|
| `sherpa_video_agent.py` | The pipeline |
| `prompts/extract.md` | Pulls out the core idea, points, examples and figures, each with a verbatim quote |
| `prompts/screenplay.md` | VO / BGM / SFX / visual notes, length and pace rules, and the rules for staying true to the article |
| `prompts/storyboard.md` | Shot table: timing, frame, on-screen text, motion, transitions, audio |
| `prompts/factcheck.md` | Checks every claim against the article and builds the reviewer flags |
| `../style_guide_bucket_A.md` | House style for explainers and FAQ shorts (from Zerodha Varsity) |
| `../style_guide_bucket_B.md` | *To come*, once the craft-channel reference is in |
| `../packages/A_where-your-money-comes-from.md` | Approved example, used as the format reference in the prompts |

**Two checks that don't use the model** run on every package:
- every `$`, `%`, words, days and hours figure on screen must appear in the article
- every scene's VO must run at 115–165 words per minute for its time range

## Run

```bash
pip install pydantic
export OPENROUTER_API_KEY=sk-or-...   # in ~/.zshrc
python agent/sherpa_video_agent.py https://sherpa.pocketfm.com/academy/earn/get-paid
python agent/sherpa_video_agent.py --all-bucket A --skip-existing
python agent/sherpa_video_agent.py "https://sherpa.pocketfm.com/academy/faqs?answer=can-i-write-under-a-pen-name"
python agent/sherpa_video_agent.py --offline <url>     # fetch + bucket only, no API calls
```

Calls go through OpenRouter. The model is set by `MODEL` in `sherpa_video_agent.py`: `anthropic/claude-haiku-5.5` for testing, `anthropic/claude-opus-5.5` for production. Each run prints its token use and cost. Bucket B runs fail with a clear message until `style_guide_bucket_B.md` exists.
