# Friction and energy lab report — todos

Rules: [../report-rules.md](../report-rules.md) (general) + [report-rules.md](report-rules.md) (this experiment).
Lab done 2026-11-30. Deadline: not checked yet (viscosity's was two weeks after the lab → would be 2026-12-14; confirm on Moodle, todo 3a).

## Setup
- [x] 0. Folder scaffolded from ../_template/ (2026-11-30). Experiment name and date set in report/details.example.tex. `DATA` in the Makefile is empty until todo 6; `FORMULA_LIMIT` empty until todo 3a (set to 15 on 2026-12-06)
- [x] 1. Staff files copied from ~/Downloads (2026-11-30; originals left there): `חיכוך ואנרגיה רקע תאורטי.pdf` (416,907 B, 4 pp.), `חיכוך ואנרגיה תדריך 311225.pdf` (1,562,287 B, 14 pp.), `חיכוך ואנרגיה פורמט רקע תיאורטי.docx` (16,421 B; saved as `theory-background-format.docx`, as in the other experiments). Letters: T = theory PDF, B = briefing, F = format docx
- [x] 2. Staff files read (2026-11-30)
  - Goals (B p.1): (1) measure the dynamic friction coefficient and neglect the friction work relative to the total energy; (2) test energy conservation and estimate g; (3) measure the dynamic friction coefficient with a friction sled
  - F = the theory section to copy: (1) E_k = ½mv², (2) E_p = mgh, with g = 9.81 ± 0.10 m/s² in the text, (3) f_max = μ_s·N, (4) f = μ_k·N, unnumbered W = ∫F·dr, (5) W = F·Δx. F's cover is an old template (סמסטר ב' תשס"ב): we use our own cover
  - Equipment (B p.1): 13 items. Three pulleys, each I = 1.8·10⁻⁶ kg·m²
  - Part 0 (B pp.2–3): level the track; measure the picket-fence spacing ("the most accurate way", with its error); two gates, measure the distance between them, push the cart, Capstone linear fit per gate → speed + error; 4 repetitions. Work–energy → μ per run; expected mean μ of order 10⁻³ (B p.3, 0.3)
  - Part 1 (B pp.3–6): one gate; hanging mass on the tower, pulleys, cart. Masses of cart and of hanger + weights. Height = pull-back distance from the zero point (string taut, weight on the table). ≥ 8 heights × 6 passes each. Velocity error per height: mean of the 6, indirect error from the 6 fit errors, resolution, statistical? (1.4.1). Fits: linear h vs v², plus ONE of parabolic h vs v or linear E_p vs E_k "per the instructor" (1.4.3). g from each fit using the masses, compared with 9.81 ± 0.10 m/s² (1.4.5). Write the parametric expression for g and for its error per fit (1.4.7). Compare the two fits (1.4.8)
  - Part 2 (B p.6): friction sled + at least one weight on it; mass of sled + weights; sonar (cart mode, 50 Hz, zeroed per appendix ה); push the cart toward the sonar, mark the parabolic points, export. "How many measurements?" is left to us. B gives NO analysis instructions for part 2
  - Prep questions: T pp.2–4, B pp.2–3 (0.1.1–0.1.3, 1.1.1–1.1.3). Not yet known whether any of them belong in the report
- [ ] 3. Open questions — for the user, or for the instructor in the lab today
  - [ ] 3a. Moodle: page limit 10, formula limit 15 (user, 2026-12-06; Makefile FORMULA_LIMIT = 15). Deadline still unknown
  - [x] 3b. Part 1 second fit = linear U_g vs E_k, expected slope 1 (lab notes, 5a; B 1.4.3 leaves the choice to the instructor, so no conflict). Which g goes into U_g is still open → 5a Q5
  - [x] 3c. (2026-12-06) Lab notes: the pulleys' moment of inertia is raised only in the discussion, to explain a mismatch in the first fit; not in the model. No conflict with B. Old question: Pulleys in the energy balance? B lists I but no pulley radius; T prep question 2 asks for the energy of a rotating body. Including ½·3I·(v/r)² needs the pulley radius, measured today. This is Claude's reasoning, not B's — ask the instructor whether the model includes the pulleys
  - [x] 3d. Part 2 (2026-12-06, lab notes + user): 3 sonar runs; parabolic fit per run → a; μ = (M/M₀ + 1)·a/g with M = cart, M₀ = sled (+ weights?); mean of the 3. One fit in the body, two in an appendix (user: "sounds right"). B gives no N or analysis, so no conflict. Sled material and what the sled mass includes: todo 6a
  - [ ] 3e. Cover details. Known 2026-12-06: instructor = שחף רותם; the user did this experiment ALONE (no partner) → the cover needs one student, not two (cover.tex change, at todo 7). Still missing: group/sub-group/station, submission date
- [x] 4. (superseded 2026-12-06: the lab is over, the data is friction.xlsx, todo 6) Lab-day record list (from B)
  - Part 0: level checked; picket spacing: how it was measured, the reading(s), ruler resolution; distance between the gates + resolution; 4 runs × 2 speeds with their Capstone fit errors
  - Part 1: cart mass; hanger + weights mass (scale resolution); zero-point reading on the track ruler; per height (≥ 8): pulled-back position reading, 6 speeds + fit errors; pulley radius if 3c says so
  - Part 2: sled material; sled + weights mass; sonar sample rate; number of runs; exported CSV per run; which points were marked as parabolic
  - All parts: Capstone exports (or screenshots of the fit tables); photos of the setup for the system figure
- [x] 5. Scaffold committed and pushed on main (14ecdff, 2026-11-30)
- [x] 5a. (Q1–Q8 closed 2026-12-06) Lab notes `~/Downloads/ניסוי חיכוך ואנרגיה.pdf` (Google Docs, 4 pp.), given by the user 2026-12-06. Written by a member of the user's lab group (not a partner: the user worked alone); שחף רותם, named at the top, is the instructor. Status (user, 2026-12-06): usable where it does not contradict the staff files; where it does, the point becomes a question to שחף (instructor-questions.md), not a choice made from the notes. Answers:
  - [x] Q1. Group member's notes; שחף = instructor (see above). Correction 2026-12-06: the notes' numbers do NOT match the user's Excel (todo 6a), so they are not used; the data is friction.xlsx
  - [x] Q2. Two different carts: part ב (energy) cart 519.8 g (res 0.01 g); part ג (sled) cart 499.409 g (res 0.001 g)
  - [x] Q3. 12 black–transparent couples over 12 cm → L_mark = 1 cm. Notes' error: ΔL_mark = √2·δ/(√12·N) = √2·0.1/(√12·12) ≈ 0.0034 cm (two ruler readings, δ = 0.1 cm)
  - [x] Q4. User: friction is MEASURED in the first part (μ of the cart, B part 0) and NEGLECTED in the energy part. The notes agree: they write mgh = ½(M+m)v² + μMgh, then h = (m/M+1)/(2g(m/M−μ))·v² and note m/M ≫ μ (123.36/519.8 = 0.237 vs μ ≈ 10⁻³). No conflict → no question to שחף
  - [x] Q5. Answered by the user 2026-12-06 from שחף's explicit instruction in the lab: U_g uses the g from the experiment (fit 1), not the literature value; the experimental g is compared with the literature value by Nσ. Draft question to שחף withdrawn (instructor-questions.md). Fact found on the way (Claude, synthetic data with labtools.odr_fit, 3 data sets): with g from fit 1 the U_g–E_k slope comes out 1 whatever the data — exactly 1 when ΔU = mgΔh, 0.9987–1.0003 when Δg is included (vs slope errors 0.009–0.016). User 2026-12-06: ask שחף when we get to it → todo 8a
  - [x] Q6. 1 fit in the body + 2 in an appendix (user). Sled material / weights: from the Excel
  - [x] Q7. Raw data: `friction.xlsx` (16,648 B) in this folder, 2026-12-06 → todo 6
  - [x] Q8. Instructor = שחף רותם → 3e
  - Instructor question for the report ("שאלת מדריך" in the notes): does the flag-spacing parameter affect the velocity error, and how? → answered in the report like heat-conduction's (todo 10 or a section of its own, to be decided)

## Notes for the discussion (picked up at todo 10)
- [ ] D1. The cart is magnetic (user, 2026-12-06): the electronic scale may have been affected, so the cart masses may carry an error beyond the scale's resolution. Which results this reaches: g (energy part, via M) and μ (sled part, via M/M₀)

## Writing the report (each step waits for the user's go)
- [x] 6. (2026-12-06) `friction.xlsx` (16,648 B, from the user) in this folder; `DATA` in the Makefile and `XLSX` in analysis/analysis.py set. `make FORMULA_LIMIT=99` reruns analysis.py when the xlsx changes and builds (nothing reads the data yet). Layout:
  - Sheet "parts a,b": A2 picket fence 120 mm over 12 fences, ruler res 1 mm. Gates at 50 and 170 cm (res 1 cm) → 120 cm apart. Rows 12–15: 4 runs × (gate 1 v, fit error, res 0.0001; gate 2 v, error, res) in m/s. Rows 22–25: hanger mass 4 readings (123.25, 122.93, 123.28, 123.23 g; res 0.01). Rows 29–32: cart 4 readings (529.36 ×3, 529.35 g). E35: zero location 79.6 cm. Rows 37–91: 8 blocks of 6 (location cm, "resolution (mm)" 3, v, error, res 0.0001) at 75, 70, 65, 60, 55, 50, 45, 67 cm → h = 4.6 … 34.6 cm (67 measured last). A95 part-c cart 500.931 g, A96 "draggy mass" 95.465 g
  - Sheet "part c": 3 sonar runs, time (s) + position (m), 0.05 s steps (20 Hz, not B's 50 Hz), positions to 0.01 m; full recordings (rest–motion–rest), so a fit region must be chosen per run. Run 1 has a glitch at t = 0.05 s (0.83 m among 1.38–1.42), outside the motion
  - Quick look, not analysis: part-a μ per run = (v₁² − v₂²)/(2gL) with L = 1.20 m: 0.0073, 0.0077, 0.0077, 0.0076 — about 7× B's "order of 10⁻³" (B p.3 0.3 says then check the calculation, the string on the pulleys and the fence setting). User 2026-12-06: שחף approved these values in the lab
- [x] 6a. (all answered 2026-12-06) Questions from the Excel (2026-12-06), for the user:
  - [x] (user 2026-12-06: "Excel is mine" — the Excel is the user's data, the notes' numbers are not used) Every measured number differs from the lab notes (gates 120 vs 80 cm, hanger 123.17 vs 123.36 g, cart 529.36 vs 519.8 g, zero 79.6 vs 84 cm, 5 vs 4 cm steps, part-c cart 500.931 vs 499.409 g, sled 95.465 vs 85.83 g). So the notes' numbers are another station's, and the Excel is the user's? report-rules §3 masses taken from the Excel
  - [x] Height "resolution (mm) 3" (user 2026-12-06): the cart was released by hand and could not be held steady to 1 mm; 3 mm is the user's estimate of the hand's resolution, ruler included. It is the user's own estimate, not a booklet value → the report must say so and why. Zero reading 79.6 cm: same 3 mm (user, 2026-12-06)
  - [x] Part c scale resolution = the last decimal shown (user rule: read the resolution off the number of decimals) → 0.001 g for 500.931 and 95.465 g. No weights on the sled: just the cart and the sled (user) — B p.6 2.1.1 says to add at least one weight, so the procedure says what was actually done. Sled material: unknown and not in B (user, 2026-12-06) → the report does not name it
  - [x] 20 Hz vs B's 50 Hz: שחף operated the sonar → question to him (instructor-questions.md, draft 2, not sent)
- [ ] 7. DRAFT 2026-12-06 in report/main.tex, for the user's review: goals (blue, falsifiable, viscosity style), theory = F verbatim (black, (1)–(5), F's typos and its Δx kept), system description, equipment list (14 items with resolutions), TikZ schematic (fig:system, two panels: parts א/ב and part ג), stages per part (all blue). Cover: one student (details.example.tex StudentTwo* empty); report/details.tex (gitignored) copied from viscosity's with instructor שחף רותם, date 30.11.2026. Built with `make FORMULA_LIMIT=99`: lint 0 problems, 5 pages (cover + body pp.1–3 + empty sections), no overfull lines. Waiting on the user:
  - [ ] 7a. Red in the PDF: same cart in parts א and ב? / fence ruler: separate ruler or the track's? / why 4 mass readings? / where the gate stood in part ב / why 5 cm steps and the extra 67 cm at the end / source of N = 3 in part ג
  - [ ] 7b. Written from B only, confirm it was done so: track levelled with the level / fence measured on the top row of stripes / in part א the cart ran free (string and hanger not attached — B 0.3 mentions the string, so unclear) / part ג cart pushed toward the sonar and released
  - [ ] 7c. Claude's reasons, confirm or replace: gates far apart (120 cm) → larger speed difference / measuring 12 spacings cuts the spacing error 12×
  - [ ] 7d. Cover (details.tex): group 01, sub-group D, station empty, part empty carried over from viscosity — still right? Submission date (3a)
- [ ] 8. Analysis plan
  - [ ] 8a. Before writing the U_g–E_k fit into the plan: ask שחף about the slope coming out 1 by construction when U_g uses g from fit 1 (5a Q5). Draft the question in instructor-questions.md; the user sends it
- [ ] 9. Results
- [ ] 10. Discussion
- [ ] 11. Checklist pass (../checklist.pdf), cover dates, `make FINAL=1`, submit
