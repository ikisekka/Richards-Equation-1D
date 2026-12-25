# EDUCATIONAL DISCLAIMER
# Developed by Prof. Isaya Kisekka, UC Davis, for HYD 110
# Irrigation Systems and Water Management.
#
# This model is intentionally simplified for undergraduate teaching.
# Numerical results depend on model assumptions and discretization.
# Preliminary numerical verification has been performed, but
# comprehensive verification, calibration, and field validation
# remain incomplete.
#
# Students should emphasize physical interpretation, water balance,
# and irrigation management principles.
#
# Additional verification, calibration, and validation are required
# before research, commercial design, or operational applications.

"""Vertical mixed-form Richards equation in a homogeneous soil.
Depth z and Darcy flux q are positive downward. Units are metres and hours.
dtheta/dt = -dq/dz - S, q = K(h)*(1-dh/dz). S is root-zone extraction (1/h).
Run with python run_model.py after installing numpy scipy matplotlib openpyxl.
"""

from pathlib import Path

# HYD 110 homework is available before loading any scientific packages.
COURSE = "HYD 110 — Irrigation Systems and Water Management | UC Davis"
GUIDE = """Prof. Isaya Kisekka • UC Davis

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
management.csv for cumulative records and stress.csv for daily increments."""

HOMEWORK = (
"""Infiltration and redistribution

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
depth, drainage, balance error and runtime. Recommend a grid resolution.""",

"""Soil texture and available water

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
   field capacity and explain how the estimate changes.""",

"""Sprinkler application rate

Use loam at initial head −1 m for 72 h. Compare 2 mm/h for 20 h, 5 mm/h
for 8 h and 10 mm/h for 4 h.

1. Verify equal applied depths. Plot profiles at shutoff and exactly 24 h
   after each shutoff. Explain differences in distribution and front depth.
2. At 72 h compare storage in the upper 0.6 m, its gain as a percentage of
   applied water, net drainage below roots and drainage below 1 m.
3. Does a higher rate necessarily increase deep percolation? Recommend a rate
   for a shallow-rooted crop. What additional processes would you need to
   assess surface ponding and runoff?""",

"""Continuous versus pulse irrigation

Use sandy loam at initial head −2 m with 0.4 m roots for 72 h. Apply
5 mm/h in each treatment. Compare one 8 h event, two 4 h events starting
at hours 0 and 12, and four 2 h events starting at hours 0, 6, 12 and 18.

1. Verify each schedule supplies 40 mm. Compare profiles at 24, 48 and 72 h
   and depth–time contours on a common scale. Find maximum wetting depths.
2. Calculate storage gain and retention = 100 × root storage gain / irrigation
   at each time. Which strategy minimizes net loss below the root zone?
3. Explain whether pulsing improved retention and why. Discuss how lateral
   spreading around drip emitters limits a one-dimensional interpretation.""",

"""Irrigation frequency and deficit irrigation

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
   a full season? Support your answer with water balance evidence.""",

"""Root-zone water balance and irrigation performance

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
   in consumptive water use in California.""",

"""Irrigation capacity and limited water supply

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
   operating instructions, tradeoffs and model limitations.""",

"""Comparing root water uptake models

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
   that would distinguish the models and explain how you would use them.""",
)


ORIENTATION = """Installation and orientation (ungraded)

Download and extract the full project. Open a terminal in the directory
containing run_model.py. Use Python 3.10 or newer.

    python -m pip install -r requirements.txt
    python run_model.py --run-homework 0

On Windows you can use py instead of python. On macOS try python3.
The starter uses rainfall only. Open Results/HW00, the newest run, then
Orientation. Inspect Results.xlsx, moisture.png and balance.txt. Check
that rain equals the applied rate times duration and that the absolute
profile balance error stays below 0.001 mm. Run again and confirm that
the earlier run still exists. No graded submission is required."""

FOCUS = [
    'Inspect the rainfall row and find the four sheets of Results.xlsx.',
    'Review Simulation Settings B8 onward. For the optional grid test vary B6.',
    'Compare Soil Properties B5–B9. Duplicate Sandy_loam.xlsx as Sandy_10.xlsx and set B11 to 10 for the sensitivity test.',
    'Check rate and duration in Irrigation and Rainfall B5:C5. Compare times relative to shutoff.',
    'Inspect the event rows in A5:D8. Verify total depth before comparing pulses.',
    'Check event times and the last weekly allocation. Leave crop settings fixed.',
    'Reuse HW 5 results or run these independent copies. Use Profiles and management.csv to audit storage.',
    'Replace Starter.xlsx with three copies named A.xlsx, B.xlsx and C.xlsx. Design the events in A5:D34. Delete unused event values. Keep a backup outside this folder.',
    'Compare Crop and Evapotranspiration B6 and B10:B18 at matched irrigation depths.',
]


