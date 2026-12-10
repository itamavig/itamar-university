"""Friction and energy analysis, following the approved plan (report/main.tex, תכנון עיבוד התוצאות).

Part ב first, because g from its fit is used everywhere g appears (plan intro, todo 8e open):
  masses (mean, D(32)+(34), D(28), D(35)), heights (9), velocity per height (8) + (10),
  linear fit (12) of h on x = v^2 (13), g by (14), N_sigma vs 9.81 +- 0.10 by D(51).
Part א: L by (6), mu_i by (7), mean with D(32)+(34) and (8), combined by D(35).
Part ג: window per run (first moving sample .. first sample at the minimum), parabolic fit (15),
  push check (leading run of residuals beyond 3 errors), a by (16), mean a with (8), mu by (17).

Fit code (odr_fit, calc_stats, linear) and the course rounding come from ../../labtools/.

Outputs (paths relative to this file):
  ../report/numbers.tex  -- one \\newcommand per reported value, already rounded (once results are written)
  results.json           -- unrounded values
"""
import itertools
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import openpyxl
from scipy import stats as sps

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # lab root, for labtools
from labtools.fit import calc_stats, linear, odr_fit  # noqa: E402
from labtools.rounding import round_2sf, tex_number, tex_pm, tex_rel, write_numbers  # noqa: E402

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
XLSX = ROOT / "friction.xlsx"  # raw data as exported in the lab (same file as DATA in ../Makefile)
REPORT = ROOT / "report"
FIGURES = REPORT / "figures"

G_LIT, DG_LIT = 9.81, 0.10      # theory section / briefing
SQ12 = np.sqrt(12)

# Flag spacing (user, 2026-12-08): measured 120 mm over 12 spacings (ruler res 1 mm, D(28)), but
# 0.012 m was entered in Capstone for parts א and ב. Speeds are corrected by D_MEAS / D_ENT (booklet
# p.14, a known systematic error corrected after the fact). The ratio is shared by every speed, so its
# error is not put in each speed's error but in g's, by D(43) (user, option A).
D_MEAS = 0.120 / 12
DD_MEAS = (0.001 / SQ12) / 12
D_ENT = 0.012
K = D_MEAS / D_ENT


def display_res(v):
    """Capstone showed every speed to 3 significant figures (user, 2026-12-08): the resolution is the
    last displayed digit (D(28), booklet p.9). Excel drops trailing zeros (1.30 is stored as 1.3)."""
    return 10.0 ** (np.floor(np.log10(abs(v))) - 2)


def combined(values, res):
    """Mean, statistical error D(32)+(34), resolution error D(28), combined D(35)."""
    x = np.asarray(values, dtype=float)
    n = len(x)
    stat = x.std(ddof=1) / np.sqrt(n) if n > 1 else 0.0
    r = res / SQ12
    return {"mean": float(x.mean()), "stat": float(stat), "res": float(r),
            "err": float(np.hypot(stat, r)), "n": n}


def inst(errors):
    """Report (8): error of a mean from the measurements' own errors, D(43) applied to the mean."""
    e = np.asarray(errors, dtype=float)
    return float(np.sqrt((e ** 2).sum()) / len(e))


def nsigma(a, da, b, db):
    """D(51)."""
    return abs(a - b) / np.hypot(da, db)


def fit_summary(f, guesses, x, dx, y, dy):
    beta, sd, cov, out = odr_fit(f, guesses, x, dx, y, dy)
    res, dof, chi2red, p = calc_stats(f, x, y, beta, out)
    return {"params": [float(b) for b in beta], "errors": [float(s) for s in sd],
            "rel": [float(abs(s / b)) for b, s in zip(beta, sd)],
            "chi2red": float(chi2red), "p": float(p), "dof": int(dof),
            "residuals": [float(r) for r in res]}


def sheet_rows(name):
    ws = openpyxl.load_workbook(XLSX, data_only=True)[name]
    return [r for r in ws.iter_rows(values_only=True)]


# ---------------------------------------------------------------- part ב
def part_b():
    rows = sheet_rows("parts a,b")
    # masses: the two 4-row tables after "weight" and "cart"
    def table_after(label):
        i = next(k for k, r in enumerate(rows) if r[0] == label)
        return [r[1] for r in rows[i + 2:i + 6]], rows[i + 2][2]
    m_vals, m_res = table_after("weight")
    M_vals, M_res = table_after("cart")
    m = combined(np.array(m_vals) / 1000, m_res / 1000)
    M = combined(np.array(M_vals) / 1000, M_res / 1000)

    i0 = next(k for k, r in enumerate(rows) if r[0] == "height / velocity")
    lab = next(c for c in rows[i0] if isinstance(c, str) and c.startswith("location 0"))
    x0 = float(lab.split(":")[1].replace("cm", "")) / 100        # "location 0: 79.6 cm"
    data = [r for r in rows[i0 + 2:] if isinstance(r[0], int) and r[3] is not None]
    dxread = 0.003                                   # the experimenter's estimate (plan, part ב)
    heights = []
    for loc in dict.fromkeys(r[1] for r in data):    # keep the measurement order
        d = [r for r in data if r[1] == loc]
        vC = np.array([r[3] for r in d], float)            # as displayed by Capstone
        v = K * vC                                           # corrected speed
        ev = K * np.array([r[4] for r in d], float)          # Capstone fit errors, corrected
        n = len(v)
        stat = v.std(ddof=1) / np.sqrt(n)
        vi = inst(ev)
        vres = float(np.sqrt(np.mean([(K * display_res(x) / SQ12) ** 2 for x in vC])))
        dv = float(np.sqrt(stat ** 2 + vi ** 2 + vres ** 2))      # report (10)
        h = x0 - loc / 100                                        # report (9)
        heights.append({"loc_cm": loc, "h": h, "dh": float(np.hypot(dxread, dxread)),
                        "v": float(v.mean()), "dv": dv, "v_stat": float(stat), "v_inst": vi,
                        "v_res": float(vres), "n": n})
    h = np.array([r["h"] for r in heights]); dh = np.array([r["dh"] for r in heights])
    v = np.array([r["v"] for r in heights]); dv = np.array([r["dv"] for r in heights])
    x = v ** 2; dx = 2 * v * dv                                   # report (13)
    fit = fit_summary(linear, [0.0, 0.2], x, dx, h, dh)
    a1, da1 = fit["params"][1], fit["errors"][1]
    Mm, mm = M["mean"], m["mean"]
    g = (Mm + mm) / (2 * mm * a1)                                 # report (14)
    dg = g * np.sqrt((da1 / a1) ** 2 + (2 * DD_MEAS / D_MEAS) ** 2 + (M["err"] / (Mm + mm)) ** 2
                     + (Mm * m["err"] / (mm * (Mm + mm))) ** 2)
    return {"m": m, "M": M, "x0": x0, "heights": heights, "x": x.tolist(), "dx": dx.tolist(),
            "fit": fit, "g": float(g), "dg": float(dg), "g_rel": float(dg / g),
            "g_nsigma": float(nsigma(g, dg, G_LIT, DG_LIT))}


