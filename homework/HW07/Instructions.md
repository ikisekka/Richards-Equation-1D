# HW 7 • Design decision

HYD 110 • UC Davis • 4–5 h

Check the operating limit on every day and the total allocation. Attach a one-page grower memo.

## Getting started

Open the extracted project folder in your terminal. Use the folder containing
`run_model.py`. Run HW 0 first to install the required packages.
Review the problem and check the supplied inputs before running.

- [Starter.xlsx](Starter.xlsx)

From the project folder, run `python run_model.py --run-homework 7`.
Each workbook produces a separate folder under `Results/HW07/` inside
a new timestamped run. Open summary.csv for final values. Each case includes
a copy of its input, Results.xlsx, balance.txt, graphs and CSV files.

To run just one case, use `python run_model.py --run-homework 7 --case Starter`.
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

## HW 7 — Irrigation capacity and limited water supply

Design a 30-day schedule for 40 ha of processing tomatoes in the Sacramento
Valley. Use sandy loam, initial head −1.5 m, Feddes defaults, ET₀ = 7 mm/day,
Kcb = 0.95 and Ke = 0.15. Water is applied uniformly over the entire field.
Available flow is 60 L/s for at most 18 h each day. The 30-day allocation
is 60,000 m³. Adapt the weekly starter workbook for three designs. Check the supplied
rate independently and adjust event start times and durations.

1. Compute maximum rate R = 0.36 Q/A in mm/h for Q in L/s and A in ha.
   Calculate daily and monthly crop demand in mm and m³ (1 mm over 1 ha
   equals 10 m³). Determine required operating hours at peak demand.
2. Evaluate hydraulic capacity and water allocation separately. What fraction
   of potential ET can the allocation supply?
3. Develop and simulate three feasible schedules. Demonstrate compliance
   with both limits. Compare actual ET, transpiration, depletion, net root
   drainage, soil evaporation, bottom drainage and hours of stress.
4. Write a one-page recommendation to the grower with numerical evidence,
   operating instructions, tradeoffs and model limitations.

5. Critical evaluation of irrigation design and
   long-term sustainability

   a. Compare the initial and final root-zone soil
      water storage for each of your three proposed
      irrigation schedules.

   b. Calculate the cumulative transpiration deficit
      and remaining plant-available water at the end
      of the 30-day simulation for each schedule.

   c. Determine whether the schedule producing
      the greatest cumulative transpiration also
      maintains the most favorable ending soil
      water conditions.

   d. Assume that the crop requires an additional
      15 days of irrigation beyond the simulation
      period. Discuss how this information might
      influence your recommendation. An additional
      simulation is not required.

   e. Explain how changing the assumed sandy loam
      field capacity from 33 kPa to 10 kPa suction
      could influence your interpretation of soil
      water depletion and irrigation scheduling
      requirements. Refer to your findings from HW 2.

   f. Identify two field measurements that you
      would recommend to the grower to evaluate
      and adjust your proposed irrigation schedule.

   Incorporate the most important findings into
   your one-page grower recommendation.

**Workbook focus**

Replace Starter.xlsx with three copies named A.xlsx, B.xlsx and C.xlsx. Design the events in A5:D34. Delete unused event values. Keep a backup outside this folder.
