<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset=".github/assets/banner-dark.png">
    <source media="(prefers-color-scheme: light)" srcset=".github/assets/banner-light.png">
    <img src=".github/assets/banner-dark.png" alt="AI content rules your agent can cite: YouTube, TikTok, Meta and X, quoted from the source and dated" width="100%">
  </picture>
</p>

<p align="center">
  <b>What YouTube, TikTok, Meta and X say about AI-generated content, as a skill your coding agent can read.</b><br>
  When AI content must be labelled, what loses monetization or reach, and what is banned outright.
</p>

<p align="center">
  <a href="https://github.com/m1erla/ai-content-policy-pack/actions/workflows/check.yml"><img src="https://github.com/m1erla/ai-content-policy-pack/actions/workflows/check.yml/badge.svg?branch=main" alt="Freshness check"></a>
  <img src="https://img.shields.io/badge/rules_checked-2026--12--03-34d399?style=flat&labelColor=0b0f0e" alt="Rules checked 2026-12-03">
  <img src="https://img.shields.io/badge/platforms-4-34d399?style=flat&labelColor=0b0f0e" alt="4 platforms">
  <img src="https://img.shields.io/badge/Claude_Code-plugin-34d399?style=flat&labelColor=0b0f0e" alt="Claude Code plugin">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-34d399?style=flat&labelColor=0b0f0e" alt="MIT license"></a>
  <a href="CONTRIBUTING.md"><img src="https://img.shields.io/badge/PRs-welcome-34d399?style=flat&labelColor=0b0f0e" alt="PRs welcome"></a>
</p>

<p align="center">
  <a href="#quick-start">Quick start</a> ·
  <a href="#example">Example</a> ·
  <a href="#coverage">Coverage</a> ·
  <a href="#how-it-stays-current">How it stays current</a> ·
  <a href="#contributing">Contributing</a>
</p>

---

## Why

Platform rules on AI content sit in scattered help pages and change without much notice. YouTube's monetization
page now has sections on AI personas and on shocking AI clips; X replaced its creator payout programme in
September 2026. Models trained months ago may not know the current wording.

This pack gives your agent the current text, so it can check a plan **before** you spend a render on it:

- **Quoted, not summarised.** Rules are short quotes from the platform's own pages, every one checked against the
  live page.
- **Sourced and dated.** Every section links its source and says when it was last checked.
- **Checked in CI.** The build fails when a section loses its source or date, goes stale, or quotes too much.
- **Works with any agent.** A Claude Code plugin, or plain Markdown for Cursor, Codex, Gemini CLI and others.

## Quick start

**Claude Code (plugin):**

```text
/plugin marketplace add m1erla/ai-content-policy-pack
/plugin install ai-content-policy@ai-content-policy-pack
```

Claude picks the skill up on its own when you plan or publish AI content; to call it directly, type
`/ai-content-policy:ai-content-policy`.

Auto-update is off by default for third-party marketplaces, and the rules change: update with
`claude plugin update ai-content-policy@ai-content-policy-pack`, or turn on auto-update for this marketplace in
the Marketplaces tab of `/plugin`.

<details>
<summary><b>Claude Code without the plugin system</b></summary>

```sh
git clone https://github.com/m1erla/ai-content-policy-pack
cp -r ai-content-policy-pack/skills/ai-content-policy ~/.claude/skills/        # all projects
# or: cp -r ... your-project/.claude/skills/                                  # one project
```

Windows PowerShell:

```powershell
Copy-Item -Recurse ai-content-policy-pack\skills\ai-content-policy $HOME\.claude\skills\
```

</details>

<details>
<summary><b>Cursor, Codex, Gemini CLI and other agents</b></summary>

Copy `skills/ai-content-policy/` into your project and add one line to your rules file or `AGENTS.md`:

```md
Before planning or publishing AI-generated content, read skills/ai-content-policy/SKILL.md.
```

</details>

## Example

*Illustrative exchange:*

> **You:** I'm making an AI-narrated finance explainer with a realistic AI host. Can it be monetized on YouTube,
> and does it need a label?
>
> **Agent:** YouTube does not monetize "AI-generated personas to deliver information on sensitive topics", and
> finances is one of the named topics (youtube.md section 4, source support.google.com/youtube/answer/1311392,
> checked 2026-12-03). A realistic AI host likely needs the disclosure for content "that seems realistic"
> (section 5). My reading: drop the persona or change the subject before you produce it.

The skill also carries a four-question publish checklist (labels, repetition, AI personas, banned uses) that the
agent runs per target platform.

## Coverage