def homework_text(choice):
    titles = ["0. Installation and orientation"] + [f"{i}. {problem.splitlines()[0]}" for i, problem in enumerate(HOMEWORK, 1)]
    if choice == "list":
        return COURSE + "\n\n" + "\n".join(titles) + "\n\nUse --homework 0 through 8, or --homework all."
    numbers = range(0, len(HOMEWORK)+1) if choice == "all" else [int(choice)]
    return "\n\n".join([f"# {COURSE}", GUIDE] +
                       [f"## HW {i} — {(ORIENTATION, *HOMEWORK)[i]}\n\n**Workbook focus**\n\n{FOCUS[i]}" for i in numbers])


workbook = Path(__file__).resolve().with_name("Inputs.xlsx")
if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Run an Excel scenario or display HYD 110 homework")
    options = parser.add_mutually_exclusive_group()
    options.add_argument("workbook", nargs="?", type=Path, help="Excel input file")
    options.add_argument("--homework", nargs="?", const="list",
                         choices=["list", "all"] + [str(i) for i in range(0, len(HOMEWORK)+1)],
                         help="List problems or display a number or all questions and exit")
    options.add_argument("--run-homework", type=int, choices=range(9), help="Run a weekly folder")
    parser.add_argument("--case", help="Only run this workbook stem within the week")
    parser.add_argument("--output", type=Path, help="Custom output folder for a single workbook")
    args = parser.parse_args()
    if args.case and args.run_homework is None:
        parser.error("--case requires --run-homework")
    if args.run_homework is not None:
        from weekly import run
        run(args.run_homework, args.case)
        raise SystemExit(0)
    if args.homework:
        print(homework_text(args.homework))
        raise SystemExit(0)
    if args.workbook:
        workbook = args.workbook.resolve()

# 1. Libraries and working directory
# NumPy handles one value per cell. SciPy solves the tridiagonal system.
# openpyxl reads Excel inputs. Changing directory keeps all input and output
# files beside this script, regardless of where Python was launched.
import numpy as np
from scipy.linalg import solve_banded

from openpyxl import load_workbook
import os
output_dir = Path(__file__).resolve().parent
if __name__ == "__main__" and args.output:
    output_dir = args.output.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
os.chdir(output_dir)
book = load_workbook(workbook)

# 2. Workbook interface
# Enter literal numbers in the blue cells. openpyxl reads formulas as text
# here, so the solver computes derived quantities directly from the inputs.
def read(sheet, address):
    value = book[sheet][address].value
    if type(value) not in (float,int) or not np.isfinite(value):
        raise ValueError(f"Enter a number in {sheet} {address}")
    return value

# Stop before integration if a parameter violates a model assumption.
def validate(ok, message):
    if not ok:
        raise ValueError(message)

# These names and the cell addresses below must match Inputs.xlsx.
soil, initial, schedule, crop, settings = ['Soil Properties','Initial Conditions',
    'Irrigation and Rainfall','Crop and Evapotranspiration','Simulation Settings']

# 3. Soil, initial profile and output schedule
# Rows 5–9 give residual and saturated water fractions, alpha (1/m),
# shape parameter n and saturated conductivity (m/h). One set applies
# to every cell. A negative initial head represents soil suction.
THETA_R, THETA_S, ALPHA, N, KS = [read(soil,f'B{i}') for i in range(5,10)]
validate(0<=THETA_R<THETA_S<=1 and ALPHA>0 and N>1 and KS>0,'Check soil properties')
INITIAL_HEAD = read(initial,'B5')
validate(INITIAL_HEAD<0,'Initial head must be negative')
DEPTH, CELLS = read(settings,'B5'), read(settings,'B6')
validate(DEPTH>0 and CELLS>=2 and int(CELLS)==CELLS,'Check depth and cell count')
CELLS=int(CELLS)

# Blank time slots are ignored. The last requested time ends the run.
# The solver takes smaller internal steps between these snapshots.
TIMES=[read(settings,f'B{i}') for i in range(8,28) if book[settings][f'B{i}'].value is not None]
validate(len(TIMES)>=2 and TIMES[0]==0 and min(np.diff(TIMES))>0,'Times must increase from zero')

