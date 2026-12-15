# HYD 110 — Irrigation Systems and Water Management | UC Davis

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

## HW 0 — Installation and orientation (ungraded)

Download and extract the full project. Open a terminal in the directory
containing run_model.py. Use Python 3.10 or newer.

    python -m pip install -r requirements.txt
    python run_model.py --run-homework 0

On Windows you can use py instead of python. On macOS try python3.
The starter uses rainfall only. Open Results/HW00, the newest run, then
Orientation. Inspect Results.xlsx, moisture.png and balance.txt. Check
that rain equals the applied rate times duration and that the absolute
profile balance error stays below 0.001 mm. Run again and confirm that
the earlier run still exists. No graded submission is required.

**Workbook focus**

Inspect the rainfall row and find the four sheets of Results.xlsx.

## HW 1 — Infiltration and redistribution

Use loam at initial head −1 m. Irrigate at 5 mm/h for 6 h. Request profiles
at 0, 1, 3, 6, 12, 24 and 48 h.

1. Calculate applied depth and plot water content against depth at each time.
2. Plot moisture against time and depth. Estimate the front depth at hour 6.
   Report when it first reaches 10, 20 and 30 cm, or indicate if unreached.
   Explain how grid spacing and sampling frequency affect these estimates.
3. Compare wetting and drying rates near the three depths. Why can the front
   keep advancing after irrigation stops? Explain the roles of gravity and
   matric pressure gradients during infiltration and redistribution.

Optional extension: repeat with 25, 50, 100 and 200 cells. Compare wetting
depth, drainage, balance error and runtime. Recommend a grid resolution.

**Workbook focus**

Review Simulation Settings B8 onward. For the optional grid test vary B6.

## HW 2 — Soil texture and available water

Test all three soils at initial head −1 m. Apply 2 mm/h for 15 h. Simulate
72 h and save profiles at 0, 15, 24, 48 and 72 h.

1. Compare initial moisture and storage. Why can equal head give different
   storage? Plot profiles and compare maximum front depth and bottom drainage.
2. Explain the effects of pore size and conductivity. Recommend an irrigation
   strategy for each soil.
3. Calculate field capacity and wilting point at 33 and 1500 kPa suction.
   Use h = −suction/9.80665, m = 1 − 1/n and the retention equation
   θ = θr + (θs − θr)[1 + (α|h|)^n]^(-m).
4. Compute TAW = 1000(θFC − θWP)Zr in mm with Zr in metres and RAW = 0.5 TAW.
   Starting at field capacity with equal crop demand, which soil would need
   irrigation first? State assumptions. Repeat for sandy loam at 10 kPa
   field capacity and explain how the estimate changes.

**Workbook focus**

Compare Soil Properties B5–B9. Duplicate Sandy_loam.xlsx as Sandy_10.xlsx and set B11 to 10 for the sensitivity test.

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

**Workbook focus**

Inspect the event rows in A5:D8. Verify total depth before comparing pulses.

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

## HW 6 — Root-zone water balance and irrigation performance

Use T1–T6 from Problem 5. The root boundary is 0.6 m and the profile ends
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

**Workbook focus**

Reuse HW 5 results or run these independent copies. Use Profiles and management.csv to audit storage.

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

**Workbook focus**

Replace Starter.xlsx with three copies named A.xlsx, B.xlsx and C.xlsx. Design the events in A5:D34. Delete unused event values. Keep a backup outside this folder.

## HW 8 — Comparing root water uptake models

Use the daily treatments T1 and T4 from Problem 5. Run each with Uniform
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

**Workbook focus**

Compare Crop and Evapotranspiration B6 and B10:B18 at matched irrigation depths.
