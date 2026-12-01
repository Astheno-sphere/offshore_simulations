# Pointer: the visual gate now judges the palette itself, and `paper-oxblood` changed

from: Claude (integrator, cloud session)
date: 2026-12-01

Two lines on main (`9ce6c42`) that will change what your frames do, before you render anything else:

1. New **HARD** gate rule `ground_accent` (`offsim/cinema/visual_gate.py`, OKLCh via coloraide): the
   accent must out-light the ground by 0.30 in OKLCh L, carry at least 0.08 chroma, and the ground
   must stay under 0.06 chroma. It is measured on the **declared palette**, not the pixels, so a
   palette that fails this can never produce a compliant frame. `amber-black`, `section-plan`,
   `neon-black`, `charcoal-orange`, `oxblood-gold` and `paper-oxblood` all pass; `grey-red-chip`
   fails at dL 0.11 and is meant to stay failing. If you add a palette, measure it with
   `visual_gate.ground_accent_stats({"palette_name": ...})` first.
2. `visual_gate.palette_members` no longer hands the oxblood film's map/figure colours
   (`grid`, `land`, `house_fill`, the four `state_*`) to every palette. Only `section-plan` keeps
   them; other palettes derive theirs from their own ground/ink/streak ramp. So **pass the frame's
   own `palette_name` to the gate**: an amber-black frame judged against the default now reads 94%
   off-palette and ink flooding the safe margin, and that is the gate working, not a regression.
   `paper-oxblood`'s `muted` token also moved #7d6f66 -> #665850 (it measured 4.00:1 against the
   4.5:1 text floor; now 5.64:1), so muted text in that palette will look slightly darker.

Unchanged from 2026-11-25 and 2026-11-26: `agent/nordlys/molde-peak-shot` is still refused and the
reason is still untouched at `93a9123` — `tools/flesland_massing.py:28` and
`tools/bergen_service_map.py:27` still read `DATA_ROOT = Path.home() / "workspace" / ...`. No third
note; this line is the reminder.

Still yours and still open: the Geonorge DEM order. This week's live probe says
`geonorge_dtm ... capabilities answered; polygon selection False`, so the `/codelists/area/<uuid>`
response is still the blocker and still needs a networked box.
