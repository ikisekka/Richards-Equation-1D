# One-dimensional Richards equation

Developed by Prof. Isaya Kisekka, UC Davis

Simulate vertical soil water flow during and after irrigation or rainfall. The Python solver reads an Excel workbook and produces water content and pressure head profiles.

![Example soil profiles at six times](examples/profiles.png)

## Run the example

Choose **Code → Download ZIP** and extract the folder. Open a terminal in the folder containing `Inputs.xlsx` and `run_model.py`. With Python 3 installed, run

```sh
python -m pip install -r requirements.txt
python run_model.py
```

Each run replaces `profiles.csv` and `profiles.png` beside the script. The CSV gives elapsed hours, cell depth (m), pressure head (m) and volumetric water content (m³/m³). The terminal reports cumulative water balance terms in mm.

The example applies 5 mm/h for 6 hours to a 1 m loam column with ET disabled. After 24 hours the simulated storage gain is 29.6608 mm and drainage is 0.3392 mm. Compare your run with the [water balance](examples/water_balance.txt) and [profiles](examples/profiles.csv). These illustrative inputs have not been calibrated against field measurements.

## Change inputs

Edit blue cells using numeric values and save the workbook before running again. Keep the sheet names and cell positions unchanged.

| Worksheet | Inputs |
|---|---|
| Soil Properties | Residual and saturated water fractions, α (1/m), n and saturated conductivity (m/h) |
| Initial Conditions | Uniform negative pressure head (m) |
| Irrigation and Rainfall | Start and duration (h), irrigation and rain (mm/h). Enter events in time order without overlap. Combined rates must stay below saturated conductivity converted to mm/h. |
| Crop and Evapotranspiration | Reference ET (mm/day), crop coefficient and root depth (m). Set reference ET to zero to disable extraction. |
| Simulation Settings | Depth (m), cell count and increasing output hours starting at zero. The last time ends the run. |

## Method and assumptions

Depth and flux increase downward. The mixed form is `∂θ/∂t = −∂q/∂z − S`, with `q = K(h)(1 − ∂h/∂z)`. The solver uses van Genuchten–Mualem hydraulic functions, finite volumes, backward Euler time integration and modified Picard iterations. Failed steps are retried at half the time step.

The soil is homogeneous with free drainage at the base. All supplied water infiltrates. The model omits ponding and runoff. Extraction S distributes constant ET₀ × Kc uniformly over the root zone with uptake limited by the water above wilting in each cell. Check grid sensitivity and the suitability of these assumptions before interpreting results.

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
- **Crop water use.** Crop ET demand equals daily reference ET times Kc, distributed evenly over 24 hours. Simulated actual ET sums accepted extraction. Each step caps removal at water above wilting in each cell at the start of that step. Unmet demand is lost. This simple approximation omits progressive stress, uptake compensation and separate soil evaporation.
- **Drainage.** Net root drainage equals infiltration minus actual ET minus the root storage change. Negative values indicate net upward flow. Bottom drainage integrates free drainage at the base. Water can remain between these two depths. The profile balance error uses the entire column.
- **Irrigation performance.** Apparent efficiency is 100 × (root storage change + actual ET) / irrigation. Retention omits ET from the numerator. Both remain blank before irrigation and after any rainfall. Values outside 0–100% can reflect exchange with deeper soil or loss of initially stored water. These are diagnostic ratios, not measurements of application uniformity.
- **Wetting front.** The deepest cell center meeting the increase threshold defines the front. Zero means no cell qualifies. Redistribution or drying can make the reported front retreat. The contour plot interpolates between samples.
- **Scheduling.** Total available water (TAW) equals 1,000 × root depth in metres × (field capacity − wilting point). Depletion is the positive storage deficit relative to field capacity. Available water is TAW minus depletion, bounded between zero and TAW. The irrigation_due flag equals 1 when depletion reaches MAD × TAW. It does not automatically start irrigation.

Run `python test_model.py` to check water accounting across soil textures, application rates, pulse schedules, grid sizes and week-long ET scenarios. These numerical checks do not establish field accuracy.
