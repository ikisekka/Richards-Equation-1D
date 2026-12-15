# One-dimensional Richards equation

Developed by Prof. Isaya Kisekka, UC Davis

> **Teaching disclaimer**
>
> This repository was developed for **HYD 110 – Irrigation Systems and Water Management** at UC Davis. The model is intentionally simplified for teaching purposes.

Simulate vertical soil water flow during and after irrigation or rainfall. The Python solver reads an Excel workbook and produces water content and pressure head profiles.

![Example soil profiles at six times](examples/profiles.png)

## HYD 110 homework

[Read all eight problems](HOMEWORK.md) or display them directly from the script. These commands use only Python and leave your workbook and results untouched.

```sh
python run_model.py --homework
python run_model.py --homework 5
python run_model.py --homework all
```

The first command lists the problems. Replace 5 with any number from 1 to 8 to view a single problem. To refresh the handout after editing the questions, run `python run_model.py --homework all > HOMEWORK.md` in a UTF-8 shell.

## Run the example

Choose **Code → Download ZIP** and extract the folder. Open a terminal in the folder containing `Inputs.xlsx` and `run_model.py`. With Python 3 installed, run

```sh
python -m pip install -r requirements.txt
python run_model.py
```

Each run replaces `profiles.csv` and `profiles.png` beside the script. The CSV gives elapsed hours, cell depth (m), pressure head (m) and volumetric water content (m³/m³). The terminal reports cumulative water balance terms in mm.

The example applies 5 mm/h for 6 hours to a 1 m loam column with ET disabled. After 24 hours the simulated storage gain is 29.6608 mm and drainage is 0.3392 mm. Compare your run with the [water balance](examples/water_balance.txt) and [profiles](examples/profiles.csv). These illustrative inputs have not been calibrated against field measurements.

## HYD 110 reports

Download the full project. Keep reporting.py and both Excel templates beside run_model.py. No Excel installation is required to generate the reports. Close Results.xlsx before rerunning and save a copy if you want to keep a previous run.

| Run | Excel report | Additional data |
|---|---|---|
| `python run_model.py` | [Single example](examples/Results.xlsx) | stress.csv contains daily increments. management.csv includes cumulative hours and first day of stress. |
| `python compare_month.py` | [All 27 treatments](examples/month/Results.xlsx) | [Daily increments](examples/month/stress.csv), [cumulative records](examples/month/daily.csv), [root moisture](examples/month/root_zone.csv) and [final totals](examples/month/summary.csv) |

The single run writes beside the script. The comparison writes in examples/month. Each workbook contains four sheets.

- **Overview** has editable Excel charts for cumulative ET, stress hours and mean root-zone water content. Single runs show hourly samples plus the final partial hour. Monthly charts show the final values for each treatment. Case labels give model, interval in days and daily water budget in mm.
- **Summary** gives water balance totals, maximum absolute profile balance error, first stress day and cumulative stress duration. A blank first day means no detected stress.
- **Daily** gives water use within each day, uptake shortfall, reduction percentage, stress hours and end-of-day root conditions. An incomplete final day uses the simulated duration. Interval and budget columns are blank for custom single runs.
- **Profiles** gives water content at each depth at requested times. Monthly snapshots are at days 0, 1, 7, 14, 21, 28 and 30.

### Interpreting stress

For FAO-56 and Feddes, daily transpiration reduction is 100 × (potential − actual root uptake) / potential root uptake. Soil evaporation is excluded. Uniform combines all ET in the root sink, so interpret its reduction and duration as an ET supply shortfall. Zero demand gives a blank percentage and no stress hours.

An accepted solver step counts as stressed if root uptake falls at least 1% below positive demand. This reporting threshold filters small numerical differences. It does not change uptake. Add the actual durations of qualifying steps, including fractions of hours. Day 1 begins at hour zero. Even a brief episode counts for onset. Daily reduction includes all shortfalls, even those below the duration threshold. The irrigation_due flag uses management allowable depletion independently. Feddes can register early stress after wetting because it also limits uptake in very wet soil.

### Compare treatments visually

[Root-zone moisture](examples/month/root_zone.png) and [cumulative ET](examples/month/comparison.png) compare all budgets on each panel. Root moisture uses hourly and event-boundary samples. ET uses end-of-day totals. Run `python plot_month.py` to redraw these curves from the CSV files.

The batch run also generates three depth–time figures with one shared moisture scale across all 27 panels. Rows compare uptake methods, columns compare irrigation budgets, and the dashed line marks the 60 cm root boundary. Run the batch again to regenerate contours from the solver history.

