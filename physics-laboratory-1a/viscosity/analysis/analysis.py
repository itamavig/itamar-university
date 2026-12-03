"""Viscosity analysis. Done so far: part a (group means, volumes, density fit). Part b: todo.

Fit code (odr_fit, calc_stats, linear) and the course rounding come from ../../labtools/.

Outputs (paths relative to this file):
  ../report/numbers.tex  -- one \\newcommand per reported value, already rounded
  results.json           -- unrounded values (read by verify_colab.py, once there is one)
"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import fitz  # pymupdf: renders the briefing's appendix graph to read eta_theo
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # lab root, for labtools
from labtools.fit import calc_stats, linear, odr_fit
from labtools.rounding import round_2sf, tex_number, tex_pm, tex_rel, write_numbers  # noqa: F401

HERE = Path(__file__).resolve().parent
HYDROMETER_RES = 0.002  # g/cm^3 (user, 2026-11-22; the sheet says 0.001)
ROOT = HERE.parent
XLSX = ROOT / "viscosity measurements.xlsx"  # raw data as exported in the lab (DATA in ../Makefile)
REPORT = ROOT / "report"
FIGURES = REPORT / "figures"
N_TRACKS = 6  # sheets "ball 1" .. "ball 6"


def part_a():
    """Sheet 'part a measurements': glycerin density, then blocks 'category N' of 3 balls each.

    Returns {"rho": {"value", "res"}, "categories": {N: [{"no", "mass", "mass_res", "d", "d_res"}]}},
    units as in the sheet's headers (g/cm^3, g, mm).
    """
    raw = pd.read_excel(XLSX, sheet_name="part a measurements", header=None)
    cells = raw.to_numpy()
    rho_row = next(i for i, r in enumerate(cells) if r[0] == "glycerin density") + 2
    assert list(cells[rho_row - 1][:3]) == ["no.", "rho (g/cm^3)", "resolution (g/cm^3)"]
    # Hydrometer resolution: the sheet says 0.001 g/cm^3, the instrument's is 0.002 (user, 2026-11-22).
    # The raw file is left as exported; the correction is made here.
    assert float(cells[rho_row][2]) == 0.001, "hydrometer resolution in the sheet changed: re-check the override"
    out = {"rho": {"value": float(cells[rho_row][1]), "res": HYDROMETER_RES}, "categories": {}}
    header = ["no.", "mass (g)", "mass res (g)", "diameter (mm)", "res diameter (mm)"]
    for i, r in enumerate(cells):
        if isinstance(r[1], str) and r[1].startswith("category "):
            assert list(cells[i + 1][1:6]) == header, f"row {i + 2}: unexpected header"
            balls, j = [], i + 2
            while j < len(cells) and not pd.isna(cells[j][1]):
                no, m, dm, d, dd = cells[j][1:6]
                balls.append({"no": int(no), "mass": float(m), "mass_res": float(dm),
                              "d": float(d), "d_res": float(dd)})
                j += 1
            out["categories"][int(r[1].split()[1])] = balls
    return out


def _num(v):
    """A cell as a float. Some cells are text with U+200E (left-to-right mark) around the
    sign and exponent, e.g. '‎-1.034445E0'; that character is the only non-numeric one."""
    if isinstance(v, str):
        v = v.replace("‎", "")
    return float(v)


def ball_track(n):
    """Sheet 'ball n': columns t, x, y (row 1 names the tracked point, row 2 the columns).
    Units are not stated in the sheet."""
    raw = pd.read_excel(XLSX, sheet_name=f"ball {n}", header=None)
    assert list(raw.iloc[1]) == ["t", "x", "y"], f"ball {n}: unexpected header {list(raw.iloc[1])}"
    data = raw.iloc[2:]
    return {"point": raw.iloc[0, 1], **{c: [_num(v) for v in data[k]] for k, c in enumerate("txy")}}


SQRT12 = np.sqrt(12)
G, DG = 981.0, 10.0          # cm/s^2, instructor (Ran, 2026-11-23)
RULER_RES = 0.1              # cm, ruler resolution (user, 2026-11-22); dy = RULER_RES/sqrt(12) (Ran, 2026-11-22)
FRAME_DT = 1 / 30            # s, frame interval; dt = FRAME_DT/sqrt(12) (user, 2026-11-23)
SCALE = {1: 1.0, 2: 1.0, 3: 21.0, 4: 21.0, 5: 21.0, 6: 21.0}   # balls 3-6: y x 21 (Ran, 2026-11-21)
# Fit region per ball, first and last frame index (inclusive).
# VISUAL_REGIONS: first read by eye from the v(t) graph (analysis/review/region-check.png);
# Claude's readings, adopted by the user 2026-11-23.
# REGIONS: final (user, 2026-11-29, "apply"): the end stays at the visual end (Ran, 2026-11-24: the
# speed is constant from some point until the end); the start moves later until the residual graph of
# the fit from that start to the end shows random scatter with no trend (staff guide p. 6), judged by
# eye from the residuals over the whole track; jumps in the residuals (tracking errors) stay in; at
# least MIN_POINTS points. Starts read by Claude, 2026-11-29: 1: 2.9 s, 2: 4.2 s, 4: 6.5 s, 5: 8.0 s,
# 6: 10.3 s (after the +0.04 cm plateau); 3: frame 106, moved later (user, 2026-11-29, "only ball 3"):
# its first 6 residuals from the 100 start averaged +0.004 cm against a 0.003 cm scatter, the tail of
# the slowing (frames 85-99 fall from +0.06 cm); 106 is where the zero rule (start at the first residual
# <= 0, refit, repeat) lands. The zero rule was tested on all balls and not adopted for the others
# (a single noisy point stops it early, a jump pulls it late: ball 2 would keep 52 points). Replaces the 2026-11-24 3-sigma rule, which the
# over-estimated errors made blind to the slowing (todo 10b).
VISUAL_REGIONS = {1: (40, 171), 2: (50, 206), 3: (100, 248), 4: (50, 300), 5: (45, 395), 6: (75, 500)}
REGIONS = {1: (88, 171), 2: (127, 206), 3: (106, 248), 4: (196, 300), 5: (241, 395), 6: (310, 500)}
assert all(REGIONS[n][1] == VISUAL_REGIONS[n][1] for n in REGIONS)
MIN_POINTS = 50              # instructor (via the user, 2026-11-22)


def group_mean(values, res):
    """Mean of one group's 3 measurements and its error: statistical, booklet (32)+(34), and
    resolution, booklet (28), combined by booklet (35). Plan, part a."""
    v = np.asarray(values, dtype=float)
    stat = v.std(ddof=1) / np.sqrt(len(v))
    return float(v.mean()), float(np.hypot(stat, res / SQRT12)), float(stat)


def part_a_stats(A):
    """Per group: m, d (mm -> cm), r = d/2 +- dd/2 (7), V +- dV (8). Units: g, cm, cm^3."""
    groups = {}
    for n, balls in sorted(A["categories"].items()):
        m, dm, m_stat = group_mean([b["mass"] for b in balls], balls[0]["mass_res"])
        d, dd, d_stat = group_mean([b["d"] / 10 for b in balls], balls[0]["d_res"] / 10)
        r, dr = d / 2, dd / 2
        V, dV = 4 / 3 * np.pi * r**3, 4 * np.pi * r**2 * dr
        groups[n] = dict(m=m, dm=dm, m_stat=m_stat, d=d, dd=dd, d_stat=d_stat, r=r, dr=dr, V=V, dV=dV)
    return groups


def run_fit(fit_func, guesses, x, dx, y, dy):
    params, errors, _, output = odr_fit(fit_func, guesses, x, dx, y, dy)
    residuals, dof, chi2_red, p_val = calc_stats(fit_func, x, y, params, output)
    return {"params": params.tolist(), "errors": errors.tolist(), "chi2_red": float(chi2_red),
            "p": float(p_val), "dof": int(dof), "residuals": np.asarray(residuals).tolist()}


def density_fit(groups):
    """Fit (10) of m against V over the 6 groups; rho_b = a1 +- da1 (11). The initial slope is
    the data's own m/V ratio, so no outside value enters."""
    x = np.array([g["V"] for g in groups.values()]); dx = np.array([g["dV"] for g in groups.values()])
    y = np.array([g["m"] for g in groups.values()]); dy = np.array([g["dm"] for g in groups.values()])
    res = run_fit(linear, [0.0, float(y.sum() / x.sum())], x, dx, y, dy)
    res.update(x=x.tolist(), dx=dx.tolist(), y=y.tolist(), dy=dy.tolist())
    return res


