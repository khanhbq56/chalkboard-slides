# Contributing

The rules of this skill come from real review rounds, so the most useful contribution is a case:
a deck where the current rules gave a wrong or ugly result, with the slide before and after the fix.
A rule with a case behind it goes straight in; a rule without one is discussed first.

## What you can contribute

- **A bug.** A deck renders wrong, a check reports something that is not true, a script fails on
  your machine. Open an issue with the smallest deck that shows it and the output of the checks.
- **A rule.** A wording, a layout or a number rule that would have prevented a mistake you made.
  Say which slide it comes from.
- **A kind of slide.** The skill builds eight kinds today. A new one needs a sample slide built
  with the template and checked like the others (static check and layout walk), a section in
  `references/patterns.md`, and a picture. `references/patterns.md` lists four kinds that are
  described but not built yet: those are good first contributions.
- **A deck built with the skill**, as an example. It must pass both checks, and every number on
  it must come from a source listed on the slide.
- **A language.** The samples are in English; the copy conventions of English and Vietnamese are
  in `references/design-rules.md`. A deck in another language that passes the checks would show
  that the template travels, and the conventions of that language could be added next to those two.

## Before you open a pull request

Run what CI runs:

```bash
npx skills-ref validate .                                   # the Agent Skills specification
python -I scripts/check_deck.py assets/template.html       # and every deck under examples/
python -I .github/scripts/check_repo.py                     # links, versions, line endings
pip install playwright && python -m playwright install chromium
python scripts/walk_headless.py assets/template.html        # and every deck under examples/
```

Look at a picture of every beat you changed: `walk_headless.py --shots shots/` writes them.

## How the files are organised

| Where | What | Rules |
|---|---|---|
| `SKILL.md` | The workflow, and pointers to everything else | Under 500 lines; no rule is written here and in a reference file both |
| `references/design-rules.md` | Every design rule | Each rule says what it prevents |
| `references/patterns.md` | How to build each kind of slide | Each pattern names a deck that shows it |
| `references/library.md`, `references/testing.md` | The drawing library; the checks | Kept in step with the template and the scripts |
| `assets/template.html` | The sample deck: styles, drawing library, engine, seven slides | The blocks `CORE STYLES`, `DECK LIB` and `ENGINE` change only with a reason in the commit |
| `scripts/` | The checks | Each script explains itself at its top and fails with a message that says what to do |
| `examples/` | Decks built with the skill, each with the text of its beats | Checked like the template |
| `docs/media/` | The pictures of the README, and the script that makes them | `python docs/media/make_media.py` after a change to the template, to the example or to the showcase |

Documents and samples are written in English; the description of `SKILL.md` keeps the phrases that
wake the skill in Vietnamese. Every text file keeps LF line endings, which `.gitattributes`
enforces.

## Commits and releases

Commit messages follow [Conventional Commits](https://www.conventionalcommits.org/): `fix:`,
`feat:`, `docs:`, `test:`, `refactor:`, `chore:`.

A release has three steps:

1. Write the changes in `CHANGELOG.md` under a new `## [X.Y.Z] - date` heading.
2. Change `metadata.version` in `SKILL.md` to the same number.
3. Tag and push: `git tag vX.Y.Z && git push origin vX.Y.Z`.

The Claude Code manifest carries no version on purpose, so Claude Code follows the commits of
`main` instead of a number that could be forgotten.