[Daily](examples/month/moisture_1d.png) · [Every two days](examples/month/moisture_2d.png) · [Weekly](examples/month/moisture_7d.png)

![Daily irrigation soil moisture by model and budget](examples/month/moisture_1d.png)

Use `python test_reports.py` to verify the supplied workbooks and daily stress totals.

## 30-day deficit irrigation experiment

Run one of these commands from the project folder. The optional workbook path lets you keep the original 24-hour example unchanged.

```sh
python run_model.py examples/month/Deficit_50.xlsx
python run_model.py examples/month/Full_100.xlsx
```

Both [deficit](examples/month/Deficit_50.xlsx) and [full](examples/month/Full_100.xlsx) workbooks use daily irrigation and Feddes uptake. Change B10 on the crop sheet to compare methods. Each command replaces the standard result files beside the script. Save them between runs. The updated template accommodates 30 events. The solver also reads additional rows in columns A–D.

For all 27 combinations use the supplied unmodified Inputs.xlsx and run

```sh
python compare_month.py
python plot_month.py
```

The first script sets the treatments in memory. It writes [day 30 totals](examples/month/summary.csv) and [daily records](examples/month/daily.csv). Day 0 is the initial state. Each later row represents the end of that day, before the next irrigation. Water flux totals are cumulative. Subtract successive values to obtain daily depths. The second script redraws the comparison below.

![Cumulative actual and potential evapotranspiration by treatment](examples/month/comparison.png)

The example represents a 1 m loam profile with a 0.6 m rooting depth and a uniform initial pressure head of −1.5 m. No rain falls. With ET₀ of 6 mm/day and Kc of 1.05 (Kcb 0.90 plus Ke 0.15), potential ET is 6.3 mm/day or 189 mm over 720 hours.

| Irrigation budget | Daily equivalent | Total | Daily run time at 6 mm/h |
|---|---:|---:|---:|
| 50% replacement | 3.15 mm | 94.5 mm | 31.5 minutes |
| Original schedule, 95.24% | 6.00 mm | 180 mm | 60 minutes |
| 100% replacement | 6.30 mm | 189 mm | 63 minutes |

Apply each budget at the start of every 1, 2 or 7 days. The weekly treatment has four 7-day applications and a final 2-day allocation on day 29. This keeps total irrigation equal across frequencies. The original treatment retains the weekly rate from the seven-day exercise, with a regular 48-hour interval for every-other-day irrigation.

Replacement percentages refer to potential ET. Actual ET can exceed irrigation by drawing on stored soil water, or fall short of demand even with full replacement when some cells dry out. Examine the depth distribution before interpreting the results. The Uniform method lumps evaporation into root extraction. Only FAO-56 and Feddes separate those two components. These simulations are illustrative and do not estimate crop yield.

## Change inputs

Edit blue cells using numbers and the B10 dropdown and save the workbook before running again. Keep the sheet names and cell positions unchanged.

| Worksheet | Inputs |
|---|---|
| Soil Properties | Residual and saturated water fractions, α (1/m), n and saturated conductivity (m/h) |
| Initial Conditions | Uniform negative pressure head (m) |
| Irrigation and Rainfall | Start and duration (h), irrigation and rain (mm/h). Enter events in time order without overlap. Combined rates must stay below saturated conductivity converted to mm/h. |
| Crop and Evapotranspiration | Reference ET (mm/day), crop coefficient and root depth (m). Set reference ET to zero to disable extraction. |
| Simulation Settings | Depth (m), cell count and increasing output hours starting at zero. The last time ends the run. |

## Select root water uptake

In **Crop and Evapotranspiration**, select a model from **B10**, enter a positive daily ET₀ in B5 and save. Run `python run_model.py` again. The example defaults to zero ET, so changing B10 alone will leave its profiles unchanged. Old workbooks without the selector use Uniform.

| B10 | Potential root demand | Stress and distribution |
|---|---|---|
| Uniform | Kc (B6) × ET₀ | Uniform roots, local wilting cutoff. Reproduces the original lumped ET sink with zero separate evaporation. |
| FAO-56 | Kcb (B11) × ET₀ | Uniform roots. A single root-zone stress coefficient Ks reduces transpiration. |
| Feddes | Kcb (B11) × ET₀ | Each cell responds to its own pressure head and root density. |

**FAO-56.** Enter depletion fraction p in B13. Readily available water is p × TAW. Ks is (TAW − depletion) / ((1 − p) × TAW), clipped to [0, 1]. B9 controls the management alert independently. A further local wilting limit prevents over-extraction. This implements the FAO-56 stress equation with prescribed coefficients. It does not calculate a dynamic surface evaporation coefficient.