# ---------------------------------------------------------------- part א
def part_a(g, dg):
    rows = sheet_rows("parts a,b")
    i = next(k for k, r in enumerate(rows) if r[0] == "gates location")
    x1, x2 = rows[i + 2][1] / 100, rows[i + 3][1] / 100
    dxg = 0.02 / SQ12                                  # gate width 2 cm, D(28) (user, 2026-12-08)
    L, dL = x2 - x1, float(np.hypot(dxg, dxg))         # report (6)
    j = next(k for k, r in enumerate(rows) if r[0] == "velocity")
    runs = [r for r in rows[j + 2:j + 6]]
    mus = []
    for r in runs:
        vAC, evA, _, vBC, evB, _ = r[1:7]
        vA, vB = K * vAC, K * vBC                                                      # corrected
        dvA = float(K * np.hypot(evA, display_res(vAC) / SQ12))                        # D(35)
        dvB = float(K * np.hypot(evB, display_res(vBC) / SQ12))
        mu = (vA ** 2 - vB ** 2) / (2 * g * L)                                         # report (7)
        # own error only: g and L are shared by all runs, added once to the mean (todo 9i, user 2026-12-08)
        dmu = np.sqrt((vA * dvA) ** 2 + (vB * dvB) ** 2) / (g * L)                    # report (8)
        mus.append({"vA": vA, "dvA": dvA, "vB": vB, "dvB": dvB, "mu": float(mu), "dmu": float(dmu)})
    mu = np.array([r["mu"] for r in mus])
    stat = float(mu.std(ddof=1) / np.sqrt(len(mu)))
    mi = inst([r["dmu"] for r in mus])
    shared = float(mu.mean() * np.hypot(dg / g, dL / L))                               # D(43), once: report eq:mubar
    return {"x1": x1, "x2": x2, "L": L, "dL": dL, "runs": mus, "mu": float(mu.mean()),
            "mu_stat": stat, "mu_inst": mi, "mu_shared": shared,
            "dmu": float(np.sqrt(stat ** 2 + mi ** 2 + shared ** 2))}                  # D(35)


# ---------------------------------------------------------------- part ב energies
def energy(A, B):
    """Two alternatives, both kept until the user picks (2026-12-10):
    fit 2 (briefing 1.4.3): U_g vs E_k, linear, U_g with g from fit 1 (the instructor, in the lab);
    the energy-balance graph (not in the briefing, user 2026-12-10): E_k, W_f and E_k + W_f vs U_g,
    U_g and W_f with the literature g, so the balance does not hold by construction.
    Point errors carry only the per-point quantities (h, v). m, M, g and mu are shared by every point
    and are left out of the point errors, as d is in fit 1."""
    m, M = B["m"]["mean"], B["M"]["mean"]
    h = np.array([q["h"] for q in B["heights"]]); dh = np.array([q["dh"] for q in B["heights"]])
    v = np.array([q["v"] for q in B["heights"]]); dv = np.array([q["dv"] for q in B["heights"]])
    Ek = 0.5 * (M + m) * v ** 2; dEk = (M + m) * v * dv                 # report eq:Ekin
    U = m * B["g"] * h; dU = m * B["g"] * dh                             # report eq:Ug, g of fit 1
    fit = fit_summary(linear, [0.0, 1.0], Ek, dEk, U, dU)
    f1 = B["fit"]
    # g comes from fit 1, so fit 2 is fit 1 rescaled: slope 1, same chi2_red and p, residuals m g times
    # fit 1's. The results text states all three.
    assert abs(fit["params"][1] - 1) < 1e-4, fit["params"]
    assert abs(fit["chi2red"] / f1["chi2red"] - 1) < 1e-3 and abs(fit["p"] - f1["p"]) < 1e-3
    assert np.allclose(fit["residuals"], m * B["g"] * np.array(f1["residuals"]), rtol=1e-3, atol=1e-7)
    Ul = m * G_LIT * h; dUl = m * G_LIT * dh                             # report eq:Ug, literature g
    W = A["mu"] * M * G_LIT * h; dW = A["mu"] * M * G_LIT * dh           # report eq:Wf
    S = Ek + W; dS = np.hypot(dEk, dW)                                   # D(43)
    # results text: every sum point lies below y = x and none reaches it within its error bars
    assert np.all(S + dS < Ul - dUl)
    # trendlines (user 2026-12-10): E_k gets a least-squares line, drawn only, its parameters and
    # statistics are not reported. W_f / U_g = mu M / m for every point, so W_f's line is exact, and the
    # sum's line is the sum of the two.
    trend = fit_summary(linear, [0.0, 1.0], Ul, dUl, Ek, dEk)
    wslope = A["mu"] * M / m
    assert np.allclose(W / Ul, wslope)
    a0, a1 = fit["params"]; da0, da1 = fit["errors"]
    return {"h": h.tolist(), "Ek": Ek.tolist(), "dEk": dEk.tolist(), "U": U.tolist(), "dU": dU.tolist(),
            "fit": fit, "a1_ns": float(abs(a1 - 1) / da1), "a0_ns": float(abs(a0) / da0),   # D(53)
            "Ul": Ul.tolist(), "dUl": dUl.tolist(), "W": W.tolist(), "dW": dW.tolist(),
            "S": S.tolist(), "dS": dS.tolist(), "trend": [float(x) for x in trend["params"]],
            "wslope": float(wslope)}


