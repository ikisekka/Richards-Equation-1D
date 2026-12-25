# HW 6 • Conservation

HYD 110 • UC Davis • 2–3 h

Separate the root-zone residual from the independent profile balance check.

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

From the project folder, run `python run_model.py --run-homework 6`.
Each workbook produces a separate folder under `Results/HW06/` inside
a new timestamped run. Open summary.csv for final values. Each case includes
a copy of its input, Results.xlsx, balance.txt, graphs and CSV files.

To run just one case, use `python run_model.py --run-homework 6 --case T1_Feddes`.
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

## HW 6 — Root-zone water balance and irrigation performance

Use the six supplied HW 6 workbooks or reuse the HW 5 runs. T1–T3 replace
100% of demand and T4–T6 replace 50% over 30 days. The root boundary is 0.6 m and the profile ends
at 1 m. Positive net flux is downward.

1. Calculate initial and final root storage using S = 1000 Σ θi Δzi with
   rooted thickness in metres. Use the day 0 and day 30 profiles.
2. Tabulate irrigation, potential and actual ET, transpiration, evaporation,
   initial and final S, ΔS, net drainage below roots and bottom drainage
   in mm for all treatments. Check ET against its two components.
3. Check I + P − ETa − Droot = ΔS. Explain why net root drainage inferred
   from this equation cannot independently verify conservation. Check
   the whole profile separately using integrated bottom flux.
4. Calculate apparent efficiency = 100 × (ΔS + ETa) / I. How could it
   exceed 100%? Explain negative net root drainage and why drainage at the
   two depths can differ. Distinguish irrigation savings from reductions
   in consumptive water use in California.
5. Agricultural water conservation and groundwater
   sustainability in California

   A grower reduces seasonal applied irrigation
   from 500 mm to 420 mm following an irrigation
   management improvement. Actual seasonal
   evapotranspiration decreases from 450 mm
   to 430 mm.

   Assume the irrigated area is 100 hectares
   and seasonal precipitation is unchanged.

   a. Calculate the reduction in applied irrigation
      in millimetres and cubic metres.

   b. Calculate the reduction in consumptive water
      use associated with evapotranspiration in
      millimetres and cubic metres.

   c. Identify water balance components that could
      explain the difference between these two
      reductions.

   d. Explain why a reduction in groundwater pumping
      does not necessarily produce an equivalent
      improvement in groundwater storage.

   e. Discuss the implications of these findings
      for agricultural water management under SGMA.


**Workbook focus**

Reuse HW 5 results or run these independent copies. Use Profiles and management.csv to audit storage.