**Feddes.** B14–B17 are negative pressure heads in metres, ordered h1 > h2 > h3 > h4. Uptake is zero at saturation through h1, rises linearly to full uptake at h2, stays maximal through h3 and falls linearly to zero at h4. Local extraction cannot draw water below the h4 water content. The fixed example heads (−0.1, −0.25, −4, −150 m) require crop-specific calibration. B18 sets the exponent of normalized root density proportional to (1 − depth/root depth)^exponent. Zero gives uniform density. Positive values place more roots near the surface.

**Evaporation and accounting.** For both dual-coefficient methods, Ke (B12) × ET₀ is a separate surface demand. Evaporation is subtracted from the upper boundary flux and limited by top-cell water above wilting after reserving uptake. This approximation depends on grid spacing. Stress and supply are evaluated at the beginning of each accepted step. Roots do not compensate for unmet demand in other cells.

**Compare treatments.** Try B5 = 5 mm/day, Kc = 1, Kcb = 0.85 and Ke = 0.15. These give equal total potential ET across methods. Compare the cumulative root_uptake_mm and soil_evaporation_mm columns in management.csv with their potential values and actual_ET_mm. Save each run before switching methods. Run `python test_uptake.py` with the supplied example workbook for selection, stress and mass balance checks.

## Method and assumptions

Depth and flux increase downward. The mixed form is `∂θ/∂t = −∂q/∂z − S`, with `q = K(h)(1 − ∂h/∂z)`. The solver uses van Genuchten–Mualem hydraulic functions, finite volumes, backward Euler time integration and modified Picard iterations. Failed steps are retried at half the time step.

The soil is homogeneous with free drainage at the base. All supplied water infiltrates. The model omits ponding and runoff. Extraction S follows the selected uptake model. Check grid sensitivity and the suitability of these assumptions before interpreting results.

## HYD 110 irrigation management

![Time and depth diagram](examples/moisture.png)

Use [management.csv](examples/management.csv) to compare treatments. The model samples hourly, at event boundaries and at requested times. The original profile files retain only the requested times. Add fractional output hours to resolve short pulses. Each new run replaces the local results, so copy them to a separate folder before changing treatments.

### Workbook settings

| Sheet and cell | Default | Interpretation |
|---|---:|---|
| Soil Properties B11 | 33 kPa | Field capacity suction |
| Soil Properties B12 | 1500 kPa | Permanent wilting point suction |
| Crop and Evapotranspiration B7 | 0.3 m | Root depth, required even with ET disabled |
| Crop and Evapotranspiration B9 | 0.50 | Management allowable depletion (MAD), as a fraction |
| Simulation Settings B28 | 0.01 m³/m³ | Minimum increase in water content for the wetting front |

Older workbooks use the defaults for missing threshold cells. Choose positive suction magnitudes appropriate to the soil. For example, compare 10 and 33 kPa in coarse soils. The retention curve converts these reference values to water contents using pressure head in metres equal to minus suction in kPa divided by 9.80665.

### Reading the results

![Irrigation management graphs](examples/management.png)

- **Water accounting.** All depths accumulate from time zero unless they describe current storage. Infiltration equals irrigation plus rain. Storage integrates water content over the rooted thickness of every cell, including partial cells. Divide storage in mm by 1,000 times root depth in metres for mean volumetric water content.
- **Crop water use.** Daily demand is distributed evenly over 24 hours. Actual ET sums root uptake and soil evaporation. Unmet demand is not carried forward.
- **Drainage.** Net root drainage equals infiltration minus actual ET minus the root storage change. Negative values indicate net upward flow. Bottom drainage integrates free drainage at the base. Water can remain between these two depths. The profile balance error uses the entire column.
- **Irrigation performance.** Apparent efficiency is 100 × (root storage change + actual ET) / irrigation. Retention omits ET from the numerator. Both remain blank before irrigation and after any rainfall. Values outside 0–100% can reflect exchange with deeper soil or loss of initially stored water. These are diagnostic ratios, not measurements of application uniformity.
- **Wetting front.** The deepest cell center meeting the increase threshold defines the front. Zero means no cell qualifies. Redistribution or drying can make the reported front retreat. The contour plot interpolates between samples.
- **Scheduling.** Total available water (TAW) equals 1,000 × root depth in metres × (field capacity − wilting point). Depletion is the positive storage deficit relative to field capacity. Available water is TAW minus depletion, bounded between zero and TAW. The irrigation_due flag equals 1 when depletion reaches MAD × TAW. It does not automatically start irrigation.

Run `python test_model.py` to check water accounting across soil textures, application rates, pulse schedules, grid sizes and week-long ET scenarios. These numerical checks do not establish field accuracy.