# 4. Surface water supply
# Each nonempty row gives start and duration (h), then irrigation and rain
# (mm/h). Combine simultaneous sources in one row. Gaps have zero supply.
# All supplied water enters the soil. Ponding and runoff are omitted.
events=[]
# Read all events, including events beyond the old 20-row template.
for i in range(5, book[schedule].max_row + 1):
    if all(book[schedule][f'{c}{i}'].value is None for c in 'ABCD'):
        continue
    start,length,irr,rain=[read(schedule,f'{c}{i}') for c in 'ABCD']
    end=start+length
    validate(start>=(events[-1][1] if events else 0) and length>0 and end<=TIMES[-1]+1e-10
             and min(irr,rain)>=0 and irr+rain<1000*KS,f'Check time or rates on event row {i}')
    events.append((start,end,irr,rain))

# 5. Prescribed evapotranspiration
# Convert daily crop demand to mm/h. The same rate applies day and night.
# Start with Uniform. Section 8 sets the dual coefficients for other methods.
et0,kc,root=[read(crop,f'B{i}') for i in range(5,8)]
et=et0*kc/24
validate(min(et0,kc)>=0 and 0<root<=DEPTH,'Check crop settings')
dz=DEPTH/CELLS
# Weight each cell by the fraction of its thickness inside the root zone.

# Divide by 1000 for m/h and by root depth for fractional loss per hour.
# Clipping accounts for a root boundary that cuts through a grid cell.
sink=et/1000/root*np.clip((root-np.arange(CELLS)*dz)/dz,0,1) if et else 0

# 6. Hydraulic properties as functions of pressure head h (m)
def hydraulic(h):
    """van Genuchten water content, derivative and Mualem conductivity."""
    # The van Genuchten constraint fixes m from n. For h >= 0 the suction
    # term vanishes, giving effective saturation se = 1 and K = KS.
    m = 1 - 1/N
    u = ALPHA * np.maximum(-h, 0)
    v = 1 + u**N
    se = v**(-m)
    theta = THETA_R + (THETA_S - THETA_R)*se
    # Capacity dθ/dh (1/m) gives the local storage response to a head change.
    # The Mualem conductivity below uses a pore connectivity exponent of 0.5.
    capacity = (THETA_S - THETA_R)*ALPHA*m*N*u**(N-1)*se/v
    k = KS*np.sqrt(se)*(1 - (u**N/v)**m)**2
    return theta, capacity, k


# 7. Advance one time step by solving the nonlinear water balance
def step(old, dz, dt, inflow, sealed=False):
    """Backward Euler finite volumes with modified Picard iterations."""
    # Keep the accepted state intact so a failed attempt can be retried.
    # Only the current head estimate changes during the 50 iterations.
    h = old.copy()
    previous = hydraulic(old)[0]
    uptake, evaporation = extraction(old, previous, dt)
    inflow -= evaporation
    for _ in range(50):
        theta, capacity, k = hydraulic(h)
        # Average neighboring conductivities at each interior face. The unit
        # gravity term drives downward flow when pressure head is uniform.
        face = (k[1:] + k[:-1])/2
        # Free drainage sets dh/dz = 0 at the base. A sealed base sets q = 0.
        # The flux array runs from the surface through all faces to the base.
        bottom = 0.0 if sealed else k[-1]  # unit gradient drainage
        q = np.r_[inflow, face*(1 - np.diff(h)/dz), bottom]
        # For each cell, diff(q) is outflow minus inflow. The residual adds
        # storage change, extraction and net export as volume fractions.
        # Accept only when every cell closes its balance to within 1e-10.
        residual = theta - previous + dt*uptake + dt*np.diff(q)/dz
        if np.max(np.abs(residual)) < 1e-10:
            return h, bottom, 1000*dt*dz*np.sum(uptake), 1000*dt*evaporation

        # Freeze K and solve for the pressure correction in banded storage.
        # A cell exchanges water only with its two neighbors. These couplings
        # form the upper and lower diagonals. The main diagonal includes both
        # couplings and capacity. Boundary fluxes are held fixed per iteration.
        w = dt*face/dz**2
        if not np.all(np.isfinite(residual)):
            return None
        bands = np.zeros((3, len(h)))
        bands[0, 1:] = bands[2, :-1] = -w
        bands[1] = capacity + np.r_[w, 0] + np.r_[0, w]
        try:
            # Solve A Δh = −residual and add the correction to the current head.
            h += solve_banded((1, 1), bands, -residual)
        except np.linalg.LinAlgError:
            break
    return None  # retry with a shorter step


