# HW 8 • Model selection

HYD 110 • UC Davis • 3–4 h

Distinguish physiological stress from the Uniform shortfall proxy. Propose field measurements.

## Getting started

Open the extracted project folder in your terminal. Use the folder containing
`run_model.py`. Run HW 0 first to install the required packages.
Review the problem and check the supplied inputs before running.

- [T1_FAO-56.xlsx](T1_FAO-56.xlsx)
- [T1_Feddes.xlsx](T1_Feddes.xlsx)
- [T1_Uniform.xlsx](T1_Uniform.xlsx)
- [T4_FAO-56.xlsx](T4_FAO-56.xlsx)
- [T4_Feddes.xlsx](T4_Feddes.xlsx)
- [T4_Uniform.xlsx](T4_Uniform.xlsx)

From the project folder, run `python run_model.py --run-homework 8`.
Each workbook produces a separate folder under `Results/HW08/` inside
a new timestamped run. Open summary.csv for final values. Each case includes
a copy of its input, Results.xlsx, balance.txt, graphs and CSV files.

To run just one case, use `python run_model.py --run-homework 8 --case T1_FAO-56`.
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

## HW 8 — Comparing root water uptake models

Use the supplied 30-day loam cases. T1 applies 6.3 mm/day and T4 applies
3.15 mm/day at 6 mm/h. ET₀ is 6 mm/day and initial head is −1.5 m.
Run each with Uniform
(Kc = 1.05), FAO-56 (p = 0.5) and Feddes (supplied heads and exponent 0).
Use Kcb = 0.90 and Ke = 0.15 for both dual-coefficient methods.

1. Describe each uptake equation and its physical assumptions. Contrast
   root-zone depletion with local pressure head as a measure of stress.
2. Plot cumulative actual ET, average root-zone moisture and depth–time
   moisture contours. Compare models at each irrigation level.
3. Compute 100 × (ET_FAO56 − ET_Feddes) / ET_Feddes for each treatment.
   Explain why Uniform cannot separate evaporation from transpiration.
4. Compare first stress day and stress hours. A step counts when uptake
   falls at least 1% below positive demand. Uniform measures combined ET
   shortfall. Could wet conditions trigger Feddes stress? Use your plots.
5. Recommend a method for routine scheduling, deficit irrigation research,
   waterlogging studies and preliminary design. Justify each choice.
6. Can simulations alone establish accuracy? Propose field measurements
   that would distinguish the models and explain how you would use them.

7. Critical evaluation of simulated crop water stress

   a. For each FAO-56 treatment, determine the maximum
      recorded root-zone depletion and compare it
      with the readily available water (RAW).

   b. Determine whether the model reports root water
      uptake reductions during periods when recorded
      root-zone depletion remains below RAW.

   c. Inspect the root water uptake implementation
      or accompanying model documentation. Explain
      how local soil water availability constraints
      could produce this behavior.

   d. For the Feddes treatments, examine the available
      soil water pressure-head profiles. Determine
      whether the recorded pressure heads provide
      evidence of excessively wet or excessively
      dry soil conditions.

   e. Explain why cumulative stress hours alone
      cannot establish the severity of physiological
      crop water stress.

   f. Identify two additional model outputs or field
      measurements that would help distinguish
      the causes of simulated uptake reductions.

**Workbook focus**

Compare Crop and Evapotranspiration B6 and B10:B18 at matched irrigation depths.