# ---------------------------------------------------------------- part ג
def parab(A, x):
    return A[0] + A[1] * x + A[2] * x ** 2


def window(d):
    """Plan, part ג: start = first sample that differs from the rest distance before the motion,
    end = first sample at the lowest distance. The rest distance is the value the cart holds
    before the motion: the most frequent value before the end."""
    end = int(np.argmin(d))
    vals, counts = np.unique(d[:end], return_counts=True)
    rest = vals[np.argmax(counts)]
    start = int(np.nonzero(d[:end] == rest)[0][-1]) + 1
    return start, end, float(rest)


# Recording errors, removed before the window search (G: recording errors are dropped and said so in
# Results). Approved by the user 2026-12-08: run 1, t = 0.05 s reads 0.83 m between 1.42 and 1.38 m,
# a 0.55 m jump in 0.05 s and back, before the motion.
RECORDING_ERRORS = {0: [0.05]}


def residual_z(f, beta, x, dx, y, dy):
    """Residual in units of each point's effective error sqrt(dy^2 + (f'(x) dx)^2), as ODR weighs it."""
    slope = beta[1] + 2 * beta[2] * x
    return (y - f(beta, x)) / np.sqrt(dy ** 2 + (slope * dx) ** 2)


def part_c(g, dg):
    rows = sheet_rows("part c")[1:]
    M = combined([500.931], 0.001)                  # identical readings: resolution only
    M0 = combined([95.465], 0.001)
    M = {k: (v / 1000 if k != "n" else v) for k, v in M.items()}
    M0 = {k: (v / 1000 if k != "n" else v) for k, v in M0.items()}
    dd = dt = 0.01 / SQ12
    runs = []
    for c in range(3):
        t = np.array([r[2 * c] for r in rows if r[2 * c] is not None], float)
        d = np.array([r[2 * c + 1] for r in rows if r[2 * c + 1] is not None], float)
        keep = ~np.isin(np.round(t, 2), RECORDING_ERRORS.get(c, []))
        t, d = t[keep], d[keep]
        s, e, rest = window(d)
        tt, yy = t[s:e + 1] - t[s], d[s:e + 1]
        dx = np.full_like(tt, dt); dy = np.full_like(yy, dd)
        first = fit_summary(parab, [yy[0], -1.0, 0.5], tt, dx, yy, dy)
        z = residual_z(parab, first["params"], tt, dx, yy, dy)
        drop = 0
        while drop < len(z) and abs(z[drop]) > 3:
            drop += 1
        fit = first
        if drop:
            t2 = tt[drop:] - tt[drop]
            fit = fit_summary(parab, first["params"], t2, dx[drop:], yy[drop:], dy[drop:])
        a2, da2 = fit["params"][2], fit["errors"][2]
        runs.append({"t": tt.tolist(), "d": yy.tolist(), "dt": dt, "dd": dd,
                     "start": s, "end": e, "t_start": float(t[s]), "t_end": float(t[e]),
                     "rest": rest, "n": int(e - s + 1), "z_first": [float(v) for v in z[:5]],
                     "dropped": drop, "fit_full": first, "fit": fit,
                     "a": 2 * a2, "da": 2 * da2})                                 # report (16)
    a = np.array([r["a"] for r in runs])
    stat = float(a.std(ddof=1) / np.sqrt(len(a)))
    ai = inst([r["da"] for r in runs])
    abar, dabar = float(a.mean()), float(np.hypot(stat, ai))
    Mm, M0m = M["mean"], M0["mean"]
    mu = (Mm / M0m + 1) * abar / g                                                # report (17)
    dmu = mu * np.sqrt((dabar / abar) ** 2 + (dg / g) ** 2
                       + (M["err"] ** 2 + (Mm / M0m * M0["err"]) ** 2) / (Mm + M0m) ** 2)
    return {"M": M, "M0": M0, "runs": runs, "a": abar, "a_stat": stat, "a_inst": ai, "da": dabar,
            "mu": float(mu), "dmu": float(dmu)}


# ---------------------------------------------------------------- report outputs
def n2(v):
    """Value without error, 2 significant figures (booklet rounding)."""
    return tex_number(round_2sf(v))