# 8. Management thresholds. Older workbooks use the teaching defaults.
def optional(sheet, cell, default):
    return default if book[sheet][cell].value is None else read(sheet, cell)


fc_kpa = optional(soil, "B11", 33)
wp_kpa = optional(soil, "B12", 1500)
mad = optional(crop, "B9", 0.5)
threshold = optional(settings, "B28", 0.01)
validate(0 < fc_kpa < wp_kpa, "Require 0 < field capacity suction < wilting suction")
validate(0 < mad <= 1 and 0 < threshold <= 1, "Check MAD and wetting threshold")

# Positive suction in kPa corresponds to negative pressure head in metres.
fc, wp = hydraulic(-np.array([fc_kpa, wp_kpa])/9.80665)[0]
taw = 1000*root*(fc-wp)
trigger = mad*taw
# Partial cells contribute only the thickness lying above the root boundary.
weights = np.clip(root - np.arange(CELLS)*dz, 0, dz)


# Select the formulation once per workbook. The original sheet ended at B9.
method = book[crop]["B10"].value
if method is None and book[crop]["A10"].value is None:
    method = "Uniform"
validate(method in ("Uniform", "FAO-56", "Feddes"), "Choose an uptake method in B10")
evap_rate = 0.0
if method != "Uniform":
    kcb, ke = read(crop, "B11"), read(crop, "B12")
    validate(min(kcb, ke) >= 0, "Kcb and Ke must be nonnegative")
    evap_rate = et0*ke/24
    et = et0*(kcb+ke)/24
    # Potential transpiration per cell volume (1/h), integrating to Kcb ET0.
    sink = et0*kcb/24000 * weights/(root*dz)
if method == "FAO-56":
    p = read(crop, "B13")
    validate(0 <= p < 1, "FAO-56 requires 0 <= p < 1")
if method == "Feddes":
    heads = [read(crop, f"B{i}") for i in range(14, 18)]
    validate(0 >= heads[0] > heads[1] > heads[2] > heads[3],
             "Feddes pressure heads in m must satisfy 0 >= h1 > h2 > h3 > h4")
    exponent = read(crop, "B18")
    validate(exponent >= 0, "Root density exponent must be nonnegative")
    # Integrate beta proportional to (1-z/root)^exponent over each cell.
    # The fractions sum to one even when the last rooted cell is partial.
    edges = np.arange(CELLS+1)*dz
    fractions = -np.diff(np.maximum(0, 1-edges/root)**(exponent+1))
    sink = et0*kcb/24000 * fractions/dz


def fao_stress(depletion, capacity, fraction):
    """FAO-56 Ks is one until RAW and declines to zero at TAW."""
    return np.clip((capacity-depletion)/((1-fraction)*capacity), 0, 1)


def feddes_stress(head, limits):
    """Interpolate from dry to wet. Uptake ceases at both extremes."""
    return np.interp(head, limits[::-1], [0., 1., 1., 0.])


def extraction(head, water, dt):
    """Use the last accepted state. Return root sink (1/h) and evaporation (m/h)."""
    demand = sink
    floor = wp
    if method == "FAO-56":
        depletion = 1000*(root*fc-weights.dot(water))
        demand = sink*fao_stress(depletion, taw, p)
    elif method == "Feddes":
        demand = sink*feddes_stress(head, heads)
        floor = hydraulic(heads[-1])[0]

    # Cap uptake locally. Unused demand is not reassigned to wetter roots.
    uptake = np.minimum(demand, np.maximum(water-floor, 0)/dt)
    # Evaporation leaves through the top face. Reserve root extraction first
    # so the two processes cannot remove the same stored water twice.
    supply = max(0., (water[0]-wp)/dt-uptake[0])*dz
    return uptake, min(evap_rate/1000, supply)


