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

The soil is homogeneous with free drainage at the base. All supplied water infiltrates. The model omits ponding and runoff. Extraction S distributes constant ET₀ × Kc uniformly over the root zone without a water stress reduction. Check grid sensitivity and the suitability of these assumptions before interpreting results.