| Platform | Labels and disclosure | Monetization and reach | Not allowed at all | Last checked |
|---|---|---|---|---|
| [YouTube](skills/ai-content-policy/platforms/youtube.md) | ✅ Yes, incl. auto labels (§5); made for kids setting (§7); likeness detection (§11) | 🟡 Partial: monetization (repetitive, reused, shocking, AI personas, §1 to 4; appeals, §8; YPP thresholds and 2027 changes, §10); reach not covered | ✅ Yes: spam, mass-production (§6); circumventing a suspension (§9) | 2026-12-03 |
| [TikTok](skills/ai-content-policy/platforms/tiktok.md) | ✅ Yes, incl. C2PA auto labels (§1, 2); Likeness Detection (§6) | ✅ Yes: For You and Creator Rewards (§4, 5) | ✅ Yes (§3, 4) | 2026-12-03 |
| [Meta](skills/ai-content-policy/platforms/meta.md): Facebook, Instagram, Threads | ✅ Yes, incl. AI-person accounts and ads (§1 to 3, 7) | 🟡 Partial: Facebook and Instagram (§4, 5); not Threads | ✅ Yes: removed or restricted AI content (§6) | 2026-12-03 |
| [X](skills/ai-content-policy/platforms/x.md) | 🟡 Partial: armed-conflict content only (§4, 5) | ✅ Yes: Original Content Rewards (§3) | ✅ Yes: misleading media, automation (§1, 6) | 2026-12-03 |

### Do I need an AI label?

The short answer per platform, with the section to read. The files hold the exact wording.

| Your content | YouTube | TikTok | Meta | X |
|---|---|---|---|---|
| Realistic AI person, voice, place or event | Yes; not for cloning your own voice for voice-overs (§5) | Yes (§1) | Yes (§1) | No general label tool; armed-conflict content must be disclosed (§4, 5) |
| Cartoon, animation or clearly unreal art | No, unless AI music is the main focus (§5) | Encouraged (§1) | No (§1) | No rule found |
| Minor AI edits or production help (script, captions, ideas) | No (§5) | No (§1) | No (§1) | No rule found |
| An account built around one AI person | Disclose realistic videos (§5) | Label realistic videos (§1) | Account label required (§2) | Not stated |
| AI music as the main focus of a video | Yes (§5) | Not covered | Not covered | Not covered |
| Platform labels it for you | Possible, sometimes locked (§5) | Possible, locked (§2) | Possible (§3) | Not stated |

Each platform file ends with a list of what it does not cover yet. Platforms not covered: Pinterest, LinkedIn,
Spotify, Twitch.
[Help add them.](https://github.com/m1erla/ai-content-policy-pack/issues/new?template=new-platform.yml)

## How it stays current

```mermaid
%%{init: {'theme': 'base', 'themeVariables': {'primaryColor': '#111816', 'primaryTextColor': '#f2f7f4', 'primaryBorderColor': '#34d399', 'lineColor': '#34d399', 'textColor': '#f2f7f4', 'edgeLabelBackground': '#0b0f0e', 'fontFamily': 'JetBrains Mono, monospace'}}}%%
flowchart LR
  A[Platform page] -->|weekly refresh, real browser| B[Short quote + Source + Checked date]
  B --> C[check_freshness.py in CI]
  C -->|older than 30 days| D[Build goes red]
  C -->|all fresh| E[Agents read current rules]
```

- Each section carries `Source:` and `Checked: YYYY-MM-DD`. Every push and pull request checks the structure; a
  Monday job fails when any section is older than 30 days, which is the signal to refresh.
- [REFRESH.md](skills/ai-content-policy/REFRESH.md) is the refresh procedure. Several platform pages render with
  JavaScript or block plain fetchers, so it uses a real browser.
- The checker does **not** compare quotes with the live pages: that is the refresh. If a quote no longer matches,
  [report it](https://github.com/m1erla/ai-content-policy-pack/issues/new?template=rule-changed.yml).

```sh
python tools/check_freshness.py            # check the pack
python -m unittest discover -s tests       # run the tests
```

<details>
<summary><b>Repository layout</b></summary>

```
.claude-plugin/            plugin and marketplace manifests
skills/ai-content-policy/
  SKILL.md                 when to use the pack, publish checklist, rules for answering
  REFRESH.md               how to re-check every source
  platforms/               youtube.md, tiktok.md, meta.md, x.md
tools/
  check_freshness.py       source, date and quote-length checker (no dependencies)
  check_pr.py              pull request check: changed sections re-checked and logged
  render_assets.py         renders the dark and light banners and the social preview
tests/                     unittest suite for the checker
```

</details>

## Contributing

New platforms and corrections are welcome. Every addition needs a link to the platform's own page, a checked
date, and quotes of about 25 words or fewer (the checker's hard limit is 30). See
[CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md).

If the pack saves you time, a ⭐ helps other creators find it, and [sponsoring](https://github.com/sponsors/m1erla)
keeps the weekly refresh going.

## Not legal advice

This pack quotes public platform pages for convenience. It is not legal advice and is not affiliated with or
endorsed by Google, YouTube, TikTok, Meta or X. The platforms' live pages are the authority; check them before
you rely on a rule. Quoted text belongs to its publishers and is quoted briefly for reference, with links.

## License

[MIT](LICENSE) for the code and our own text. Quoted platform text is not covered by the license.
