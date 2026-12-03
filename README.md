# AI Content Policy Pack

What YouTube, TikTok, Meta (Facebook, Instagram, Threads) and X say about AI-generated content, as a skill your
coding agent can read: when AI content must be labelled, what loses monetization or reach, and what is banned
outright.

Rules are **short quotes from the platform's own pages**, each section with its **source URL** and the **date it
was last checked**. The few lines that are not quotes are marked "paraphrase". No third-party blog posts. A checker
in CI fails the build when a section loses its source or date, goes stale, or quotes too much.

## Why

The rules sit in scattered help pages and change without much notice: YouTube's monetization page now has
sections on AI personas and on shocking AI clips, and X replaced its creator payout programme in September 2026.
Models trained months ago may not know the current wording. This pack gives your agent the current text, dated, so it can check a
plan before you spend a render on it.

## What's inside

```
skills/ai-content-policy/
  SKILL.md            when to use the pack, a publish checklist, rules for answering
  REFRESH.md          how to re-check every source
  platforms/
    youtube.md        repetitive/inauthentic content, AI personas on sensitive topics, disclosure, spam, kids
    tiktok.md         AI labels, C2PA auto labels, banned AIGC, unoriginal content
    meta.md           AI labels on Facebook/Instagram/Threads, Facebook's unoriginal-content penalties
    x.md              synthetic media, duplicate content, Original Content Rewards
tools/check_freshness.py   source + date + quote-length checker
```

## Install

**Claude Code, for all projects:**

```sh
git clone https://github.com/OWNER/ai-content-policy-pack
cp -r ai-content-policy-pack/skills/ai-content-policy ~/.claude/skills/
```

On Windows PowerShell:

```powershell
Copy-Item -Recurse ai-content-policy-pack\skills\ai-content-policy $HOME\.claude\skills\
```

**Claude Code, one project only:** copy the folder into that project's `.claude/skills/`.

**Other agents (Cursor, Codex, Gemini CLI, ...):** copy the folder into your project and point your rules file or
`AGENTS.md` at it:

```md
Before planning or publishing AI-generated content, read skills/ai-content-policy/SKILL.md.
```

## Example

> **You:** I'm making an AI-narrated finance explainer with a realistic AI host. Can it be monetized on YouTube,
> and does it need a label?
>
> **Agent:** YouTube does not monetize "AI-generated personas to deliver information on sensitive topics", and
> finances is one of the named topics (youtube.md section 4, source support.google.com/youtube/answer/1311392,
> checked 2026-12-03). A realistic AI host likely needs the disclosure for content "that seems realistic"
> (section 5). My reading: drop the persona or change the subject before you produce it.

## Keeping it current

Each section carries `Checked: YYYY-MM-DD`. CI runs the checker on every push and every Monday; a section older
than 30 days fails it, so the scheduled run goes red until someone refreshes (forks included). To refresh, follow
[REFRESH.md](skills/ai-content-policy/REFRESH.md). Several platform pages render with JavaScript or block plain
fetchers, so use a real browser tool for those.

The checker does **not** compare quotes with the live pages: that is the refresh. If you spot a quote that no
longer matches its page, open an issue with the link.

```sh
python tools/check_freshness.py              # check the pack
python -m unittest discover -s tests         # run the tests
```

## Contributing

New platforms and corrections are welcome. Every addition needs a link to the platform's own page, a checked
date, and quotes of about 25 words or fewer (the checker's hard limit is 30). See [CONTRIBUTING.md](CONTRIBUTING.md).

## Not legal advice

This pack quotes public platform pages for convenience. It is not legal advice and is not affiliated with or
endorsed by Google, YouTube, TikTok, Meta or X. The platforms' live pages are the authority; check them before
you rely on a rule. Quoted text belongs to its publishers and is quoted briefly for reference, with links.

## License

MIT for the code and our own text. See [LICENSE](LICENSE).