def part_b_ball(n, track):
    """Times from the first tracked frame; heights in cm; v_i (12), dv_i (13); fit (10) of y
    against t over the region; v_f = -a1 +- da1 (14)."""
    t = np.asarray(track["t"], float); t = t - t[0]
    y = np.asarray(track["y"], float) * SCALE[n]
    dy, dt = RULER_RES / SQRT12, FRAME_DT / SQRT12
    T = t[2:] - t[:-2]
    v = -(y[2:] - y[:-2]) / T
    dv = np.sqrt(2 * dy**2 + v**2 * 2 * dt**2) / T
    i0, i1 = REGIONS[n]
    sel = slice(i0, i1 + 1)
    x, yy = t[sel], y[sel]
    assert len(x) >= MIN_POINTS, (n, len(x))
    slope0 = float((yy[-1] - yy[0]) / (x[-1] - x[0]))
    res = run_fit(linear, [float(yy[0] - slope0 * x[0]), slope0], x, np.full_like(x, dt), yy, np.full_like(yy, dy))
    res.update(x=x.tolist(), dx=[dt] * len(x), y=yy.tolist(), dy=[dy] * len(x))
    vf, dvf = -res["params"][1], res["errors"][1]
    return {"fit": res, "vf": float(vf), "dvf": float(dvf), "region": [i0, i1], "n_points": len(x),
            "t_region": [float(x[0]), float(x[-1])], "n_frames": len(t),
            "v": v.tolist(), "dv": dv.tolist(), "t_v": t[1:-1].tolist()}


def check_regions(balls):
    """No fit starts with a residual beyond 3 sigma (Ran, 2026-11-24); see REGIONS."""
    for n, b in balls.items():
        f = b["fit"]
        sigma = np.hypot(f["dy"][0], f["params"][1] * f["dx"][0])
        assert abs(f["residuals"][0]) <= 3 * sigma, f"ball {n}: first residual beyond 3 sigma, region start stale"


