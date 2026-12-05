# Friction and energy lab report — todos

Rules: [../report-rules.md](../report-rules.md) (general) + [report-rules.md](report-rules.md) (this experiment).
Lab done 2026-11-30. Deadline: not checked yet (viscosity's was two weeks after the lab → would be 2026-12-14; confirm on Moodle, todo 3a).

## Setup
- [x] 0. Folder scaffolded from ../_template/ (2026-11-30). Experiment name and date set in report/details.example.tex. `DATA` in the Makefile is empty until todo 6; `FORMULA_LIMIT` empty until todo 3a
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
  - [ ] 3a. Moodle: numbered-formula limit, page limit, deadline
  - [ ] 3b. Part 1 second fit: parabolic h–v or linear E_p–E_k? B leaves it to the instructor (1.4.3)
  - [ ] 3c. Pulleys in the energy balance? B lists I but no pulley radius; T prep question 2 asks for the energy of a rotating body. Including ½·3I·(v/r)² needs the pulley radius, measured today. This is Claude's reasoning, not B's — ask the instructor whether the model includes the pulleys
  - [ ] 3d. Part 2: how many runs, and what analysis (B gives none)? An N from the instructor gets cited in the procedure
  - [ ] 3e. Cover details: instructor's full name, partner, group/sub-group/station → report/details.tex (gitignored)
- [ ] 4. Lab-day record list (from B; what the report will need) — tick in the lab
  - Part 0: level checked; picket spacing: how it was measured, the reading(s), ruler resolution; distance between the gates + resolution; 4 runs × 2 speeds with their Capstone fit errors
  - Part 1: cart mass; hanger + weights mass (scale resolution); zero-point reading on the track ruler; per height (≥ 8): pulled-back position reading, 6 speeds + fit errors; pulley radius if 3c says so
  - Part 2: sled material; sled + weights mass; sonar sample rate; number of runs; exported CSV per run; which points were marked as parabolic
  - All parts: Capstone exports (or screenshots of the fit tables); photos of the setup for the system figure
- [x] 5. Scaffold committed and pushed on main (14ecdff, 2026-11-30)
- [ ] 5a. Student summary `~/Downloads/ניסוי חיכוך ואנרגיה.pdf` (Google Docs, 4 pp., author שחף רותם), given by the user 2026-12-06. NOT a source until the user says which parts are their group's data / the instructor's words (CLAUDE.md: sources = staff files, instructor, user). Questions:
  - [ ] Q1. Whose summary? Are the numbers in it this group's measurements (L_mark 12 cm / 12 teeth, gates 80 cm, hanger 123.36 g, cart 519.8 g, zero 84 cm, 4 cm steps × 8 heights, sled 85.83 g, cart 499.409 g)? Are the "הערות על כתיבת הדו״ח" and the instructor question the instructor's words?
  - [ ] Q2. Two cart masses: 519.8 g (part ב, res 0.01 g) vs 499.409 g (part ג, res 0.001 g). Same cart? Different scale? Does 519.8 include something (fence, holder)?
  - [ ] Q3. 12 cm over 12 teeth → 1 cm: 12 spacings, or 12 teeth (= 11 spacings → 1.09 cm)?
  - [ ] Q4. Part ב model: the summary puts μMgh in the energy balance; B goal 1 says friction work is neglected. Which does the instructor want? (answers part of 3c too: summary says pulleys only in the discussion)
  - [ ] Q5. Second fit (answers 3b?): summary = linear U_g vs E_k, slope 1, U_g computed with g from fit 1. B 1.4.4–1.4.5 = g from EACH fit, compared with 9.81 ± 0.10. Conflict → user decides (C4)
  - [ ] Q6. Part ג: 3 runs, parabolic fit, μ = (M/M₀ + 1)·a/g, one fit in the body and two in an appendix — instructor's instruction? (answers 3d) Which sled material, how many weights on it (85.83 g = sled + weights?)
  - [ ] Q7. Raw data: where are the Excel (parts א, ב) and the sonar CSVs (part ג, "sent to the instructor")? Also the 8 pulled-back position readings → todo 6
  - [ ] Q8. Instructor name and cover details still missing (3e)
  - Instructor question for the report (if Q1 confirms): "does the flag spacing parameter affect the velocity error, and how?"

## Writing the report (each step waits for the user's go)
- [ ] 6. Raw data into this folder; set `DATA` in the Makefile and `XLSX` in analysis/analysis.py
- [ ] 7. Draft goals, theory (copy of F), system, equipment, stages (blue)
- [ ] 8. Analysis plan
- [ ] 9. Results
- [ ] 10. Discussion
- [ ] 11. Checklist pass (../checklist.pdf), cover dates, `make FINAL=1`, submit