def diagnostics(t, water, initial, z, drained, actual):
    """Cumulative depths in mm. Net exchange is positive downward."""
    irrigation = rain = 0.0
    for start, end, i, p in events:
        hours = max(0, min(t, end)-start)
        irrigation += i*hours
        rain += p*hours
    applied = irrigation + rain
    storage = 1000*weights.dot(water)
    gain = 1000*weights.dot(water-initial)
    depletion = max(0, 1000*root*fc - storage)
    # Water above field capacity does not increase available capacity.
    available = np.clip(taw-depletion, 0, taw)
    wet = z[water-initial >= threshold]
    # Rain contributes to storage, so no attribution to irrigation alone
    # is attempted after rainfall. Leave undefined ratios blank in CSV.
    valid = irrigation > 0 and rain == 0
    return dict(time_h=t, irrigation_mm=irrigation, rain_mm=rain,
                infiltration_mm=applied, crop_ET_mm=et*t, actual_ET_mm=actual,
                unmet_ET_mm=max(0, et*t-actual),
                root_storage_mm=storage, root_change_mm=gain,
                mean_theta=storage/(1000*root),
                net_root_drainage_mm=applied-actual-gain,
                bottom_drainage_mm=drained,
                balance_error_mm=applied-actual-drained-1000*dz*sum(water-initial),
                apparent_efficiency_pct=100*(gain+actual)/irrigation if valid else None,
                retention_pct=100*gain/irrigation if valid else None,
                wetting_front_m=wet[-1] if wet.size else 0,
                field_capacity=fc, wilting_point=wp, TAW_mm=taw,
                available_mm=available, depletion_mm=depletion,
                MAD_fraction=mad, trigger_mm=trigger,
                irrigation_due=int(depletion >= trigger))