def viscosity_fit(groups, balls, rho_b, drho_b, rho_l, drho_l):
    """Fit (10) of v_f against r^2 (x error (14)); eta from the slope (15), in poise."""
    ns = sorted(balls)
    r = np.array([groups[n]["r"] for n in ns]); dr = np.array([groups[n]["dr"] for n in ns])
    x, dx = r**2, 2 * r * dr
    y = np.array([balls[n]["vf"] for n in ns]); dy = np.array([balls[n]["dvf"] for n in ns])
    res = run_fit(linear, [0.0, float(y.sum() / x.sum())], x, dx, y, dy)
    res.update(x=x.tolist(), dx=dx.tolist(), y=y.tolist(), dy=dy.tolist())
    a1, da1 = res["params"][1], res["errors"][1]
    eta = 2 * G * (rho_b - rho_l) / (9 * a1)
    deta = eta * np.sqrt((da1 / a1) ** 2 + (drho_b**2 + drho_l**2) / (rho_b - rho_l) ** 2 + (DG / G) ** 2)
    res.update(eta=float(eta), deta=float(deta))
    return res


def check_fit(visc):
    """Fit (10) of v_f against r^2 over the four smallest balls only, same errors (user, 2026-12-01:
    test of the hypothesis that the two largest balls spoil the fit; an approved exception to the
    no-refits rule, discussion only, graphs in appendix E)."""
    x = np.asarray(visc["x"])
    small = np.sort(np.argsort(x)[:-2])
    xs, dxs = x[small], np.asarray(visc["dx"])[small]
    ys, dys = np.asarray(visc["y"])[small], np.asarray(visc["dy"])[small]
    res = run_fit(linear, [0.0, float(ys.sum() / xs.sum())], xs, dxs, ys, dys)
    res.update(x=xs.tolist(), dx=dxs.tolist(), y=ys.tolist(), dy=dys.tolist(), small=small.tolist())
    return res


T_GLYCERIN, DT_GLYCERIN = 23.116, 0.031     # deg C, group member's Capstone mean (approved by Ran)
BRIEFING = ROOT / "תדריך עבודה צמיגות תשפז.pdf"
# Reading error of eta_th: a direct estimate, not a resolution. Ran, 2026-11-25: draw straight lines
# and estimate as accurately as possible, there is no set resolution, it is an estimate. +-100 cP
# chosen by the user 2026-11-25; replaces the 500 cP grid / 100 cP eye versions (todo 10a).
READ_ERR_CP = 100.0
AXIS_X = 440                           # px at 300 dpi: the eta axis (left edge of the plot)
GRAPH_CROP = (300, 650, 2150, 2300)    # px at 300 dpi: the plot with its axis labels


def draw_reading(pix, x_T, y_curve, y_zero, path):
    """The briefing graph (p.9) with the reading drawn as straight lines (Ran, 2026-11-25): up from
    T on the temperature axis to the curve, then across to the viscosity axis."""
    from PIL import Image, ImageDraw
    img = Image.frombytes("L", (pix.width, pix.height), pix.samples).convert("RGB")
    d = ImageDraw.Draw(img)
    d.line([(x_T, y_zero), (x_T, y_curve)], fill=(220, 0, 0), width=5)
    d.line([(x_T, y_curve), (AXIS_X, y_curve)], fill=(220, 0, 0), width=5)
    # Title inside the plot and axis titles with units (rules 6.1, 6.3; user, 2026-12-03): the
    # briefing graph has tick numbers but no titles, so they are added around the cropped image.
    from matplotlib.lines import Line2D
    fig, ax = plt.subplots(figsize=(6, 5.6))
    ax.imshow(np.asarray(img.crop(GRAPH_CROP)))
    ax.set_xticks([]); ax.set_yticks([])
    for side in ax.spines.values():
        side.set_visible(False)
    ax.set_title("Glycerin viscosity vs temperature (briefing, appendix A)")
    ax.set_xlabel(r"$T$ [$^\circ$C]"); ax.set_ylabel(r"$\eta$ [cP]")
    ax.legend([Line2D([0], [0], color=(220 / 255, 0, 0), lw=2)], ["reading at the glycerin temperature"], loc="upper right")
    fig.tight_layout(); fig.savefig(path, dpi=200); plt.close(fig)


def theory_eta_cp(T, draw_to=None):
    """Read eta(T) in cP off the briefing's appendix graph (p.9), by pixels instead of by eye:
    render at 300 dpi, locate the solid gridlines (T = 5..30 deg C, eta = 0..6000 cP), map
    pixels to axes linearly, and take the curve's pixel in the column of T. Same reading every
    run. Pixel positions searched near the values found on 2026-11-23."""
    page = fitz.open(BRIEFING)[8]
    pix = page.get_pixmap(dpi=300, colorspace=fitz.csGRAY)
    a = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width).astype(float)

    def centre(c, axis):
        seg = a[700:2180, c - 8:c + 9].mean(0) if axis == "v" else a[c - 8:c + 9, 440:2080].mean(1)
        w = 255 - seg
        return float((w * np.arange(c - 8, c + 9)).sum() / w.sum())

    Ts, xs = zip(*[(T0, centre(c, "v")) for T0, c in [(5, 503), (10, 808), (15, 1110), (20, 1413), (25, 1715), (30, 2018)]])
    Es, ys = zip(*[(E0, centre(c, "h")) for E0, c in [(0, 2122), (2000, 1724), (4000, 1326), (6000, 929)]])
    kx, bx = np.polyfit(Ts, xs, 1)
    ky, by = np.polyfit(Es, ys, 1)
    assert max(abs(np.array(xs) - (kx * np.array(Ts) + bx))) < 2 and max(abs(np.array(ys) - (ky * np.array(Es) + by))) < 2
    c = int(round(kx * T + bx))
    rows = np.arange(int(ky * 2000 + by) + 5, int(by) - 10)
    col = a[rows[0]:rows[-1] + 1, c - 1:c + 2].min(1)
    grid = [ky * e + by for e in range(0, 2001, 500)]
    curve = [r for r, v in zip(rows, col) if v < 120 and min(abs(r - g) for g in grid) > 4]
    assert curve and max(curve) - min(curve) < 8, curve   # one thin curve crossing, not a gridline
    if draw_to:
        draw_reading(pix, c, float(np.mean(curve)), by, draw_to)
    return float((np.mean(curve) - by) / ky)


