# Changelog

All notable changes are listed here. Rule refreshes are listed by date under the release they ship in.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Changed

- Terminal-style README banner with dark and light variants, and a matching social preview.
- CI on actions/checkout v7 and actions/setup-python v7; tests run on Python 3.11 and 3.15 (3.11 is now the minimum).
- Code of Conduct points to Contributor Covenant 3.0.
- Marketplace entry has a category and tags for catalog search.

### Added

- YouTube section 10: YPP entry thresholds rise to 8,000 qualified watch hours (or 20M Shorts views) for new
  creators from 1 February 2027; updated terms due by 31 January 2027; new activity rule. Checked on the live page
  2026-12-03.
- Full live audit of all four platforms on 2026-12-03. TikTok: new URLs (old ones redirect), Creator Rewards
  originality rules, Likeness Detection. Meta: the Transparency Center rules of 2 December 2026 (undisclosed AI
  loses recommendations; accounts featuring an AI-generated person need a label), Facebook original content
  guidelines, Instagram photos and carousels (30 April 2026). X: Original Content Rewards eligibility and the
  armed-conflict rule, Creator Monetization Standards, AI reply bots need approval. YouTube: automatic AI labels,
  Shorts Creator Pool threshold, likeness detection.
- Meta sections 6 (removed or restricted AI content) and 7 (AI info label on ads). Skill: the reading guide and
  publish checklist cover the new sections (account labels, ads, earning money, automation). README: a "Do I
  need an AI label?" table per platform.
- Review fixes after a Gemini 4 Neon review of every file: quotes against summaries made explicit in every file,
  section cross-references in the skill completed, YouTube reused content, disclosure and 2027 details, TikTok's
  required versus encouraged labels, and a "Not covered yet" list in every platform file.
- `check_pr.py`: the maintainer's own pull request may re-check a section twice on one day. CI passes the numeric
  account IDs of the author, the account that triggered the run and the owner; all three must match. Today is
  fixed to UTC.
- `tools/check_pr.py` and a CI job: a pull request that changes a rule must re-date the section and log the change.
- Every pull request, Dependabot's included, needs the maintainer's approval and passing checks to merge.
- Security checks: links only to each platform's own sites; no HTML, comments or invisible characters in
  anything agents read; `platforms/` holds plain `name.md` files only; the plugin may ship Markdown only (no hooks,
  MCP servers, commands, agents or symbolic links). CI actions pinned to commit SHAs.

## [0.1.0] - 2026-12-03

### Added

- YouTube, TikTok, Meta and X, every section checked against the live pages on 2026-12-03.
- X: Creator Revenue Sharing ended on 7 September 2026; the pack covers Original Content Rewards.
- `tools/check_freshness.py` with tests, weekly CI, Claude Code plugin manifests, issue forms.
