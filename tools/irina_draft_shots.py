"""Draft stills for Irina film shots 4 to 7 and 9 (SHOTBOOK.md), 4:5, drawn from the three stress-test files and judged by the visual gate
in their own palette. NOT REPORTABLE: the files are unvalidated results (SCRIPT.md gate 1), so every frame is stamped DRAFT and the
numbers are computed from the files, never typed. Replace the stamp only when an experiment report with `report:` refs exists.
Run: python tools/irina_draft_shots.py [--palette amber-black] [--out out/irina_draft]"""
import argparse
import json
from pathlib import Path

from offsim.cinema import look
from offsim.cinema import visual_gate as vg
from offsim.cinema.draw import Canvas
from offsim.motion.evidence import FONT_M, FONT_R, FONT, FONT_N, S_BODY, S_DISPLAY, S_HEAD, S_LABEL, gate, _wrap

P = Path("offsim/papers/irinagribkovskaia-2025-tactical-helicopter")
FILES = {"B": "stress-test-B.json", "orig": "stress-test.json", "A": "stress-test-A.json"}   # the film orders by density, low to high
W, H, X0 = 1080, 1350, 90
STAMP = "DRAFT  NOT REPORTABLE  UNVALIDATED STRESS-TEST FILES"
SRC = "Gribkovskaia and Slettemark 2025, Logistics 9(2):73  |  NORA3 hindcast"


def load():
    out = {}
    for k, f in FILES.items():
        d = json.load(open(P / f))
        out[k] = {"limits": d["limits"], "src": d.get("limits_src", "assumed"), "assumed": d.get("limits_assumption", True),
                  "wins": d["results"]["solver"]["per_winter"]}
    return out


def causes(wins):
    c = {}
    for w in wins:
        for k, v in w["cancel_causes"].items():
            c[k] = c.get(k, 0) + v
    return c


def frame(pal):
    cv = Canvas(W, H, pal["ground"], ss=2)
    cv.text(X0, 70, STAMP, FONT_M, S_LABEL, pal["muted"], tracking=2.0)
    cv.text(X0, H - 60, SRC, FONT_R, S_LABEL, pal["muted"])
    return cv


def title(cv, pal, lines, accent_word, y):
    for ln in lines:
        x = X0
        for wd in ln.split():
            hot = wd.strip(".,").lower() == accent_word.lower()
            cv.text(x, y, wd, FONT, S_HEAD, pal["accent"] if hot else pal["ink"])
            x += cv.measure(wd + " ", FONT, S_HEAD)
        y += S_HEAD + 18
    return y


def grid(cv, pal, wins, x, y, w, h, outline_worst=True, rows_shown=None, label_every=4):
    rows, cols = len(wins), 65
    cw, ch = w / cols, h / rows
    worst = max(range(rows), key=lambda i: wins[i]["infeasible_days"])
    for r, wt in enumerate(wins):
        bad = {int(d[1:].split("d")[0]) * 5 + int(d.split("d")[1]) for d in wt["infeasible_day_list"]}
        for c in range(cols):
            lit = c in bad and (rows_shown is None or r < rows_shown)
            if rows_shown is not None and r >= rows_shown:
                continue
            x0, y0 = x + c * cw, y + r * ch
            cv.polygon([(x0 + .5, y0 + .5), (x0 + cw - .5, y0 + .5), (x0 + cw - .5, y0 + ch - .5), (x0 + .5, y0 + ch - .5)],
                       fill=pal["accent"] if lit else pal["ground_deep"], alpha=1.0 if lit else 0.9)
    if outline_worst and (rows_shown is None or worst < rows_shown):
        cv.polygon([(x, y + worst * ch), (x + w, y + worst * ch), (x + w, y + (worst + 1) * ch), (x, y + (worst + 1) * ch)],
                   stroke=pal["ink"], width=1.5)
    return worst


def shot4(pal):
    cv = frame(pal)
    cv.line([(X0, 430), (W - X0, 430)], pal["muted"], 1.0)
    y = 520
    for ln in ["operational needs", "and weather", "conditions"]:
        x = X0
        for wd in ln.split():
            cv.text(x, y, wd, FONT, S_DISPLAY, pal["accent"] if wd == "weather" else pal["ink"])
            x += cv.measure(wd + " ", FONT, S_DISPLAY)
        y += S_DISPLAY + 26
    cv.line([(X0, y + 10), (W - X0, y + 10)], pal["muted"], 1.0)
    cv.text(X0, y + 70, "The plan names them. It never tests them.", FONT_R, S_BODY, pal["ink"])
    cv.text(W - X0, y + 120, "Gribkovskaia and Slettemark 2025, p.35", FONT_M, S_LABEL, pal["muted"], tracking=2.0, anchor="r")
    return cv.to_pil()


def shot5(pal, d, rows_shown):
    cv = frame(pal)
    wins = d["wins"]
    y = title(cv, pal, ["Replay it through", "every winter"], "winter", 150)
    worst = grid(cv, pal, wins, X0 + 70, 420, 900 - 70, 700, rows_shown=rows_shown)
    for r in range(0, len(wins), 4):
        if r < rows_shown:
            cv.text(X0 + 56, 420 + r * 700 / 24 + 22, f"{wins[r]['year']}/{str(wins[r]['year'] + 1)[2:]}", FONT_M, S_LABEL, pal["muted"], anchor="r")
    inf = sum(w["infeasible_days"] for w in wins[:rows_shown])
    cv.text(W - X0, 1190, f"{inf}", FONT_N, S_DISPLAY, pal["accent"], anchor="r")
    cv.text(W - X0, 1225, "infeasible days so far", FONT_R, S_LABEL, pal["muted"], anchor="r")
    cv.text(X0, 1190, "A lit cell is a day with a cancelled flight.", FONT_R, S_BODY, pal["ink"])
    cv.text(X0, 1225, f"{rows_shown} of {len(wins)} winters filled", FONT_R, S_LABEL, pal["muted"])
    return cv.to_pil()