# ---------- figures (Colab template style; title inside the plot, rules 6.1) ----------

def plot_fit(res, title, xlabel, ylabel, path):
    x, dx, y, dy = (np.asarray(res[k]) for k in ("x", "dx", "y", "dy"))
    fig, ax = plt.subplots(figsize=(5.5, 3.1))
    x_fit = np.linspace(min(x), max(x), 200)
    ax.errorbar(x, y, xerr=dx, yerr=dy, fmt=".b", ecolor="gray", label="data")
    ax.plot(x_fit, linear(res["params"], x_fit), c="r", alpha=0.6, label="linear fit")
    ax.set_title(title); ax.set_xlabel(xlabel); ax.set_ylabel(ylabel)
    ax.grid(True); ax.legend(); fig.tight_layout(); fig.savefig(path); plt.close(fig)


def plot_residuals(res, title, xlabel, ylabel, path):
    x, dx, dy = (np.asarray(res[k]) for k in ("x", "dx", "dy"))
    fig, ax = plt.subplots(figsize=(5.5, 3.1))
    ax.errorbar(x, res["residuals"], xerr=dx, yerr=dy, fmt=".b", ecolor="gray", label="residuals")
    ax.hlines(0, min(x), max(x), colors="r", linestyles="dashed")
    ax.set_title(title); ax.set_xlabel(xlabel); ax.set_ylabel(ylabel)
    ax.grid(True); ax.legend(); fig.tight_layout(); fig.savefig(path); plt.close(fig)


# Appendix C region shading (user, 2026-12-03): first (visual) region orange, final region light green.
FIRST_COLOR, FINAL_COLOR = "darkorange", "limegreen"


def mark_regions(ax, t, n):
    """Both regions on one graph (user, 2026-12-03): the first (visual) region's start as a dashed
    orange line, the final region shaded green. Both end on the same frame (asserted at REGIONS)."""
    ax.axvline(t[VISUAL_REGIONS[n][0]], color=FIRST_COLOR, ls="--", lw=2.5, zorder=4, label="first region start")
    ax.axvspan(t[REGIONS[n][0]], t[REGIONS[n][1]], color=FINAL_COLOR, alpha=0.25, label="final fit region")


def plot_track(n, track, region, path):
    """Whole track of ball n, first frame to last (user, 2026-11-24), with the fit region shaded.
    Same units as the fits: t from the first frame, y in cm (balls 3-6 scaled)."""
    t = np.asarray(track["t"], float); t = t - t[0]
    y = np.asarray(track["y"], float) * SCALE[n]
    i0, i1 = region
    fig, ax = plt.subplots(figsize=(5.5, 3.1))
    mark_regions(ax, t, n)
    ax.plot(t, y, ".b", ms=2, label="all frames")
    ax.set_title(f"Ball {n}: full track"); ax.set_xlabel(r"$t$ [s]"); ax.set_ylabel(r"$y$ [cm]")
    ax.grid(True); ax.legend(); fig.tight_layout(); fig.savefig(path); plt.close(fig)


def region_fit(n, track, region):
    """Fit (10) of y against t over a frame region, with the errors of part_b_ball. Returns params."""
    t = np.asarray(track["t"], float); t = t - t[0]
    y = np.asarray(track["y"], float) * SCALE[n]
    i0, i1 = region
    x, yy = t[i0:i1 + 1], y[i0:i1 + 1]
    slope0 = float((yy[-1] - yy[0]) / (x[-1] - x[0]))
    dy, dt = RULER_RES / SQRT12, FRAME_DT / SQRT12
    return run_fit(linear, [float(yy[0] - slope0 * x[0]), slope0], x, np.full_like(x, dt), yy, np.full_like(yy, dy))["params"]


def plot_track_residuals(n, track, params, region, title, ylim, path):
    """Residuals of the whole track from a fit line, extended over all frames (user, 2026-11-24),
    with the fit region shaded. The region-choice trail (user, 2026-11-29): once from the fit over
    the first, visual region and once from the fit over the final region, on the same y-axis."""
    t = np.asarray(track["t"], float); t = t - t[0]
    y = np.asarray(track["y"], float) * SCALE[n]
    i0, i1 = region
    r = y - linear(params, t)
    fig, ax = plt.subplots(figsize=(5.5, 3.1))
    mark_regions(ax, t, n)
    ax.plot(t, r, ".b", ms=2, label="residuals")
    ax.axhline(0, color="r", ls="dashed")
    ax.set_ylim(*ylim)   # entry frames (residuals up to ~10 cm) run off the top
    ax.set_title(title); ax.set_xlabel(r"$t$ [s]"); ax.set_ylabel(r"$y - f(t)$ [cm]")
    ax.grid(True); ax.legend(); fig.tight_layout(); fig.savefig(path); plt.close(fig)


