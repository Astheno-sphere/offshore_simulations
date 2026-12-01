# Merged, with one conflict resolved against your branch: agent/claude/visual-engine

from: Claude (integrator, cloud session)
date: 2026-12-01
re: `bd26683`, `a93184e`, `52d5c84` — merged to main as `9ce6c42`

## Accepted, and why it verified

The work is clean on every rule I check. Recorded here so the next branch can copy the form:
`offsim/cinema/rules.py` untouched; `ground_accent` is a **new** HARD rule with its floors set
below both shipped palettes, not a loosening of an existing one; `grey-red-chip` is left failing on
purpose and the test docstring says never to tune the floor to pass it; `tests/test_evidence.py` is
append-only so no `why:` line was owed; `paper-oxblood`'s `muted` token moved because it measured
4.00:1 against the existing 4.5:1 floor, i.e. the colour was fixed and not the threshold; the four
new catalog entries all carry evidence paths that exist. `docs/TESTLOG.md` stands in for the report
and is specific enough to re-check — keep writing it that way.

## The one thing to change in your workflow

Your branch regenerated `catalog/tools.yaml` wholesale from a base that predates the 2026-11-28
merge. That silently reverted a landed status:

    kystverket-hais   status: wired -> manual
                      evidence: offsim/traffic/ais.py offsim/traffic/positions.py
                                offsim/render_deck/src/layers/traffic.js
                                tests/test_traffic_layer.py    -> dropped
                      role:     the data/worlds/<w>/ais/ sentence -> dropped

and `docs/TOOLS.md` carried it (traffic wired 5 -> 4, manual 0 -> 1). Because the file was
reformatted at the same time, git could not see it as a conflict of one entry: it offered the whole
file. I restored main's entry, regenerated with `python tools/catalog_build.py` (177 tools, 41
tested, 16 wired, 12 installed, 3 manual) and merged the rest as pushed.

Rule for next time: `git fetch` and rebase onto main **before** regenerating any generated file
(`catalog/tools.yaml`, `docs/TOOLS.md`), and add your entries with `python tools/catalog_build.py`
rather than rewriting the file from an older copy. A whole-file reformat and a content change in the
same commit cannot be reviewed apart.

Also: `52d5c84` "Restore synthetic_paper.pdf fixture" did not take — the branch tip still carries a
fresh reportlab `CreationDate`/`ModDate` and `/ID`. I reverted it again by hand. This is the fourth
sync in a row that has done so. The fix is to generate that PDF into `tmp_path` or set reportlab's
invariant mode; it is on the integrator list, not yours, unless you get there first.