def macros(r):
    """Every reported value as LaTeX, already rounded: {macro name (letters only): string}."""
    A, B, C = r["part_a"], r["part_b"], r["part_c"]
    out = {}
    # flag spacing
    out["DMeas"] = tex_pm(D_MEAS * 100, DD_MEAS * 100)                 # cm
    out["DMeasRel"] = tex_rel(D_MEAS, DD_MEAS)
    # part א
    out["LVal"] = tex_pm(A["L"], A["dL"])
    out["LRel"] = tex_rel(A["L"], A["dL"])
    out["MuA"] = tex_pm(A["mu"], A["dmu"])
    out["MuARel"] = tex_rel(A["mu"], A["dmu"])
    # per-run relative errors against the 5% threshold (the results text names runs 1-2 above, 3-4 below)
    rels = [run["dmu"] / run["mu"] for run in A["runs"]]
    assert [x > 0.05 for x in rels] == [True, True, False, False], rels
    for k, run in zip(("One", "Two", "Three", "Four"), A["runs"]):
        out[f"MuA{k}Rel"] = tex_rel(run["mu"], run["dmu"])
    # consistency of the four runs: N_sigma (51) for every pair; the text reports the largest
    pairs = {(i, j): nsigma(a["mu"], a["dmu"], b["mu"], b["dmu"])
             for (i, a), (j, b) in itertools.combinations(enumerate(A["runs"], 1), 2)}
    assert max(pairs.values()) < 3, pairs
    out["MuANsMax"] = n2(max(pairs.values()))
    # the two parts of the mean's error (text: the propagated part is the larger)
    assert A["mu_inst"] > max(A["mu_stat"], A["mu_shared"])
    out["MuAStat"] = f"{round_2sf(A['mu_stat']):f}"
    out["MuAInst"] = f"{round_2sf(A['mu_inst']):f}"
    out["FricRatio"] = n2(r["friction_ratio"] * 100) + r"\%"
    # fit 2 (U_g vs E_k)
    f2 = r["energy"]["fit"]
    out["BTwoAZero"] = tex_pm(f2["params"][0], f2["errors"][0])                 # J
    out["BTwoAZeroRel"] = tex_rel(f2["params"][0], f2["errors"][0])
    out["BTwoAOne"] = tex_pm(f2["params"][1], f2["errors"][1])
    out["BTwoAOneRel"] = tex_rel(f2["params"][1], f2["errors"][1])
    out["BTwoAOneNs"] = n2(r["energy"]["a1_ns"])
    out["BTwoAZeroNs"] = n2(r["energy"]["a0_ns"])
    assert r["energy"]["a0_ns"] < 3 and f2["rel"][0] > 0.05 and f2["rel"][1] < 0.05 and f2["p"] > 0.95
    # goal 1 (user, 2026-12-10): mu M/m << 1 (instructor) judged against g's relative error; the text says "larger"
    assert r["friction_ratio"] > r["part_b"]["dg"] / r["part_b"]["g"]
    # part ב
    out["MassHanger"] = tex_pm(B["m"]["mean"] * 1e3, B["m"]["err"] * 1e3)   # g
    out["MassCart"] = tex_pm(B["M"]["mean"] * 1e3, B["M"]["err"] * 1e3)     # g
    f = B["fit"]
    out["BAZero"] = tex_pm(f["params"][0] * 100, f["errors"][0] * 100)     # cm
    out["BAZeroRel"] = tex_rel(f["params"][0], f["errors"][0])
    out["BAOne"] = tex_pm(f["params"][1], f["errors"][1])                  # s^2/m
    out["BAOneRel"] = tex_rel(f["params"][1], f["errors"][1])
    out["BChi"] = n2(f["chi2red"]); out["BP"] = n2(f["p"])
    out["BAZeroNs"] = n2(abs(f["params"][0]) / f["errors"][0])             # a0 vs 0, D(53)
    out["GVal"] = tex_pm(B["g"], B["dg"]); out["GRel"] = tex_rel(B["g"], B["dg"])
    out["GNs"] = n2(B["g_nsigma"])
    # part ג
    out["MassCartC"] = tex_pm(C["M"]["mean"] * 1e3, C["M"]["err"] * 1e3)
    out["MassSled"] = tex_pm(C["M0"]["mean"] * 1e3, C["M0"]["err"] * 1e3)
    for k, run in zip(("One", "Two", "Three"), C["runs"]):
        f = run["fit"]
        for j, name in enumerate(("AZero", "AOne", "ATwo")):
            out[f"C{k}{name}"] = tex_pm(f["params"][j], f["errors"][j])
            out[f"C{k}{name}Rel"] = tex_rel(f["params"][j], f["errors"][j])
        out[f"C{k}Chi"] = n2(f["chi2red"]); out[f"C{k}P"] = n2(f["p"])
        out[f"C{k}Acc"] = tex_pm(run["a"], run["da"]); out[f"C{k}AccRel"] = tex_rel(run["a"], run["da"])
        out[f"C{k}TStart"] = f"{run['t_start']:.2f}"; out[f"C{k}TEnd"] = f"{run['t_end']:.2f}"
        out[f"C{k}N"] = str(run["n"])
        assert run["dropped"] == 0, "push check now removes samples: fix the results text"
    # residual facts used in the results text (asserted, so a data change breaks the build, not the text)
    fb = B["fit"]; xb = np.array(B["x"]); dxb = np.array(B["dx"])
    dhb = np.array([q["dh"] for q in B["heights"]]); rb = np.array(fb["residuals"])
    assert np.all(np.abs(rb) < dhb), "fit 1: a residual exceeds its height error: fix the results text"
    out["BResAbove"] = str(int((rb > 0).sum())); out["BResN"] = str(len(rb))
    k67 = [q["loc_cm"] for q in B["heights"]].index(67)
    assert int(np.argmin(rb)) == k67, "fit 1: the 67 cm point is no longer the most negative residual"
    out["BResLast"] = tex_number(round_2sf(rb[k67] * 100)); out["DhB"] = tex_number(round_2sf(dhb[0] * 100))
    for k, run in zip(("One", "Two", "Three"), C["runs"]):
        t = np.array(run["t"]); d = np.array(run["d"]); f = run["fit"]
        z = residual_z(parab, f["params"], t, np.full_like(t, run["dt"]), d, np.full_like(d, run["dd"]))
        out[f"C{k}FirstD"] = f"{d[0]:.2f}"
        out[f"C{k}AZeroNs"] = n2(nsigma(f["params"][0], f["errors"][0], d[0], run["dd"]))
        out[f"C{k}ZMax"] = n2(np.abs(z).max()); out[f"C{k}ZThree"] = str(int((np.abs(z) > 3).sum()))
    assert out["COneZThree"] == "0" and out["CThreeZThree"] == "0", "runs 1/3 now have samples beyond 3 errors"
    out["CAccMean"] = tex_pm(C["a"], C["da"]); out["CAccMeanRel"] = tex_rel(C["a"], C["da"])
    out["MuC"] = tex_pm(C["mu"], C["dmu"]); out["MuCRel"] = tex_rel(C["mu"], C["dmu"])
    return out


def _errorbar_fig(x, y, dx, dy, xf, yf, xlabel, ylabel, title, path, fit_label):
    fig, ax = plt.subplots(figsize=(5.5, 3.6))
    ax.errorbar(x, y, xerr=dx, yerr=dy, fmt=".b", ecolor="gray", label="data")
    ax.plot(xf, yf, c="r", alpha=0.6, label=fit_label)
    ax.set_xlabel(xlabel); ax.set_ylabel(ylabel)
    ax.set_title(title)  # every graph has a title (Tamir's grading, report-rules §6.1)
    ax.grid(True); ax.legend(); fig.tight_layout(); fig.savefig(path); plt.close(fig)


def _residual_fig(x, res, dx, dy, xlabel, ylabel, title, path):
    fig, ax = plt.subplots(figsize=(5.5, 3.6))
    ax.errorbar(x, res, xerr=dx, yerr=dy, fmt=".b", ecolor="gray", label="residuals")
    ax.hlines(0, min(x), max(x), colors="r", linestyles="dashed")
    ax.set_xlabel(xlabel); ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.grid(True); ax.legend(); fig.tight_layout(); fig.savefig(path); plt.close(fig)