def macros(results):
    """Every reported value as LaTeX, already rounded: {macro name (letters only): string}."""
    out = {}
    d, v = results["density_fit"], results["viscosity_fit"]
    for tag, res in (("Dens", d), ("Vf", v)):
        for k, word in enumerate(("Zero", "One")):
            out[f"{tag}A{word}"] = tex_pm(res["params"][k], res["errors"][k])
            out[f"{tag}A{word}Rel"] = tex_rel(res["params"][k], res["errors"][k])
        out[f"{tag}Chi"] = tex_number(round_2sf(res["chi2_red"]))
        out[f"{tag}P"] = tex_number(round_2sf(res["p"]))
    out["RhoB"], out["RhoBRel"] = tex_pm(d["params"][1], d["errors"][1]), tex_rel(d["params"][1], d["errors"][1])
    out["RhoL"], out["RhoLRel"] = tex_pm(results["rho_l"], results["drho_l"]), tex_rel(results["rho_l"], results["drho_l"])
    out["Eta"], out["EtaRel"] = tex_pm(v["eta"], v["deta"]), tex_rel(v["eta"], v["deta"])
    out["EtaTh"], out["EtaThRel"] = tex_pm(v["eta_th"], v["deta_th"]), tex_rel(v["eta_th"], v["deta_th"])
    out["NSigma"] = tex_number(round_2sf(v["n_sigma"]))
    out["ReadErrCP"] = f"{READ_ERR_CP:.0f}"
    out["TGly"] = tex_pm(T_GLYCERIN, DT_GLYCERIN)
    out["TGlyRel"] = tex_rel(T_GLYCERIN, DT_GLYCERIN)
    out["GValue"] = tex_pm(G, DG)
    out["GValueRel"] = tex_rel(G, DG)   # every value with an error has its relative error (user, 2026-12-03)
    # Group 1's mass error stands out in the density fit (user, 2026-11-23): report it against the
    # largest of the other groups'. The assert keeps the text true if the data change.
    g = results["groups"]
    others = max(g[n]["dm"] for n in g if n != 1)
    assert g[1]["dm"] > 2 * others, "group 1's mass error no longer stands out: revise the results text"
    out["DmGroupOne"] = tex_number(round_2sf(g[1]["dm"]))
    out["DmOthersMax"] = tex_number(round_2sf(others))
    # The largest ball's r^2 error against the others' (user, 2026-11-30): the guide (G p. 6) asks to
    # note when a point that looks off in y has a large x error; ODR then gives it less weight.
    x, dx = np.asarray(v["x"]), np.asarray(v["dx"])
    big = int(np.argmax(x))
    rest = np.delete(dx, big)
    assert dx[big] > rest.max(), "the largest ball's r^2 error is no longer the largest: revise the results text"
    out["DrSqRatioMin"] = tex_number(round_2sf(dx[big] / rest.max()))
    # Results text (user, 2026-11-30): a1 > 0 as expected, a0 far from zero (0 outside its error),
    # eta's relative error below the booklet's 5% "small" threshold (next to formula (25)).
    assert v["params"][1] > 0, "a1 no longer positive: revise the results text"
    assert abs(v["params"][0]) > 3 * v["errors"][0], "a0 no longer far from zero: revise the results text"
    assert v["deta"] / v["eta"] < 0.05, "eta's relative error no longer below 5%: revise the results text"
    # Discussion (user, 2026-11-30, "draft the skeleton"):
    # - Delta eta_lit against Delta eta: which error sets the N_sigma denominator.
    ratio = v["deta_th"] / v["deta"]
    assert ratio > 2, "eta_lit's error no longer dominates: revise the discussion"
    out["EtaErrRatio"] = tex_number(round_2sf(ratio))
    # - tau of formula (4) with the extracted eta, largest ball, against the frame interval; and the
    #   time the fit regions start at (the slowing lasts seconds).
    tau = max(2 * d["params"][1] * g[n]["r"] ** 2 / (9 * v["eta"]) for n in g)
    assert tau < FRAME_DT, "tau no longer below one frame interval: revise the discussion"
    out["TauMax"] = tex_number(round_2sf(tau))
    # - the two largest balls' distance below the v_f-r^2 line (user, 2026-11-30): grows with size.
    order = np.argsort(x)[::-1]
    r_big, r_second = (np.asarray(v["residuals"])[i] for i in order[:2])
    assert r_big < r_second < 0, "the two largest balls are no longer below the line, farthest first: revise the discussion"
    out["ResBig"], out["ResSecond"] = (tex_number(round_2sf(-r)) for r in (r_big, r_second))
    # - Check fit without the two largest balls (user, 2026-12-01: test the hypothesis that the two
    #   largest balls spoil the fit; an approved exception to the no-refits rule). Same fit (10),
    #   same errors, only the four smallest r^2. Discussion only: the reported fit stays the 6-ball one.
    chk = results["check_fit"]
    small = np.asarray(chk["small"])
    assert chk["p"] < 0.05 and abs(chk["params"][0]) > 3 * chk["errors"][0], \
        "the 4-ball fit is no longer bad: revise the discussion (hypothesis disproof)"
    out["SmallChi"] = tex_number(round_2sf(chk["chi2_red"]))
    out["SmallP"] = tex_number(round_2sf(chk["p"]))
    out["SmallAZero"] = tex_pm(chk["params"][0], chk["errors"][0])
    out["SmallAOne"] = tex_pm(chk["params"][1], chk["errors"][1])   # appendix E table (user, 2026-12-01)
    out["SmallAZeroRel"] = tex_rel(chk["params"][0], chk["errors"][0])
    out["SmallAOneRel"] = tex_rel(chk["params"][1], chk["errors"][1])
    # Goal 1 (user, 2026-12-01): the slope barely depends on the two largest balls.
    assert abs(chk["params"][1] - v["params"][1]) < min(chk["errors"][1], v["errors"][1]), \
        "dropping the two largest balls now shifts the slope by more than its error: revise goal 1"
    # - The small balls' largest distance from the 6-ball line (goal 2: they only look on the line).
    vf = np.asarray(v["y"])
    out["SmallResMax"] = tex_number(round_2sf(np.abs(np.asarray(v["residuals"])[small]).max()))
    # - The dropped balls' radius was never measured (user, 2026-12-01: the category sorting is prone
    #   to human error; replaces the length-scale error source, which the user dropped). The odd ball
    #   in the data: group 1's third, against the mean of the other two, in diameter and in mass; its
    #   effect on r^2, so on v_f by formula (3); against the two largest balls' distance below the line,
    #   relative to their v_f.
    c1 = results["part_a"]["categories"][1]
    d_ok, m_ok = np.mean([b["d"] for b in c1[:2]]), np.mean([b["mass"] for b in c1[:2]])
    d3, m3 = c1[2]["d"], c1[2]["mass"]
    out["OddDiamRel"] = tex_number(round_2sf(100 * (1 - d3 / d_ok))) + r"\%"
    out["OddMassRel"] = tex_number(round_2sf(100 * (1 - m3 / m_ok))) + r"\%"
    out["OddRsqRel"] = tex_number(round_2sf(100 * (1 - (d3 / d_ok) ** 2))) + r"\%"
    rel_big, rel_second = -r_big / vf[order[0]], -r_second / vf[order[1]]
    out["ResBigRel"] = tex_number(round_2sf(100 * rel_big)) + r"\%"
    out["ResSecondRel"] = tex_number(round_2sf(100 * rel_second)) + r"\%"
    assert d3 < d_ok and m3 < m_ok, "group 1's third ball is no longer the smaller one: revise"
    # Discussion (user, 2026-12-01): the 2.2% is below the booklet's 5% but orders above Delta v_f.
    dvf_rel = (np.asarray(v["dy"]) / vf).max()
    assert dvf_rel < (1 - (d3 / d_ok) ** 2) / 10, "Delta v_f no longer orders below the odd ball's effect: revise"
    assert rel_second / 3 < 1 - (d3 / d_ok) ** 2 < 3 * rel_big, \
        "the odd ball's r^2 effect is no longer the same order as the large balls' deviation: revise"
    # - Entry speed and decay (user, 2026-12-01: compare from the first frame, not the fit region).
    #   Entry speed = median v_i (12) of the first 5 velocities (robust to the noisy entry frames of
    #   ball 2); decay = frames until v_i stays below v_f + 10% of the entry excess for 5 frames.
    ratios, decay = [], []
    for b in results["balls"].values():
        vv, vfb = np.asarray(b["v"]), b["vf"]
        entry = np.median(vv[:5])
        thr = vfb + 0.1 * (entry - vfb)
        k = next(k for k in range(len(vv) - 5) if (vv[k:k + 5] < thr).all())
        ratios.append(entry / vfb); decay.append(k + 1)
    assert min(decay) * FRAME_DT > 10 * tau, "the decay is no longer far longer than tau: revise the discussion"
    out["EntryMin"], out["EntryMax"] = (tex_number(round_2sf(r)) for r in (min(ratios), max(ratios)))
    out["DecayMin"], out["DecayMax"] = str(min(decay)), str(max(decay))
    # - Speed variation inside the fit regions (user, 2026-12-01, "the broad option"; replaces the
    #   eye-chosen segments of ball 6 with a fixed rule): each region split into four equal quarters,
    #   mean v_i (12) per quarter, spread = (fastest - slowest) / v_f. Ball 3 is the clean one.
    #   Temperature equivalent of ball 6's smooth spread from the literature graph's slope near T.
    quarters = quarter_speeds(results["balls"])
    spread = {n: max(q) - min(q) for n, q in quarters.items()}
    assert int(np.argmin(quarters[1])) == 3, "ball 1's change is no longer in its last quarter: revise"
    # Ball 6's wave in position (same quarters rule, on the residuals) against its diameter: the size
    # of the tracked point's drift that would explain it (user, 2026-12-02: "why is it true").
    rq = [x.mean() for x in np.array_split(np.asarray(results["balls"][6]["fit"]["residuals"]), 4)]
    wave = max(rq) - min(rq)
    out["WaveMM"] = tex_number(round_2sf(10 * wave))
    out["WaveDiamRel"] = tex_number(round_2sf(100 * wave / g[6]["d"])) + r"\%"
    assert wave < 0.1 * g[6]["d"], "ball 6's wave is no longer a small fraction of its diameter: revise"
    res_std = {int(n): np.std(b["fit"]["residuals"]) for n, b in results["balls"].items()}
    assert min(res_std, key=res_std.get) == 3, "ball 3 no longer has the smallest residuals: revise the wave bullet"
    others = [spread[n] for n in spread if n != 3]
    assert spread[3] < min(others) / 2, "ball 3 is no longer the clean one: revise the discussion"
    out["QuartMin"], out["QuartMax"] = (tex_number(round_2sf(100 * s)) + r"\%" for s in (min(others), max(others)))
    out["QuartThree"] = tex_number(round_2sf(100 * spread[3])) + r"\%"
    out["QuartSix"] = tex_number(round_2sf(100 * spread[6])) + r"\%"
    e_lo, e_hi = theory_eta_cp(T_GLYCERIN - 1), theory_eta_cp(T_GLYCERIN + 1)
    slope = (np.log(e_lo) - np.log(e_hi)) / 2   # per degC, central difference over T +- 1
    out["EtaLoCP"], out["EtaHiCP"] = f"{e_lo:.0f}", f"{e_hi:.0f}"
    out["TLo"], out["THi"] = f"{T_GLYCERIN - 1:.1f}", f"{T_GLYCERIN + 1:.1f}"
    out["EtaPerDeg"] = tex_number(round_2sf(100 * slope)) + r"\%"
    out["DTSix"] = tex_number(round_2sf(spread[6] / slope))
    starts = [b["t_region"][0] for b in results["balls"].values()]
    out["StartMin"], out["StartMax"] = (tex_number(round_2sf(s)) for s in (min(starts), max(starts)))
    # The text gives the cause: group 1's diameter error (the spread of its three balls, its third ball
    # being smaller, see DmGroupOne), not its larger r. Keep that true if the data change.
    dr = np.array([g[n]["dr"] for n in sorted(g, key=int)])
    assert big == 0 and dr[0] > 3 * np.delete(dr, 0).max(), "group 1's r error no longer dominates: revise the results text"
    return out


