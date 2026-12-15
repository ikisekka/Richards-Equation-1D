# HW 5 • Deficit irrigation

HYD 110 • UC Davis • 3–4 h

Compare six treatments and account for differences in water supply and crop use.

## Getting started

Open the extracted project folder in your terminal. Use the folder containing
`run_model.py`. Run HW 0 first to install the required packages.
Review the problem and check the supplied inputs before running.

- [T1_Feddes.xlsx](T1_Feddes.xlsx)
- [T2_Feddes.xlsx](T2_Feddes.xlsx)
- [T3_Feddes.xlsx](T3_Feddes.xlsx)
- [T4_Feddes.xlsx](T4_Feddes.xlsx)
- [T5_Feddes.xlsx](T5_Feddes.xlsx)
- [T6_Feddes.xlsx](T6_Feddes.xlsx)

From the project folder, run `python run_model.py --run-homework 5`.
Each workbook produces a separate folder under `Results/HW05/` inside
a new timestamped run. Open summary.csv for final values. Each case includes
a copy of its input, Results.xlsx, balance.txt, graphs and CSV files.

To run just one case, use `python run_model.py --run-homework 5 --case T1_Feddes`.
Keep backups outside this folder. All .xlsx files here run by default.

## Submission

Use the [report template](Submission.md). Answer every numbered question,
including subparts, under the corresponding sections. Label each question
number and cite the treatment and file used. Show units and distinguish
measurements from simulation estimates. Total available points are 100.

## HYD 110 — Irrigation Systems and Water Management | UC Davis

Prof. Isaya Kisekka • UC Davis

This teaching model intentionally simplifies vertical soil water flow.
Use the supplied weekly workbooks. Use a 1 m column, 100 cells, free drainage,
zero rainfall and a 0.6 m root zone unless specified. Start irrigation at
hour zero unless given other times. Enter times in hours and include zero
and the final simulation hour. Clear unused events and output times.
Run python run_model.py --run-homework N from the project folder.
Replace N with your week number. Results go to a new Results/HWNN folder
for each run. Use the submission template in homework/HWNN.
Show calculations, label axes and units, and check the water balance.

Soil inputs in order: residual and saturated water fractions, alpha (1/m),
n and saturated conductivity (m/h). Adapted from Carsel and Parrish (1988).

    Sandy loam    0.065   0.410   7.5   1.89   0.0442
    Loam          0.078   0.430   3.6   1.56   0.0104
    Clay loam     0.095   0.410   1.9   1.31   0.0026

For Problems 1–4 set reference ET to zero. Define the wetting front as the
deepest cell center where water content has increased by at least 0.01 m³/m³.
Use management.csv for hourly and event samples and profiles.csv for depth
profiles. For matched contour scales, use the same levels in every panel.
For HW 5, 6 and 8, T1 and T4 are daily, T2 and T5 alternate days, and
T3 and T6 weekly. Use summary.csv for totals and each treatment's
management.csv for cumulative records and stress.csv for daily increments.

## HW 5 — Irrigation frequency and deficit irrigation

Model processing tomatoes on loam for 30 days (720 h). Initial head is
−1.5 m. Use Feddes with the supplied heads, uniform roots, ET₀ = 6 mm/day,
Kcb = 0.90, Ke = 0.15 and management allowable depletion = 0.50.
Irrigate at 6 mm/h. T1–T3 replace 100% of potential ET (189 mm total).
T4–T6 replace 50% (94.5 mm total). Within each group use daily, alternate-day
and weekly irrigation in that order. Apply each interval's allocation at its
start. The last weekly event on day 29 covers two days.

1. Calculate daily potential ET and all event durations. Check the totals.
2. Compare six moisture contours and plot cumulative actual and potential ET.
   Calculate ET deficit = 100 × (1 − actual ET / potential ET).
3. Find the first day each treatment reaches the depletion trigger, if any.
   State your sampling interval. Compare with the first stress day. For
   hourly precision, use individual runs and the irrigation_due flag.
4. Which strategy maximizes transpiration? Explain why halving irrigation
   may reduce ET by less than half. Would storage sustain this strategy for
   a full season? Support your answer with water balance evidence.

**Workbook focus**

Check event times and the last weekly allocation. Leave crop settings fixed.