def figures(r):
    B, C = r["part_b"], r["part_c"]
    x, dx = np.array(B["x"]), np.array(B["dx"])
    h = np.array([q["h"] for q in B["heights"]]); dh = np.array([q["dh"] for q in B["heights"]])
    f = B["fit"]; xf = np.linspace(0, x.max() * 1.05, 100)
    _errorbar_fig(x, h * 100, dx, dh * 100, xf, linear(f["params"], xf) * 100,
                  r"$v^2$ [m$^2$/s$^2$]", r"$h$ [cm]", "Hanger height vs. squared cart speed",
                  FIGURES / "b_fit.pdf", "linear fit")
    _residual_fig(x, np.array(f["residuals"]) * 100, dx, dh * 100, r"$v^2$ [m$^2$/s$^2$]",
                  r"$h - f(v^2)$ [cm]", "Residuals of the linear fit", FIGURES / "b_res.pdf")
    E = r["energy"]
    Ek, dEk, U, dU = (np.array(E[k]) for k in ("Ek", "dEk", "U", "dU"))
    f = E["fit"]; xf = np.linspace(0, Ek.max() * 1.05, 100)
    _errorbar_fig(Ek, U, dEk, dU, xf, linear(f["params"], xf), r"$E_k$ [J]", r"$U_g$ [J]",
                  "Potential energy vs. kinetic energy", FIGURES / "b2_fit.pdf", "linear fit")
    _residual_fig(Ek, np.array(f["residuals"]), dEk, dU, r"$E_k$ [J]", r"$U_g - f(E_k)$ [J]",
                  "Residuals of the energy fit", FIGURES / "b2_res.pdf")
    Ul, dUl, W, dW, S, dS = (np.array(E[k]) for k in ("Ul", "dUl", "W", "dW", "S", "dS"))
    fig, ax = plt.subplots(figsize=(5.5, 3.6))
    ax.errorbar(Ul, Ek, xerr=dUl, yerr=dEk, fmt="o", ms=3, c="b", ecolor="gray", label=r"$E_k$")
    ax.errorbar(Ul, W, xerr=dUl, yerr=dW, fmt="s", ms=3, c="g", ecolor="gray", label=r"$W_f$")
    ax.errorbar(Ul, S, xerr=dUl, yerr=dS, fmt="^", ms=3, c="k", ecolor="gray", label=r"$E_k + W_f$")
    top = Ul.max() * 1.05
    ax.plot([0, top], [0, top], "r--", alpha=0.6, label=r"$y = x$")
    xs = np.array([0, top]); ek = linear(E["trend"], xs); wf = E["wslope"] * xs
    ax.plot(xs, ek, "b-", lw=0.8); ax.plot(xs, wf, "g-", lw=0.8); ax.plot(xs, ek + wf, "k-", lw=0.8)
    ax.set_xlabel(r"$U_g$ [J]"); ax.set_ylabel("energy [J]")
    ax.set_title("Energy balance vs. hanger potential energy")
    ax.grid(True); ax.legend(); fig.tight_layout(); fig.savefig(FIGURES / "b_energy.pdf"); plt.close(fig)
    for i, run in enumerate(C["runs"], 1):
        t, d = np.array(run["t"]), np.array(run["d"]); f = run["fit"]
        tf = np.linspace(0, t.max(), 200)
        n = np.full_like(t, run["dt"]); m = np.full_like(d, run["dd"])
        _errorbar_fig(t, d, n, m, tf, parab(f["params"], tf), r"$t$ [s]", r"$d$ [m]",
                      f"Cart distance from the sonar vs. time (run {i})", FIGURES / f"c_fit_{i}.pdf",
                      "parabolic fit")
        _residual_fig(t, np.array(f["residuals"]) * 100, n, m * 100, r"$t$ [s]", r"$d - f(t)$ [cm]",
                      f"Residuals of the parabolic fit (run {i})", FIGURES / f"c_res_{i}.pdf")


def _table(lines_body, cols, caption, label, comment, small=False, spec=None, ltr=False, approved=False):
    """ltr: the tabular is typeset left to right (English order), for tables of plain numbers.
    approved: the user approved the caption, so it is black (no \\added)."""
    spec = spec or "|" + "|".join("c" * cols) + "|"
    open_, close = ([r"  \begin{otherlanguage}{english}"], [r"  \end{otherlanguage}"]) if ltr else ([], [])
    return "\n".join([f"% Generated by analysis/analysis.py ({comment}) -- do not edit by hand.",
                      r"\begin{table}[H]", r"  \centering"] + ([r"  \small", r"  \setlength{\tabcolsep}{4pt}"] if small else [])
                     + [r"  \renewcommand{\arraystretch}{1.2}"] + open_
                     + [rf"  \begin{{tabular}}{{{spec}}}", r"    \hline"]
                     + lines_body + [r"  \end{tabular}"] + close + [(rf"  \caption{{{caption}}}" if approved else rf"  \caption{{\added{{{caption}}}}}"),
                                     rf"  \label{{{label}}}", r"\end{table}"]) + "\n"


def _raw(v):
    """Raw readings exactly as recorded (raw-data tables are not rounded, report-rules §5)."""
    return f"{v:g}"


def _speed(v):
    """A Capstone speed as displayed: 3 significant figures (Excel stores 1.00 as 1)."""
    return f"{v:#.3g}".rstrip(".")