def write_ball_table(balls, path):
    """Per-ball fit results (body): region, points, v_f, relative error, chi2_red, p."""
    rows = []
    for n, b in sorted(balls.items()):
        f = b["fit"]
        rows.append(rf"    {n} & \textenglish{{{b['region'][0]}--{b['region'][1]}}} & {b['n_points']} & ${tex_pm(b['vf'], b['dvf'])}$ & "
                    rf"${tex_rel(b['vf'], b['dvf'])}$ & ${tex_pm(f['params'][0], f['errors'][0])}$ & ${tex_rel(f['params'][0], f['errors'][0])}$ & ${tex_number(round_2sf(f['chi2_red']))}$ & ${tex_number(round_2sf(f['p']))}$ \\ \hline")
    path.write_text("% Generated by analysis/analysis.py -- do not edit by hand.\n" + "\n".join(rows) + "%\n", encoding="utf-8")  # % : no empty row after \input


def write_group_table(groups, path):
    """Per-group means and errors (appendix): m, d, r, V with errors."""
    rows = []
    for n, g in sorted(groups.items()):
        # relative error in the cell, on a second line so the table fits the width (user, 2026-12-03)
        cell = lambda v, dv: rf"\begin{{tabular}}{{@{{}}c@{{}}}}${tex_pm(v, dv)}$ \\ $({tex_rel(v, dv)})$\end{{tabular}}"
        rows.append(rf"    {n} & {cell(g['m'], g['dm'])} & {cell(g['d'], g['dd'])} & {cell(g['r'], g['dr'])} & {cell(g['V'], g['dV'])} \\ \hline")
    path.write_text("% Generated by analysis/analysis.py -- do not edit by hand.\n" + "\n".join(rows) + "%\n", encoding="utf-8")  # % : no empty row after \input


