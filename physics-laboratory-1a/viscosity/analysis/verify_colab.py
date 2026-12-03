"""Check analysis.py's fits against the course Colab template (user, 2026-12-03: "Do the Colab check").

Standard (free fall, user decision 2026-10-26): every value the report prints must equal the course
template's after course rounding. The template (heat-conduction/colab/LabA_data_processing.ipynb,
cells 1-19) was run unchanged on colab/viscosity_fits.xlsx, one sheet per fit, editing only file_path,
sheet_number and initial_guesses (colab/initial_guesses.json). It ran locally, not on Colab's servers:
same code, possibly different library versions. Its outputs are in colab/colab_outputs.json (printed
text in colab/colab_printed.txt).

The template's parameters, errors, chi2_red and p replace ours in a copy of the results; rho_b, v_f,
eta and N_sigma are recomputed from them; both copies go through the same macros() and
write_ball_table(), and the printed strings are compared.
"""
import copy
import json
import sys
import tempfile
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))  # lab root, for labtools
from labtools.colab import compare_macros
import analysis as A

HERE = Path(__file__).resolve().parent
COLAB = json.loads((HERE.parent / "colab" / "colab_outputs.json").read_text())


def put(fit, c):
    fit["params"] = [c["a0"][0], c["a1"][0]]
    fit["errors"] = [c["a0"][1], c["a1"][1]]
    fit["chi2_red"], fit["p"] = c["chi2_red"], c["p"]


def main():
    ours = json.loads((HERE / "results.json").read_text())
    for key in ("groups", "balls"):                       # json turned the int keys into strings
        ours[key] = {int(k): v for k, v in ours[key].items()}
    ours["part_a"]["categories"] = {int(k): v for k, v in ours["part_a"]["categories"].items()}
    theirs = copy.deepcopy(ours)
    worst = 0.0

    def track(o, t):
        nonlocal worst
        for k in ("params", "errors"):
            for a, b in zip(o[k], t[k]):
                worst = max(worst, abs(a - b) / abs(b))

    put(theirs["density_fit"], COLAB["0"]); track(ours["density_fit"], theirs["density_fit"])
    for n in range(1, 7):
        b = theirs["balls"][n]
        put(b["fit"], COLAB[str(n)]); track(ours["balls"][n]["fit"], b["fit"])
        b["vf"], b["dvf"] = -b["fit"]["params"][1], b["fit"]["errors"][1]
    v = theirs["viscosity_fit"]
    put(v, COLAB["7"]); track(ours["viscosity_fit"], v)
    put(theirs["check_fit"], COLAB["8"]); track(ours["check_fit"], theirs["check_fit"])

    # derived values, from the template's numbers (same formulas as analysis.py)
    rho_b, drho_b = theirs["density_fit"]["params"][1], theirs["density_fit"]["errors"][1]
    rho_l, drho_l = theirs["rho_l"], theirs["drho_l"]
    a1, da1 = v["params"][1], v["errors"][1]
    v["y"] = [theirs["balls"][n]["vf"] for n in range(1, 7)]
    v["dy"] = [theirs["balls"][n]["dvf"] for n in range(1, 7)]
    v["eta"] = 2 * A.G * (rho_b - rho_l) / (9 * a1)
    v["deta"] = v["eta"] * np.sqrt((da1 / a1) ** 2 + (drho_b**2 + drho_l**2) / (rho_b - rho_l) ** 2 + (A.DG / A.G) ** 2)
    v["n_sigma"] = abs(v["eta"] - v["eta_th"]) / np.hypot(v["deta"], v["deta_th"])

    m_ours, m_theirs = A.macros(ours), A.macros(theirs)
    keys = sorted(m_ours)
    bad = compare_macros(m_ours, m_theirs, keys)
    with tempfile.TemporaryDirectory() as d:
        A.write_ball_table(ours["balls"], Path(d) / "o.tex")
        A.write_ball_table(theirs["balls"], Path(d) / "t.tex")
        rows_o = (Path(d) / "o.tex").read_text().splitlines()[1:]
        rows_t = (Path(d) / "t.tex").read_text().splitlines()[1:]
    bad_rows = [i + 1 for i, (a, b) in enumerate(zip(rows_o, rows_t)) if a != b]
    for k in bad:
        print(f"MISMATCH {k}: ours {m_ours[k]}  template {m_theirs[k]}")
    for i in bad_rows:
        print(f"MISMATCH table 2, ball {i}:\n  ours     {rows_o[i - 1].strip()}\n  template {rows_t[i - 1].strip()}")
    print(f"{len(keys) - len(bad)}/{len(keys)} report values and {6 - len(bad_rows)}/6 rows of table 2 match the "
          f"course template; largest relative difference in a fit parameter or error: {worst:.1e}")
    sys.exit(1 if bad or bad_rows else 0)


if __name__ == "__main__":
    main()
