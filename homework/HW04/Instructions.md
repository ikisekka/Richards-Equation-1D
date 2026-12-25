# HW 4 • Pulse scheduling

HYD 110 • UC Davis • 2–3 h

Compare the timing and depth of wetting and discuss lateral spreading.

## Getting started

Open the extracted project folder in your terminal. Use the folder containing
`run_model.py`. Run HW 0 first to install the required packages.
Review the problem and check the supplied inputs before running.

- [Pulses_1.xlsx](Pulses_1.xlsx)
- [Pulses_2.xlsx](Pulses_2.xlsx)
- [Pulses_4.xlsx](Pulses_4.xlsx)

From the project folder, run `python run_model.py --run-homework 4`.
Each workbook produces a separate folder under `Results/HW04/` inside
a new timestamped run. Open summary.csv for final values. Each case includes
a copy of its input, Results.xlsx, balance.txt, graphs and CSV files.

To run just one case, use `python run_model.py --run-homework 4 --case Pulses_1`.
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

## HW 4 — Continuous versus pulse irrigation

Use sandy loam at initial head −2 m with 0.4 m roots for 72 h. Apply
5 mm/h in each treatment. Compare one 8 h event, two 4 h events starting
at hours 0 and 12, and four 2 h events starting at hours 0, 6, 12 and 18.

1. Verify each schedule supplies 40 mm. Compare profiles at 24, 48 and 72 h
   and depth–time contours on a common scale. Find maximum wetting depths.
2. Calculate storage gain and retention = 100 × root storage gain / irrigation
   at each time. Which strategy minimizes net loss below the root zone?
3. Explain whether pulsing improved retention and why. Discuss how lateral
   spreading around drip emitters limits a one-dimensional interpretation.

4. **Influence of redistribution time**

   The continuous, two-pulse and four-pulse irrigation
   treatments terminate at different simulation times.

   a. Determine the elapsed redistribution period for
      each treatment at simulation hour 72.

   b. Calculate root-zone water retention for each
      treatment exactly 48 hours after its final
      irrigation event. Use management.csv to obtain
      the corresponding root-zone storage values.

   c. Compare these results with the retention values
      calculated at simulation hour 72.

   d. Does your conclusion regarding the effectiveness
      of pulse irrigation change when equal redistribution
      periods are considered? Explain your answer using
      soil water flow principles.

**Workbook focus**

Inspect the event rows in A5:D8. Verify total depth before comparing pulses.