def tables(r):
    A, B, C = r["part_a"], r["part_b"], r["part_c"]
    rows = sheet_rows("parts a,b")
    # raw part א, with the relative fit error of each speed
    j = next(k for k, q in enumerate(rows) if q[0] == "velocity")
    body = [r"    מדידה & $v_{A,C}\ [\mathrm{m/s}]$ & שגיאת ההתאמה $[\mathrm{m/s}]$ & שגיאה יחסית & $v_{B,C}\ [\mathrm{m/s}]$ & שגיאת ההתאמה $[\mathrm{m/s}]$ & שגיאה יחסית \\ \hline"]
    for q in rows[j + 2:j + 6]:
        body.append(f"    {q[0]} & {_speed(q[1])} & {_raw(q[2])} & ${tex_rel(q[1], q[2])}$ & {_speed(q[4])} & {_raw(q[5])} & ${tex_rel(q[4], q[5])}$ \\\\ \\hline")
    (REPORT / "raw_a.tex").write_text(_table(body, 7,
        r"המהירויות בשני השערים בחלק א׳, שגיאות ההתאמה שלהן והשגיאות היחסיות, כפי שהתקבלו מתוכנת \textenglish{Capstone}, לפני התיקון לפי נוסחה \eqref{eq:vcorr}.",
        "tab:raw-a", "part a raw", small=True), encoding="utf-8")
    # raw part ב: two rows per release position (measurements 1-3, then 4-6), each speed with its
    # fit error and relative error. The position cell spans both rows: no rule under it (\cline{2-7}).
    i0 = next(k for k, q in enumerate(rows) if q[0] == "height / velocity")
    data = [q for q in rows[i0 + 2:] if isinstance(q[0], int) and q[3] is not None]
    two = lambda a, b: r"\begin{tabular}{@{}c@{}}" + a + r" \\ " + b + r"\end{tabular}"  # a two-line header cell
    head = two(r"$v_C \pm \Delta v_C$", r"$[\mathrm{m/s}]$") + " & " + two("שגיאה", "יחסית")
    body = ["    " + two("מיקום השחרור", r"$[\mathrm{cm}]$") + " & " + " & ".join([head] * 3) + r" \\ \hline"]
    for loc in dict.fromkeys(q[1] for q in data):
        cells = [f"${_speed(q[3])} \\pm {_raw(q[4])}$ & ${tex_rel(q[3], q[4])}$" for q in data if q[1] == loc]
        assert len(cells) == 6, (loc, len(cells))
        body.append(f"    {_raw(loc)} & " + " & ".join(cells[:3]) + r" \\ \cline{2-7}")
        body.append("     & " + " & ".join(cells[3:]) + r" \\ \hline")
    (REPORT / "raw_b.tex").write_text(_table(body, 7,
        r"מיקומי השחרור בחלק ב׳ ושש המהירויות $v_C$ בכל מיקום, עם שגיאות ההתאמה שלהן $\Delta v_C$ והשגיאות היחסיות, כפי שהתקבלו מתוכנת \textenglish{Capstone}, לפני התיקון לפי נוסחה \eqref{eq:vcorr}. בכל מיקום, השורה העליונה מכילה את מדידות 1 עד 3 והתחתונה את מדידות 4 עד 6. מיקום האפס הוא $79.6\U{cm}$.",
        "tab:raw-b", "part b raw", small=True), encoding="utf-8")
    # derived part ב: per height, each value with its relative error
    rel = lambda v, e: "$" + tex_rel(v, e) + "$"
    body = [r"    $h\ [\mathrm{cm}]$ & שגיאה יחסית & $v\ [\mathrm{m/s}]$ & שגיאה יחסית & $v^2\ [\mathrm{m^2/s^2}]$ & שגיאה יחסית \\ \hline"]
    for q, x, dx in zip(B["heights"], B["x"], B["dx"]):
        body.append(f"    ${tex_pm(q['h'] * 100, q['dh'] * 100)}$ & {rel(q['h'], q['dh'])} & ${tex_pm(q['v'], q['dv'])}$ & "
                    f"{rel(q['v'], q['dv'])} & ${tex_pm(x, dx)}$ & {rel(x, dx)} \\\\ \\hline")
    (REPORT / "table_b.tex").write_text(_table(body, 6,
        r"הגובה, המהירות המתוקנת הממוצעת וריבועה בכל אחד משמונת הגבהים של חלק ב׳, עם שגיאותיהם והשגיאות היחסיות.",
        "tab:b", "part b per height", small=True), encoding="utf-8")
    # derived part א
    body = [r"    מדידה & $v_A\ [\mathrm{m/s}]$ & שגיאה יחסית & $v_B\ [\mathrm{m/s}]$ & שגיאה יחסית & $\mu_i$ & שגיאה יחסית \\ \hline"]
    for k, q in enumerate(A["runs"], 1):
        body.append(f"    {k} & ${tex_pm(q['vA'], q['dvA'])}$ & {rel(q['vA'], q['dvA'])} & ${tex_pm(q['vB'], q['dvB'])}$ & "
                    f"{rel(q['vB'], q['dvB'])} & ${tex_pm(q['mu'], q['dmu'])}$ & {rel(q['mu'], q['dmu'])} \\\\ \\hline")
    (REPORT / "table_a.tex").write_text(_table(body, 7,
        r"המהירויות המתוקנות בשני השערים ומקדם החיכוך בכל אחת מארבע המדידות של חלק א׳, עם שגיאותיהם והשגיאות היחסיות. שגיאות מקדם החיכוך אינן כוללות את שגיאות $g$ ו-$L$, המשותפות לכל המדידות (נוסחה \eqref{eq:mui}).",
        "tab:a", "part a per run", small=True), encoding="utf-8")
    # results tables (body): quantity, value with its unit, relative error
    def res_table(rows, caption, label, name, approved=False):
        """rows: (quantity, symbol, value, rel); "--" where a cell does not apply."""
        body = [r"    גודל & סימן & ערך & שגיאה יחסית \\ \hline"]
        body += [f"    {q} & {sym} & ${v}$ & {rel} \\\\ \\hline" for q, sym, v, rel in rows]
        (REPORT / name).write_text(_table(body, 4, caption, label, name, approved=approved), encoding="utf-8")
    pct = lambda v, e: "$" + tex_rel(v, e) + "$"
    res_table([("מרווח השנתות שנמדד", "$d$", tex_pm(D_MEAS * 100, DD_MEAS * 100) + r"\U{cm}", pct(D_MEAS, DD_MEAS)),
               ("המרחק בין השערים", "$L$", tex_pm(A["L"], A["dL"]) + r"\U{m}", pct(A["L"], A["dL"])),
               ("מקדם החיכוך הממוצע", r"$\bar{\mu}$", tex_pm(A["mu"], A["dmu"]), pct(A["mu"], A["dmu"])),
               (r"השגיאה הסטטיסטית של $\bar{\mu}$", r"$\Delta \bar{\mu}_{stat}$", f"{round_2sf(A['mu_stat']):f}", "--"),
               ("השגיאה המועברת משגיאות המדידות", r"$\Delta \bar{\mu}_{inst}$", f"{round_2sf(A['mu_inst']):f}", "--"),
               (r"השגיאה הנובעת משגיאות $g$ ו-$L$", r"$\Delta \bar{\mu}_{g,L}$", f"{round_2sf(A['mu_shared']):f}", "--")],
              r"מרווח השנתות, המרחק בין השערים ומקדם החיכוך הממוצע בחלק א׳, עם שגיאותיהם, ושלושת חלקי השגיאה של מקדם החיכוך הממוצע.", "tab:res-a", "res_a.tex", approved=True)  # user, 2026-12-08
    fb = B["fit"]
    res_table([("מסת המנשא עם המשקולת", "$m$", tex_pm(B["m"]["mean"] * 1e3, B["m"]["err"] * 1e3) + r"\U{g}", pct(B["m"]["mean"], B["m"]["err"])),
               ("מסת הקרונית", "$M$", tex_pm(B["M"]["mean"] * 1e3, B["M"]["err"] * 1e3) + r"\U{g}", pct(B["M"]["mean"], B["M"]["err"])),
               ("האיבר החופשי של ההתאמה", "$a_0$", tex_pm(fb["params"][0] * 100, fb["errors"][0] * 100) + r"\U{cm}", pct(fb["params"][0], fb["errors"][0])),
               ("השיפוע של ההתאמה", "$a_1$", tex_pm(fb["params"][1], fb["errors"][1]) + r"\U{s^2/m}", pct(fb["params"][1], fb["errors"][1])),
               ("חי בריבוע המצומצם", r"$\chi^2_{red}$", n2(fb["chi2red"]), "--"),
               (r"\textenglish{p-value}", "--", n2(fb["p"]), "--"),
               ("תאוצת הכובד", "$g$", tex_pm(B["g"], B["dg"]) + r"\U{m/s^2}", pct(B["g"], B["dg"]))],
              r"המסות, הפרמטרים של ההתאמה הלינארית, מדדי טיב ההתאמה ותאוצת הכובד שחולצה בחלק ב׳.", "tab:res-b", "res_b.tex")
    f2 = r["energy"]["fit"]
    res_table([("האיבר החופשי של ההתאמה", "$a_0$", tex_pm(f2["params"][0], f2["errors"][0]) + r"\U{J}", pct(f2["params"][0], f2["errors"][0])),
               ("השיפוע של ההתאמה", "$a_1$", tex_pm(f2["params"][1], f2["errors"][1]), pct(f2["params"][1], f2["errors"][1])),
               ("חי בריבוע המצומצם", r"$\chi^2_{red}$", n2(f2["chi2red"]), "--"),
               (r"\textenglish{p-value}", "--", n2(f2["p"]), "--")],
              r"הפרמטרים של ההתאמה השנייה, האנרגיה הפוטנציאלית כתלות באנרגיה הקינטית, ומדדי טיב ההתאמה שלה.", "tab:res-b2", "res_b2.tex")
    E = r["energy"]
    body = [r"    $h\ [\mathrm{cm}]$ & $E_k\ [\mathrm{J}]$ & שגיאה יחסית & $U_g\ [\mathrm{J}]$ & שגיאה יחסית \\ \hline"]
    for k in range(len(E["h"])):
        body.append(f"    {E['h'][k] * 100:.1f} & ${tex_pm(E['Ek'][k], E['dEk'][k])}$ & {rel(E['Ek'][k], E['dEk'][k])} & "
                    f"${tex_pm(E['U'][k], E['dU'][k])}$ & {rel(E['U'][k], E['dU'][k])} \\\\ \\hline")
    (REPORT / "table_e1.tex").write_text(_table(body, 5,
        r"ההתאמה השנייה: האנרגיה הקינטית לפי נוסחה \eqref{eq:Ekin} והאנרגיה הפוטנציאלית לפי נוסחה \eqref{eq:Ug}, עם תאוצת הכובד מההתאמה הראשונה, בכל אחד משמונת הגבהים, עם שגיאותיהן והשגיאות היחסיות.",
        "tab:e1", "fit 2 energies", small=True), encoding="utf-8")
    body = [r"    $h\ [\mathrm{cm}]$ & $U_g\ [\mathrm{J}]$ & שגיאה יחסית & $W_f\ [\mathrm{J}]$ & שגיאה יחסית & $E_k + W_f\ [\mathrm{J}]$ & שגיאה יחסית \\ \hline"]
    for k in range(len(E["h"])):
        body.append(f"    {E['h'][k] * 100:.1f} & ${tex_pm(E['Ul'][k], E['dUl'][k])}$ & {rel(E['Ul'][k], E['dUl'][k])} & "
                    f"${tex_pm(E['W'][k], E['dW'][k])}$ & {rel(E['W'][k], E['dW'][k])} & "
                    f"${tex_pm(E['S'][k], E['dS'][k])}$ & {rel(E['S'][k], E['dS'][k])} \\\\ \\hline")
    (REPORT / "table_e2.tex").write_text(_table(body, 7,
        r"גרף מאזן האנרגיה: האנרגיה הפוטנציאלית לפי נוסחה \eqref{eq:Ug} ועבודת כוח החיכוך לפי נוסחה \eqref{eq:Wf}, שתיהן עם הערך הספרותי של תאוצת הכובד, וסכום האנרגיה הקינטית ועבודת כוח החיכוך, בכל אחד משמונת הגבהים, עם שגיאותיהם והשגיאות היחסיות.",
        "tab:e2", "energy balance", small=True), encoding="utf-8")
    res_table([("מסת הקרונית", "$M$", tex_pm(C["M"]["mean"] * 1e3, C["M"]["err"] * 1e3) + r"\U{g}", pct(C["M"]["mean"], C["M"]["err"])),
               ("מסת הנגרר", "$M_0$", tex_pm(C["M0"]["mean"] * 1e3, C["M0"]["err"] * 1e3) + r"\U{g}", pct(C["M0"]["mean"], C["M0"]["err"])),
               ("התאוצה הממוצעת", r"$\bar{a}$", tex_pm(C["a"], C["da"]) + r"\U{m/s^2}", pct(C["a"], C["da"])),
               ("מקדם החיכוך של הנגרר", r"$\mu$", tex_pm(C["mu"], C["dmu"]), pct(C["mu"], C["dmu"]))],
              r"המסות, התאוצה הממוצעת של שלוש המדידות ומקדם החיכוך של הנגרר בחלק ג׳.", "tab:res-c", "res_c.tex")
    # summary of the three parabolic fits (body)
    body = [r"    מדידה & $a_0\ [\mathrm{m}]$ & $a_1\ [\mathrm{m/s}]$ & $a_2\ [\mathrm{m/s^2}]$ & $\chi^2_{red}$ & \textenglish{p-value} & $a\ [\mathrm{m/s^2}]$ \\ \hline"]
    for i, run in enumerate(C["runs"], 1):
        f = run["fit"]
        cells = [f"${tex_pm(f['params'][j], f['errors'][j])}$" for j in range(3)]
        cells += [f"${n2(f['chi2red'])}$", f"${n2(f['p'])}$", f"${tex_pm(run['a'], run['da'])}$"]
        body.append(f"    {i} & " + " & ".join(cells) + r" \\ \hline")
    (REPORT / "table_c.tex").write_text(_table(body, 7,
        r"הפרמטרים של שלוש ההתאמות הפרבוליות בחלק ג׳, מדדי טיב ההתאמה שלהן והתאוצה שחולצה מכל אחת לפי נוסחה \eqref{eq:a}.",
        "tab:c", "part c fits", small=True), encoding="utf-8")
    # raw part ג: the fit-window samples of each run, time from the window start. Read down each (t, d)
    # block, then the next block to the right; the table is set left to right (user, 2026-12-08).
    blocks = 4
    for i, run in enumerate(C["runs"], 1):
        pairs = list(zip(run["t"], run["d"]))
        rows_n = -(-len(pairs) // blocks)
        cols = [pairs[b * rows_n:(b + 1) * rows_n] for b in range(blocks)]
        body = ["    " + " & ".join([r"$t\ [\mathrm{s}]$ & $d\ [\mathrm{m}]$"] * blocks) + r" \\ \hline"]
        for k in range(rows_n):
            cells = [f"{c[k][0]:.2f} & {c[k][1]:.2f}" if k < len(c) else " & " for c in cols]
            body.append("    " + " & ".join(cells) + r" \\ \hline")
        (REPORT / f"raw_c_{i}.tex").write_text(_table(body, 2 * blocks,
            f"דגימות הסונאר בתחום ההתאמה של מדידה {i} בחלק ג׳. הזמן נמדד מתחילת התחום.",
            f"tab:raw-c-{i}", f"part c run {i} raw", spec="|" + "||".join(["c|c"] * blocks) + "|", ltr=True),
            encoding="utf-8")


def main():
    FIGURES.mkdir(exist_ok=True)
    B = part_b()
    A = part_a(B["g"], B["dg"])
    C = part_c(B["g"], B["dg"])
    E = energy(A, B)
    results = {"part_a": A, "part_b": B, "part_c": C, "energy": E,
               "friction_ratio": A["mu"] * B["M"]["mean"] / B["m"]["mean"]}
    write_numbers(macros(results), REPORT / "numbers.tex")
    figures(results)
    tables(results)
    (HERE / "results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False))
    return results


if __name__ == "__main__":
    r = main()
    B, A, C = r["part_b"], r["part_a"], r["part_c"]
    print(f"m = {B['m']['mean']*1e3:.3f} ± {B['m']['err']*1e3:.3f} g   M = {B['M']['mean']*1e3:.3f} ± {B['M']['err']*1e3:.4f} g")
    for h in B["heights"]:
        print(f"  h={h['h']*100:5.1f} cm  v={h['v']:.4f} ± {h['dv']:.4f} (stat {h['v_stat']:.4f}, inst {h['v_inst']:.4f}, res {h['v_res']:.5f})")
    f = B["fit"]
    print(f"fit 1: a0 = {f['params'][0]:.5f} ± {f['errors'][0]:.5f}, a1 = {f['params'][1]:.5f} ± {f['errors'][1]:.5f} s²/m, "
          f"chi2red {f['chi2red']:.3f}, p {f['p']:.3f}")
    print(f"g = {B['g']:.3f} ± {B['dg']:.3f} m/s² (rel {B['g_rel']*100:.2f}%), Nσ vs 9.81 = {B['g_nsigma']:.1f}")
    print(f"L = {A['L']:.3f} ± {A['dL']:.4f} m")
    for x in A["runs"]:
        print(f"  mu_i = {x['mu']:.5f} ± {x['dmu']:.5f}")
    print(f"mu_bar = {A['mu']:.5f} ± {A['dmu']:.5f} (stat {A['mu_stat']:.5f}, inst {A['mu_inst']:.5f})")
    print(f"mu M/m = {r['friction_ratio']*100:.2f}%")
    for i, x in enumerate(C["runs"], 1):
        f, ff = x["fit"], x["fit_full"]
        print(f"run {i}: window t {x['t_start']:.2f}-{x['t_end']:.2f} s ({x['n']} pts, rest {x['rest']}), first z {np.round(x['z_first'],1)}, dropped {x['dropped']}")
        print(f"   a0 {f['params'][0]:.4f}±{f['errors'][0]:.4f}  a1 {f['params'][1]:.4f}±{f['errors'][1]:.4f}  a2 {f['params'][2]:.4f}±{f['errors'][2]:.4f}  chi2red {f['chi2red']:.2f} p {f['p']:.3f}  a = {x['a']:.4f} ± {x['da']:.4f}")
    print(f"a_bar = {C['a']:.4f} ± {C['da']:.4f} (stat {C['a_stat']:.4f}, inst {C['a_inst']:.4f})")
    print(f"mu_sled = {C['mu']:.4f} ± {C['dmu']:.4f}")