# 9. Integrate in time and audit the water balance
def simulate():
    dz = DEPTH/CELLS
    # Place unknowns at cell centers, half a cell below the top face.
    z = (np.arange(CELLS) + 0.5)*dz
    h = np.full(CELLS, INITIAL_HEAD, dtype=float)
    initial = hydraulic(h)[0]
    profiles, rows, history = [], [], []
    t = drained = actual = evaporated = 0.0
    stress_hours = 0.0
    first_stress_day = None
    dt = 0.01
    # Include hourly values and event boundaries for the management graphs.
    edges = [v for event in events for v in event[:2] if v <= TIMES[-1]]
    for target in sorted(set(TIMES + edges + list(range(int(TIMES[-1])+1)))):
        while target - t > 1e-12:
            # End at the next event boundary or output time, whichever comes first.
            # Using [start, end) prevents double counting adjacent events.
            stop = min([target]+[v for event in events for v in event[:2] if v>t])
            rate = sum(i+p for a,b,i,p in events if a<=t<b)
            delta = min(dt, stop-t)
            result = step(h, dz, delta, rate/1000)
            # Halve the attempted step on failure. Neither time nor cumulative
            # drainage advances until the nonlinear solve succeeds.
            if result is None:
                dt = delta/2
                if dt < 1e-7:
                    raise RuntimeError(f"Failed to converge at {t:g} h. Check inputs.")
                continue
            h, outflow, extracted, surface_loss = result
            # Count only accepted steps with at least 1% unmet root demand.
            # Uniform uses lumped ET, so this is a supply shortfall proxy.
            potential = (et-evap_rate)*delta
            if potential > 0 and extracted <= 0.99*potential:
                stress_hours += delta
                if first_stress_day is None:
                    first_stress_day = int(t//24)+1
            evaporated += surface_loss
            actual += extracted + surface_loss
            # Integrate the accepted bottom flux in mm. Grow the proposed time
            # step by 25 percent after success, up to 0.05 h (3 minutes).
            drained += outflow*delta*1000
            t = stop if delta == stop-t else t + delta
            dt = min(0.05, dt*1.25)
        theta = hydraulic(h)[0]
        rows.append(diagnostics(target, theta, initial, z, drained, actual))
        rows[-1].update(uptake_model=method, root_uptake_mm=actual-evaporated,
                        soil_evaporation_mm=evaporated,
                        potential_root_uptake_mm=(et-evap_rate)*target,
                        potential_evaporation_mm=evap_rate*target)
        rows[-1].update(stress_hours=stress_hours, first_stress_day=first_stress_day)
        history.append(theta)
        if target not in TIMES:
            continue
        profiles.append(np.column_stack((np.full_like(z, target), z, h, theta)))
        # Integrate the moisture difference over depth and convert m to mm.
        # Independently sum the elapsed portion of each water supply event.
        # Input must equal storage gain plus drainage plus prescribed ET.
        change = 1000*dz*np.sum(theta-initial)
        applied = rows[-1]["infiltration_mm"]
        error = applied - drained - change - actual
        print(f"{target:g} h | mm: ET {actual:.4f}, input {applied:.4f}, drainage {drained:.4f}, "
              f"storage change {change:.4f}, balance error {error:.3e}")
        if abs(error) > 0.001:
            raise RuntimeError("Water balance error exceeds 0.001 mm")
    return profiles, rows, np.array(history)


# 10. Write profiles.csv and profiles.png beside the workbook
# Running again replaces these two outputs. Each CSV row describes one
# cell at one output time. Both plots use the same downward depth axis.
if __name__ == "__main__":
    import matplotlib.pyplot as plt
    import csv
    print("Root uptake model", method)
    profiles, rows, history = simulate()
    from reporting import single
    single(rows, profiles)
    with open("management.csv", "w", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    np.savetxt("profiles.csv", np.vstack(profiles), delimiter=",",
               header="time_h,depth_m,pressure_head_m,water_content_m3_m3",
               comments="", fmt="%.10g")
    fig, axes = plt.subplots(1, 2, figsize=(9, 5), sharey=True, layout="constrained")
    for data in profiles:
        time, depth, head, water = data.T
        axes[0].plot(water, depth, label=f"{time[0]:g} h", lw=2)
        axes[1].plot(head, depth, lw=2)
    axes[0].set(ylabel="Depth (m)", ylim=(DEPTH, 0), xlabel="Water content (m³/m³)")
    axes[1].set_xlabel("Pressure head (m)")
    axes[0].legend(frameon=False)
    for ax in axes:
        ax.grid(alpha=0.2)
    fig.suptitle("Soil water profiles")
    fig.savefig("profiles.png", dpi=300)

    # 11. Plot the hourly and event-boundary samples on their real time axis.
    # Only measured simulation points enter the CSV. Contour shading between
    # them is interpolated, so short pulses may need extra output times.
    def series(key):
        return np.array([row[key] for row in rows], dtype=float)

    hours = series("time_h")
    depths = profiles[0][:, 1]
    fig, ax = plt.subplots(figsize=(9, 4.6), layout="constrained")
    # Extend end cells to the boundaries for a full-depth cross section.
    field = np.pad(history.T, ((1, 1), (0, 0)), mode="edge")
    contour = ax.contourf(hours, np.r_[0, depths, DEPTH], field, np.linspace(0, max(.45, THETA_S), 46), cmap="YlGnBu")
    fig.colorbar(contour, ax=ax, label="Water content (m³/m³)")
    ax.axhline(root, ls="--", color="#e76529", label="Root depth")
    ax.plot(hours, series("wetting_front_m"), color="#81245a", label="Wetting front")
    ax.set(xlabel="Time (h)", ylabel="Depth (m)", ylim=(DEPTH, 0),
           title="Soil moisture through time")
    ax.legend(loc="lower right")
    fig.savefig("moisture.png", dpi=200)

    # Group quantities with comparable units. Keep signed fluxes and
    # efficiencies outside 0–100% visible for water balance interpretation.
    fig, axes = plt.subplots(3, 2, figsize=(12, 10), layout="constrained")
    panels = [
        ("Root-zone storage (mm)", [("root_storage_mm", "Stored water")]),
        ("Mean root-zone water content (m³/m³)", [("mean_theta", "Mean"),
          ("field_capacity", "Field capacity"), ("wilting_point", "Wilting point")]),
        ("Cumulative water depths (mm)", [("infiltration_mm", "Infiltration"),
          ("crop_ET_mm", "ET demand"), ("actual_ET_mm", "Actual ET"), ("net_root_drainage_mm", "Below roots"),
          ("bottom_drainage_mm", "Bottom")]),
        ("Root-zone depletion (mm)", [("depletion_mm", "Depletion"),
          ("trigger_mm", "Irrigation trigger"), ("TAW_mm", "Total available")]),
        ("Water available to roots (mm)", [("available_mm", "Available water")]),
        ("Rain-free irrigation performance (%)", [("apparent_efficiency_pct", "Apparent efficiency"),
          ("retention_pct", "Retention")])]
    for ax, (title, curves) in zip(axes.flat, panels):
        for j, (key, label) in enumerate(curves):
            values = series(key)
            if np.isfinite(values).any():
                ax.plot(hours, values, ["-", "--", "-.", ":", "-"][j], lw=2,
                        marker="." if key.endswith("pct") else None, label=label)
        if not ax.lines:
            ax.text(.5, .5, "No rain-free irrigation samples", ha="center",
                    transform=ax.transAxes)
        elif len(curves) > 1:
            ax.legend(fontsize=8, ncol=2)
        ax.set(title=title, xlabel="Time (h)", xlim=(0, hours[-1]))
        ax.grid(alpha=.2)
    fig.suptitle(f"Root uptake model • {method}")
    fig.savefig("management.png", dpi=200)
