# HW 3 • Application intensity

HYD 110 • UC Davis • 2–3 h

Distinguish comparisons at equal elapsed times from comparisons at equal time since shutoff.

## Getting started

Open the extracted project folder in your terminal. Use the folder containing
`run_model.py`. Run HW 0 first to install the required packages.
Review the problem and check the supplied inputs before running.

- [A_rate_2.xlsx](A_rate_2.xlsx)
- [B_rate_5.xlsx](B_rate_5.xlsx)
- [C_rate_10.xlsx](C_rate_10.xlsx)

From the project folder, run `python run_model.py --run-homework 3`.
Each workbook produces a separate folder under `Results/HW03/` inside
a new timestamped run. Open summary.csv for final values. Each case includes
a copy of its input, Results.xlsx, balance.txt, graphs and CSV files.

To run just one case, use `python run_model.py --run-homework 3 --case A_rate_2`.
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

## HW 3 — Sprinkler application rate

Use loam at initial head −1 m for 72 h. Compare 2 mm/h for 20 h, 5 mm/h
for 8 h and 10 mm/h for 4 h.

1. Verify equal applied depths. Plot profiles at shutoff and exactly 24 h
   after each shutoff. Explain differences in distribution and front depth.
2. At 72 h compare storage in the upper 0.6 m, its gain as a percentage of
   applied water, net drainage below roots and drainage below 1 m.
3. Does a higher rate necessarily increase deep percolation? Recommend a rate
   for a shallow-rooted crop. What additional processes would you need to
   assess surface ponding and runoff?

**Workbook focus**

Check rate and duration in Irrigation and Rainfall B5:C5. Compare times relative to shutoff.