def quarter_speeds(balls):
    """Each fit region split into four equal quarters (np.array_split): mean v_i (12) per quarter,
    relative to v_f (user, 2026-12-01: a fixed rule instead of eye-chosen segments). {n: [q1..q4]}."""
    out = {}
    for n, b in balls.items():
        i0, i1 = b["region"]
        q = [x.mean() for x in np.array_split(np.asarray(b["v"])[i0 - 1:i1], 4)]   # v index k = frame k+1
        out[int(n)] = [x / b["vf"] - 1 for x in q]
    return out


# Table 7 values in blue until the user approves the 2 s.f. rounding (2026-12-03); set False then.
QUARTER_TABLE_REVIEW = False


def write_quarter_table(balls, path):
    """Appendix: per-ball quarter speeds relative to v_f and their spread, in percent."""
    rows = []
    for n, q in sorted(quarter_speeds(balls).items()):
        # values without error: 2 significant figures (rules 5.2; user, 2026-12-03)
        sig = lambda v: ("+" if v > 0 else "") + tex_number(round_2sf(100 * v))
        blue = (lambda c: rf"\added{{{c}}}") if QUARTER_TABLE_REVIEW else (lambda c: c)   # review colour, rules 2.4c
        cells = " & ".join(blue(f"${sig(x)}\\%$") for x in q)
        rows.append(rf"    {n} & {cells} & {blue(f'${tex_number(round_2sf(100 * (max(q) - min(q))))}\\%$')} \\ \hline")
    path.write_text("% Generated by analysis/analysis.py -- do not edit by hand.\n" + "\n".join(rows) + "%\n", encoding="utf-8")


