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
import json
import sys
from pathlib import Path

import numpy as np
import openpyxl
from scipy import stats as sps

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # lab root, for labtools
from labtools.fit import calc_stats, linear, odr_fit  # noqa: E402
from labtools.rounding import write_numbers  # noqa: E402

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
        dmu = np.sqrt(((vA * dvA) ** 2 + (vB * dvB) ** 2) / (g * L) ** 2
                      + mu ** 2 * ((dg / g) ** 2 + (dL / L) ** 2))
        mus.append({"vA": vA, "dvA": dvA, "vB": vB, "dvB": dvB, "mu": float(mu), "dmu": float(dmu)})
    mu = np.array([r["mu"] for r in mus])
    stat = float(mu.std(ddof=1) / np.sqrt(len(mu)))
    mi = inst([r["dmu"] for r in mus])
    return {"x1": x1, "x2": x2, "L": L, "dL": dL, "runs": mus, "mu": float(mu.mean()),
            "mu_stat": stat, "mu_inst": mi, "dmu": float(np.hypot(stat, mi))}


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
        runs.append({"start": s, "end": e, "t_start": float(t[s]), "t_end": float(t[e]),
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


def macros(results):
    """Every reported value as LaTeX, already rounded: {macro name (letters only): string}.
    Filled once the user has reviewed the numbers (todo 9)."""
    return {}


def main():
    FIGURES.mkdir(exist_ok=True)
    B = part_b()
    A = part_a(B["g"], B["dg"])
    C = part_c(B["g"], B["dg"])
    results = {"part_a": A, "part_b": B, "part_c": C,
               "friction_ratio": A["mu"] * B["M"]["mean"] / B["m"]["mean"]}
    write_numbers(macros(results), REPORT / "numbers.tex")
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
