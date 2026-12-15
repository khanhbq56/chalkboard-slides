# Security

## What this skill does on your machine

The skill is a set of documents, one HTML template and a few scripts. It has no hooks, no MCP
server and no background process.

- The documents and the template are read by your agent like any file.
- `scripts/check_deck.py` and `scripts/check_script.py` read the deck or the script you name and
  print a report. The first also runs `node --check` on the JavaScript of the deck.
- `scripts/walk_headless.py` opens the deck you name in a headless Chromium through Playwright.
  A deck loads its fonts from `fonts.googleapis.com`; nothing else leaves the machine.
- `docs/media/make_media.py` does the same to make the pictures of the README.

Like any skill, it runs with the permissions of your agent: read the files before you install
them, as you would with any other.

## Reporting a vulnerability

Please do not open a public issue for one. Use GitHub's private report: the **Report a
vulnerability** button of this repository, under **Security**.