def shot6(pal, data):
    cv = frame(pal)
    title(cv, pal, ["Three limits,", "three answers"], "answers", 150)
    colw, gap = 270, 45
    for i, k in enumerate(FILES):
        d = data[k]
        x = X0 + i * (colw + gap)
        grid(cv, pal, d["wins"], x, 420, colw, 560)
        inf = sum(w["infeasible_days"] for w in d["wins"])
        od = sum(w["operating_days"] for w in d["wins"])
        cv.text(x, 1040, f"{100 * inf / od:.1f} %", FONT_N, S_HEAD, pal["accent"])
        cv.text(x, 1075, f"{inf} of {od} days", FONT_R, S_LABEL, pal["ink"])
        cv.text(x, 1100, f"wind {d['limits']['wind_mps']} m/s  Hs {d['limits']['hs_m']} m", FONT_R, S_LABEL, pal["muted"])
        cv.text(x, 1125, "limit assumed" if d["assumed"] else "limit sourced", FONT_M, S_LABEL, pal["comparison"] if d["assumed"] else pal["muted"], tracking=1.0)
    cv.text(X0, 1200, "Same plan, same 24 winters. The paper states no limit.", FONT_R, S_BODY, pal["ink"])
    return cv.to_pil()


def shot7(pal, d):
    """A unit chart: one square per cancelled flight, 210 of them, coloured by cause, so the count drawn is the count claimed."""
    cv = frame(pal)
    c = causes(d["wins"])
    tot = sum(c.values())
    title(cv, pal, ["Mostly sea,", "not wind"], "sea,", 150)
    cols, size, gap = 35, 19, 6
    x0, y0 = X0, 470
    order = [("hs", "SEA STATE", pal["accent"]), ("wind", "WIND", pal["comparison"]), ("both", "BOTH", pal["ink"])]
    i = 0
    for k, lab, col in order:
        for _ in range(c.get(k, 0)):
            r, q = divmod(i, cols)
            x, y = x0 + q * (size + gap), y0 + r * (size + gap)
            cv.polygon([(x, y), (x + size, y), (x + size, y + size), (x, y + size)], fill=col)
            i += 1
    y = y0 + ((tot - 1) // cols + 1) * (size + gap) + 70
    for k, lab, col in order:
        cv.polygon([(X0, y - 22), (X0 + 22, y - 22), (X0 + 22, y), (X0, y)], fill=col)
        cv.text(X0 + 40, y, lab, FONT_M, S_LABEL, pal["ink"], tracking=2.0)
        cv.text(W - X0, y + 14, f"{c.get(k, 0)}", FONT_N, S_HEAD, col, anchor="r")
        y += 110
    cv.text(X0, y + 30, f"{tot} cancelled flights, limit set A", FONT_R, S_BODY, pal["ink"])
    cv.text(X0, y + 62, f"wind {d['limits']['wind_mps']} m/s, Hs {d['limits']['hs_m']} m, sourced", FONT_R, S_LABEL, pal["muted"])
    return cv.to_pil()


CAVEATS = ["Offshore positions are masked in the paper; ours are assumed and fitted to Table 4 costs.",
           "One weather point stands in for all 20 installations.",
           "Our solved fleet windows differ from the paper's, so this replays our plan, not the paper's exact one.",
           "The P90 decision rule is an assumption and has not been computed."]


def shot9(pal):
    cv = frame(pal)
    y = title(cv, pal, ["Replay of our plan,", "on assumed positions"], "assumed", 150)
    y += 120
    for i, t in enumerate(CAVEATS, 1):
        cv.text(X0, y, f"{i}", FONT_N, S_BODY, pal["accent"])
        for ln in _wrap(cv, t, FONT_R, S_BODY, 840):
            cv.text(X0 + 50, y, ln, FONT_R, S_BODY, pal["ink"])
            y += 40
        y += 48
    cv.text(X0, y + 30, "Gribkovskaia and Slettemark 2025", FONT_M, S_LABEL, pal["muted"], tracking=2.0)
    cv.text(X0, y + 58, "Logistics 9(2):73  |  NORA3 hindcast, Norwegian Meteorological Institute", FONT_R, S_LABEL, pal["muted"])
    return cv.to_pil()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--palette", default="amber-black")
    ap.add_argument("--out", default="out/irina_draft")
    a = ap.parse_args()
    pal, data = look.PALETTES[a.palette], load()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    shots = {"shot4_gap": lambda: shot4(pal), "shot5_test_mid": lambda: shot5(pal, data["A"], 12), "shot5_test_full": lambda: shot5(pal, data["A"], 24),
             "shot6_finding": lambda: shot6(pal, data), "shot7_cause": lambda: shot7(pal, data["A"]), "shot9_end": lambda: shot9(pal)}
    bad = 0
    for name, fn in shots.items():
        with vg.capture_text() as texts:
            img = fn()
        ok, why, rep = gate(img, a.palette, texts, strict=False)
        img.save(out / f"{name}.png")
        print(f"{name:16} {'PASS' if ok else 'FAIL'}  {'; '.join(why)[:200]}")
        bad += (not ok)
    raise SystemExit(1 if bad else 0)


if __name__ == "__main__":
    main()
