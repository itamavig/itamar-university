# Friction and energy report — experiment-specific rules

General rules for every report: [../report-rules.md](../report-rules.md); the source letters G, C, D, E, M are defined there. This file only adds what is specific to this experiment: don't copy a general rule here. Where this experiment needs a different rule, name the root rule it overrides and who decided.

Sources (staff, Moodle — copied from ~/Downloads 2026-11-30):
- T = [חיכוך ואנרגיה רקע תאורטי.pdf](חיכוך%20ואנרגיה%20רקע%20תאורטי.pdf) — staff theory background (תשע"ד, 4 pp.)
- B = [חיכוך ואנרגיה תדריך 311225.pdf](חיכוך%20ואנרגיה%20תדריך%20311225.pdf) — briefing (dated 31/12/2025, 14 pp.)
- F = [theory-background-format.docx](theory-background-format.docx) — theory section to copy into the report (formulas (1)–(5))
- Raw data: [friction.xlsx](friction.xlsx) (from the user 2026-12-06). Layout: todos.md, todo 6.

## 1. Limits
- (Moodle, via the user 2026-12-06) At most 10 pages, cover and appendices excluded (root rules 1.1). At most 15 numbered formulas, theory formulas excluded (root rules 3.1).

## 2. Sources besides the staff files (user, 2026-12-06)
- Lab notes `ניסוי חיכוך ואנרגיה.pdf` (in ~/Downloads, not copied here): written by a member of the user's lab group, from the instructor שחף רותם's explanations. Usable where they don't contradict T/B/F. Where they do, the point is a question to שחף (instructor-questions.md), not something decided from the notes.
- The user did this experiment alone: one student on the cover.

## 2a. Instructor rulings (שחף, in the lab, as reported by the user 2026-12-06)
- U_g in the U_g–E_k fit uses g from the experiment (fit 1, h vs v²), not the literature value. The experimental g is compared with the literature value (9.81 ± 0.10 m/s², B p.5) by Nσ.
- Cart friction coefficient μ ≈ 0.0075 (about 7× B's "order of 10⁻³", B p.3 0.3): approved by שחף in the lab (user, 2026-12-06).
- Part ג: 3 sonar runs, decided by שחף (B p.6 gives no number; user, 2026-12-06).
- Part ב gate position: שחף said in the lab it doesn't matter. Zero set a bit before the gate so the hanger lands before the fence reaches it. The position was not recorded (user, 2026-12-06): the report says so.

## 2b. The instructor's board (שחף, in the lab; 11 photos from the user 2026-12-07, transcribed here, not stored: they show people)
- Overview: part א measure μ of the cart (μ of order 10⁻³), part ב confirm energy conservation, part ג measure μ of the sled. Part א measurements: L_mark, distance between the gates L, speeds v_A, v_B × 4.
- Part א: W_fric = L·Mgμ, E_k,A = ½Mv_A², E_k,B = ½Mv_B² → μ_i = (v_A,i² − v_B,i²)/(2gL), i = 1…4. μ_tot = ¼Σμ_i. Δμ_tot = √((Δμ_tot^stat)² + (Δμ_tot^inst)²), with Δμ_tot^inst = Δ(¼Σμ_i) = ¼√(ΣΔμ_i²) (indirect error of the mean).
- Part ב: U_g = mgh, F_fric = μN = μMg, W_fric = F_fric·L = μMgh, E_k = ½Mv² + ½mv² (the full balance; friction is then neglected, §3). Per height, N = 6: v_tot = (1/N)Σv_i, Δv_tot^inst = (1/6)√(ΣΔv_i²), Δv_tot = √((Δv_tot^stat)² + (Δv_tot^inst)²). Fit: h (y) against v² (x). No resolution term on the board (B 1.4.1 asks about it: open, todos 8b).
- Part ג: x(t) is flat, then a parabola down to its lowest point (the stop), then flat; the fit is the parabolic part. F_fric = μM₀g, F = (M + M₀)a → μ = (M/M₀ + 1)·a/g. Written under the μ box: a_tot = Σa_i/3 (re-checked zoomed, 2026-12-07). The board has no μ_tot: "μ is computed from a_tot" is Claude's reading, and the user remembers the μ values being averaged instead (2026-12-07). Since μ is linear in a with the same M, M₀, g for every run, both give the same mean value (Claude's arithmetic).
- Instructor question: explain whether and how the "flag spacing" parameter affects the error in the velocity measurement.

## 3. User decisions (2026-12-06)
- First part (B part 0): the cart's friction coefficient is measured. Energy part (B part 1): friction work is neglected (m/M = 123.17/529.36 ≈ 0.23 ≫ μ).
- Two carts (user). Masses from friction.xlsx: energy part 529.36 g (4 readings), sled part 500.931 g; sled 95.465 g. The lab notes' numbers (519.8 / 499.409 / 85.83 g, 80 cm, 84 cm …) are not this data: the Excel is the user's (user, 2026-12-06). Never take a number from the notes.
- Picket-fence spacing L_mark = 1 cm: 12 black–transparent couples over 12 cm.
- Sled part: one parabolic fit in the body, the other two in an appendix.
- Height error: 3 mm on both the zero reading (79.6 cm) and each release position, the user's estimate for a hand-held release (ruler res 1 mm). The report states it as the user's estimate, with the reason.
- Mass resolution = the last decimal shown in the Excel (part ב 0.01 g, part ג 0.001 g).
- Part ג: cart + sled only, no weights on the sled (B 2.1.1 asks for at least one). Sled material unknown: not named in the report.
- Part א: no string, cart pushed by hand (B 0.3's string remark is a troubleshooting hint). Same cart in parts א and ב. Fence measured with a separate ruler, res 1 mm (user, 2026-12-06).
- Part ג was done on a different track from parts א and ב (user, 2026-12-06), not on the same track with the tower moved aside (B p.6). Its length, material and ruler are not known and not needed: the sonar gives the positions.
- No stopper: B lists one, the user did not use it (the user's choice, 2026-12-06). Not in the equipment list or the schematic.
- ~~g: the experimental g from fit 1 is used everywhere g appears (μ in parts א and ג, U_g in fit 2). The literature value 9.81 ± 0.10 m/s² appears only in the Nσ comparison (user, 2026-12-06; extends שחף's U_g ruling, §2a).~~ SUPERSEDED 2026-12-12: literature g (9.81 ± 0.10) in part א (שחף, draft 4 answer 3) and in U_g of fit 2 (שחף, draft 5 answer 3); fit 1's g in part ג only (user, 2026-12-10).
- Errors (user, 2026-12-12, after שחף's draft 5 answer 2): every point's error carries every quantity in its formula, shared ones included (Δd in every corrected speed, Δg and ΔL in every μ_i, Δm, ΔM, Δg in every fit 2 point). Nothing is left out, whatever it does to χ²_red and p. A term left out only for a stated reason under its formula (rule 4.4.6), e.g. d_C has no error (typed-in value).
- Part ג time error: the last decimal shown, 0.01 s, by D(28) (user, 2026-12-06).
- Part ב speed error per height: stat + inst (board, §2b) and the display resolution 0.0001 m/s by D(28), combined by D(35) (user, 2026-12-07: B 1.4.1 asks for the resolution).
- Part ג push: a run of leading samples, from the first, each more than 3 errors from the fit line (G's outlier threshold) is attributed to the push, removed, and the fit redone; corrected fit in Results, original in an appendix. Otherwise the full window is the result (user, 2026-12-07; replaces the shifted-start fits of the same day). No cap at 2 samples: the removal is physical (a force acts during the push, like the rest samples cut at the window edges), not a statistical outlier, so G's 2-point limit does not apply; the text says so (user, 2026-12-07). An exception to the booklet-only rule (root rules / memory), approved for this reason. The criterion for which start to keep: decided when the part ג plan is written.
- Part ב velocity error: written and numbered (eq:dv, (35) with the three sources), so the paragraph listing the sources ends in a formula. The mass error stays in words (plain (28)+(34)+(35)). Lint's booklet check is suppressed on that line (user, 2026-12-07, "velocity only"; root rule 3.9).
- The 3 mm height error is written as "הערכה של הנסיין" (user, 2026-12-07).
- "תאוצה", never "תאוטה": in part ג the acceleration on the sonar axis is positive (a = 2a₂ > 0) while the velocity is negative, so the text states the sign instead of using a word for slowing down (user, 2026-12-07).
- Part ג masses: each weighed 4 times (user, 2026-12-07), the readings differed by at most 1 in the last digit (1 mg), only one reading recorded (user, 2026-12-07, correcting "±10 µg"). The report says the readings were identical (user's choice, 2026-12-07, "Identical anyway", after Claude pointed out the ±1 mg). The error is the resolution by (28), no statistical error.
- 4 weighings per mass (parts ב, ג): no reason, carried over from an earlier experiment. The procedure says the number was chosen arbitrarily (user, 2026-12-07, to pre-empt a deduction for an unexplained N). Sufficiency is shown in the discussion (todos D4).
- Uniform μ along the track is stated as a premise twice: in part ג (constant friction force → constant acceleration → parabola) and in part א (μ over the 120 cm between the gates stands for the part ב stretch). The user (2026-12-07): without it, the long 120 cm range is moot for part ב.
- Push threshold 3σ, reason in the text: a sample less than 3 errors from the fit line can't be told apart from a constant-acceleration sample (the same 3 that makes two values agree, Nσ ≤ 3) (user, 2026-12-07). Uniform μ is stated actively ("יונח"), not as "בהנחה ש" (user, 2026-12-07).
- Gate positions (part א): read at the gate's centre, since the beam's place inside the ~2 cm gate width can't be seen. Error = resolution error by D(28) with res = the gate width, 2 cm (≈ 0.58 cm), uniform distribution assumed. Not the 1 cm half-width recorded in the Excel, and not the 1 mm ruler resolution: the gate width limits the reading (user, 2026-12-08, option A).
