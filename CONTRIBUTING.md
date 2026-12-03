# Contributing

1. One section per rule topic, under a `## ` heading, with these two lines:

   ```
   Source: https://<the platform's own page>
   Checked: YYYY-MM-DD
   ```

2. Quote the platform's words in double quotes, about 25 words or fewer each (the checker's hard limit is 30). Your own
   wording goes outside the quotes and must not change the meaning.
3. Only the platform's own pages count as sources. News articles may point you to a change, but the quote and link
   must come from the platform.
4. Add a dated line to the file's change log and to `CHANGELOG.md`.
5. Run `python tools/check_freshness.py` and `python -m unittest discover -s tests` before opening a pull request.

A new platform gets its own file in `skills/ai-content-policy/platforms/` and a row in `SKILL.md`'s file table.