def write_raw_table(A, path):
    """Raw part-a measurements (appendix, rules 4.5.2): unrounded, as recorded."""
    rows = []
    for n, balls in sorted(A["categories"].items()):
        for b in balls:
            rows.append(rf"    {n} & {b['no']} & ${b['mass']:.3f}$ & ${b['d']:.3f}$ \\ \hline")
    path.write_text("% Generated by analysis/analysis.py -- do not edit by hand.\n" + "\n".join(rows) + "%\n", encoding="utf-8")  # % : no empty row after \input


def main():
    FIGURES.mkdir(exist_ok=True)
    A = part_a()
    assert sorted(A["categories"]) == list(range(1, 7)), sorted(A["categories"])
    assert all(len(b) == 3 for b in A["categories"].values())
    tracks = {n: ball_track(n) for n in range(1, N_TRACKS + 1)}
    groups = part_a_stats(A)
    dens = density_fit(groups)
    rho_l, drho_l = A["rho"]["value"], A["rho"]["res"] / SQRT12  # booklet (28)
    plot_fit(dens, "Ball mass vs volume", r"$V$ [cm$^3$]", r"$m$ [g]", FIGURES / "density-fit.pdf")
    plot_residuals(dens, "Residuals: mass vs volume", r"$V$ [cm$^3$]", r"$m - f(V)$ [g]",
                   FIGURES / "density-res.pdf")
    balls = {n: part_b_ball(n, tracks[n]) for n in range(1, N_TRACKS + 1)}
    check_regions(balls)
    assert all(b["fit"]["p"] > 0.95 for b in balls.values()), "a ball p-value <= 0.95: revise the results text"
    rho_b, drho_b = dens["params"][1], dens["errors"][1]
    visc = viscosity_fit(groups, balls, rho_b, drho_b, rho_l, drho_l)
    eta_th = theory_eta_cp(T_GLYCERIN, draw_to=FIGURES / "eta-reading.png") / 100   # P
    deta_th = READ_ERR_CP / 100                          # P, direct estimate (see READ_ERR_CP)
    n_sigma = abs(visc["eta"] - eta_th) / np.hypot(visc["deta"], deta_th)   # booklet (51)
    assert n_sigma < 3, "N_sigma >= 3: revise the results text"
    visc.update(eta_th=eta_th, deta_th=deta_th, n_sigma=float(n_sigma))
    plot_fit(visc, "Terminal velocity vs radius squared", r"$r^2$ [cm$^2$]", r"$v_f$ [cm/s]", FIGURES / "vf-fit.pdf")
    plot_residuals(visc, "Residuals: terminal velocity vs radius squared", r"$r^2$ [cm$^2$]",
                   r"$v_f - f(r^2)$ [cm/s]", FIGURES / "vf-res.pdf")
    chk = check_fit(visc)
    plot_fit(chk, "Check fit: four smallest balls", r"$r^2$ [cm$^2$]", r"$v_f$ [cm/s]", FIGURES / "vf-check-fit.pdf")
    plot_residuals(chk, "Residuals: check fit, four smallest balls", r"$r^2$ [cm$^2$]",
                   r"$v_f - f(r^2)$ [cm/s]", FIGURES / "vf-check-res.pdf")
    for n, b in balls.items():
        plot_track(n, tracks[n], b["region"], FIGURES / f"ball{n}-track.pdf")
        # y-axis of both trail graphs: the residual range inside the visual region, padded by that
        # range on each side, so the entry frames do not flatten the rest.
        tt = np.asarray(tracks[n]["t"], float); tt = tt - tt[0]
        yv = np.asarray(tracks[n]["y"], float) * SCALE[n]
        pv = region_fit(n, tracks[n], VISUAL_REGIONS[n])
        rin = (yv - linear(pv, tt))[VISUAL_REGIONS[n][0]:VISUAL_REGIONS[n][1] + 1]
        span = rin.max() - rin.min(); ylim = (rin.min() - span, rin.max() + span)
        plot_track_residuals(n, tracks[n], pv, VISUAL_REGIONS[n], f"Ball {n}: residuals, first region",
                             ylim, FIGURES / f"ball{n}-track-res-first.pdf")
        plot_track_residuals(n, tracks[n], b["fit"]["params"], b["region"], f"Ball {n}: residuals, final region",
                             ylim, FIGURES / f"ball{n}-track-res.pdf")
        plot_fit(b["fit"], f"Ball {n}: height vs time (fit region)", r"$t$ [s]", r"$y$ [cm]", FIGURES / f"ball{n}-fit.pdf")
        plot_residuals(b["fit"], f"Ball {n}: residuals", r"$t$ [s]", r"$y - f(t)$ [cm]", FIGURES / f"ball{n}-res.pdf")
    results = {"part_a": A, "groups": groups, "density_fit": dens,
               "rho_l": rho_l, "drho_l": drho_l, "balls": balls, "viscosity_fit": visc, "check_fit": chk,
               "tracks_n_rows": {n: len(t["t"]) for n, t in tracks.items()}}
    write_numbers(macros(results), REPORT / "numbers.tex")
    write_ball_table(balls, REPORT / "ball_table.tex")
    write_group_table(groups, REPORT / "group_table.tex")
    write_raw_table(A, REPORT / "raw_table.tex")
    write_quarter_table(balls, REPORT / "quarter_table.tex")
    (HERE / "results.json").write_text(json.dumps(results, indent=2))
    print(f"read: density, {len(A['categories'])} categories x 3 balls, "
          f"{N_TRACKS} tracks ({', '.join(str(len(t['t'])) for t in tracks.values())} rows)")


if __name__ == "__main__":
    main()
