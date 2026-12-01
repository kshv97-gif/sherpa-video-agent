# Style guide: Bucket A explainer videos (getting started, earn, platform)

**Reference:** Zerodha Varsity, Technical Analysis module, Chapter 1 ("Introduction to technicals"). It runs 5:40; ours run 3:00–4:00. Sources: the full transcript (Google Doc, "Explainer video" tab) and 17 frames.

---

## 1. What the reference does, beat by beat

| Time | Beat | What happens | Frames |
|---|---|---|---|
| 0:00–1:04 | **Cold open with real data** | A question to the viewer ("are you aware of the similarities between 1929 and 2008?"), then archival footage, then a chart that builds itself. It ends on a rhetorical question ("coincidence, or history repeating?") and then names the topic. | Trading-floor footage inside a retro window; empty axes; line draws in; callouts *All Time High 381.2*, *Market Crash*, *83.4%* |
| 1:04–1:28 | **Host intro and music sting** | The presenter says who they are and names the series. | Host at desk, medium shot |
| 1:28–1:53 | **Frame the goal** | Links to the previous lesson, then says what you'll be able to do (have a point of view: price, risk, reward). | Host |
| 1:53–3:52 | **Everyday analogy** | A tourist on a foreign food street. Two options: research every vendor, or watch the crowd. | Flat 2D cartoon: orange character, blue car, three stalls, yellow choice arrows, a spotlight on the busy stall |
| 3:52–4:36 | **Map the analogy to the concept** | Option 1 is fundamental analysis and option 2 is technical analysis, followed by a definition. | Host, plus a definition card ("Analysing stocks based on –") typed out word by word |
| 4:36–5:00 | **List the core rules** | Four assumptions, one at a time. | Dark overlay on the desk, the host's hand points at a yellow bullet, the key word is underlined |
| 5:00–5:22 | **Clear up a common confusion** | "Is TA better than FA? Don't go down that path." | Host; balance scale with a labelled box; professor mascot |
| 5:22–5:40 | **Key takeaways** | 5 bullets, music out. | "KEY TAKEAWAYS" retro window with scrollbar and cursor |

**The pattern:** hook, then promise, then a picture in the viewer's head, then the real term, then the rules, then a myth busted, then takeaways. Every new term is pinned to something the viewer already pictured.

## 2. Voice and script rules

- **Second person and conversational.** Lines like "you're on a vacation…" or "now imagine…". The narrator talks to one person.
- **Questions move the script along.** It opens on a question, asks one at the end of the hook, and asks one before the analogy ("how would you decide…?").
- **Signpost words** like "now", "so", "the first… the second…" tell the viewer where they are.
- **Define a term the moment it appears**, in one plain sentence.
- **Real numbers on screen, said out loud** (381, 83%), each with a date or label.
- **One idea per sentence.** About 140–150 spoken words per minute, so a **3:30 video is about 500 VO words**, with a hard limit of 600.
- **Calm, sure delivery.** No hype words and no exclamation marks.

## 3. Visual system

| Element | Spec (from the frames) |
|---|---|
| Background | Light-blue graph-paper grid. Grey grid for "concept" scenes. Near-black for emphasis or chalkboard. |
| Frame device | A **retro OS window**: blue title bar with two black rules, minimize/maximize/close boxes or three yellow dots, and a **black dotted drop shadow** offset bottom-left. Everything sits inside one: footage, charts, cards. |
| Title tags | A small window with a yellow or blue bar and bold black sans text ("Dow Jones Industrial Average", "Technical Analysis ○○○") |
| Type | Bold geometric sans (Inter or Helvetica Bold feel), black on white. Headlines in blue on dark scenes. |
| Accents | Yellow bullet dots; blue and yellow diagonal stripe stacks in the corner; blue gears; a sparkle glyph |
| Data callouts | Label chips in blue or red fill, **green arrow = up or good**, **red arrow = down or loss**, dashed guide lines, % chips |
| Illustration | Flat 2D characters with thick outlines (orange protagonist), simple props, and a **spotlight** that dims everything except the answer |
| Mascot | Small line-drawn professor (glasses, tie) in a corner during concept scenes |
| Host (A-roll) | Medium shot at a desk with a laptop, warm practical lights, and a second side angle used for variety. Hands-only insert over a dark overlay for lists. |
| Logo | Fixed top-right bug for the whole video |
| Takeaways | Always the last scene: a "KEY TAKEAWAYS" window with red bullets, scrollbar and cursor |

## 4. Sound

- **BGM:** a soft upbeat lo-fi or corporate bed under the cold open, a short **sting** under the title or host intro, a quieter bed under the explanation, and the music returns at the end.
- **SFX (inferred from the motion style, since the transcript only marks [Music]):** UI pops when windows open, a typing tick for typed text, whooshes on transitions, a soft "ding" when a callout lands, and pencil or chalk scratches on chalkboard inserts.
- Sound never fights the VO. Duck the music about 12 dB under speech.

## 5. How this maps to Sherpa (the template the agent fills)

| # | Scene | Length | Sherpa source in the article |
|---|---|---|---|
| 1 | **Cold open**: a question plus the article's own vignette or numbers | 0:20–0:30 | The opening vignette ("A listener taps to unlock…") or the headline numbers |
| 2 | **Title sting** | 0:05 | Article title |
| 3 | **Promise**: what you'll know by the end | 0:10–0:15 | Article subtitle and "In short" |
| 4 | **Picture it**: the walkthrough | 0:40–0:60 | The article's own example (worked example, sample, steps). **Use the article's example. Don't invent an analogy.** |
| 5 | **The real terms**: definitions and numbers | 0:40–0:60 | Definitions and tables in the article |
| 6 | **The rules**: list reveal | 0:20–0:40 | Steps, criteria or targets |
| 7 | **Myth bust**: mistakes to avoid | 0:20–0:30 | "Mistakes to avoid" |
| 8 | **Key takeaways and CTA**: "read the full article" | 0:15–0:20 | "In short" plus link |

**Differences from Varsity, and why:**
- **The analogy slot uses the article's own example.** Varsity invents analogies (the food street), but our rule is no invented content. If an analogy really helps, the agent must mark it `[ANALOGY – not in article, needs approval]`.
- **The host is optional.** Every host line is written so it also works as **VO over animation**. Scenes are tagged `HOST/VO`, so production can choose on-camera or voice-only without rewriting.
- **Disclaimers are mandatory.** Earn articles say "amounts you can earn, not amounts we promise" and "the contract is final, this article is indicative". Both go on the takeaways card.
- **Figures marked with an asterisk** (`$200 *`, `30% *`) carry an asterisk on the site. Show the asterisk exactly as the site does, but **never write footnote text for it**: the article doesn't say what it means. The fact-check flags every one, and the footnote wording comes from the Earn team.
- **Keep the article's hedges on screen**, not just in the VO. If the article says "usually", "up to" or "may", the on-screen label says it too (for example *Usually paid by the 15th*). Sound and motion cues tied to a date land on that hedged label, never on a bare date.
- **Never add a qualifier the article doesn't use, and never paraphrase one it does.** If the article says "the usual reason a bank rejects a transfer", the chip says exactly that, not "Usual cause".
