# Developed by Prof. Isaya Kisekka, UC Davis

"""Vertical mixed-form Richards equation in a homogeneous soil.
Depth z and Darcy flux q are positive downward. Units are metres and hours.
dtheta/dt = -dq/dz - S, q = K(h)*(1-dh/dz). S is root-zone extraction (1/h).
Run with python run_model.py after installing numpy scipy matplotlib openpyxl.
"""

# 1. Libraries and working directory
# NumPy handles one value per cell. SciPy solves the tridiagonal system.
# openpyxl reads Excel inputs. Changing directory keeps all input and output
# files beside this script, regardless of where Python was launched.
import numpy as np
from scipy.linalg import solve_banded

from pathlib import Path
from openpyxl import load_workbook
import os
os.chdir(Path(__file__).resolve().parent)
book = load_workbook('Inputs.xlsx')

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
for i in range(5,25):
    if all(book[schedule][f'{c}{i}'].value is None for c in 'ABCD'):
        continue
    start,length,irr,rain=[read(schedule,f'{c}{i}') for c in 'ABCD']
    end=start+length
    validate(start>=(events[-1][1] if events else 0) and length>0 and end<=TIMES[-1]+1e-10
             and min(irr,rain)>=0 and irr+rain<1000*KS,f'Check time or rates on event row {i}')
    events.append((start,end,irr,rain))

# 5. Prescribed evapotranspiration
# Convert daily crop demand to mm/h. The same rate applies day and night.
# Extraction is capped at wilting in each cell. The cap is a simplified
# supply constraint without gradual physiological stress response.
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
    # Limit each cell to water above wilting at the start of this step.
    # Do not redistribute unmet demand to other cells. This simple cap
    # avoids extracting water indefinitely during long dry periods.
    uptake = np.minimum(sink, np.maximum(previous-wp, 0)/dt)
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
            return h, bottom, 1000*dt*dz*np.sum(uptake)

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
    t = drained = actual = 0.0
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
            h, outflow, extracted = result
            actual += extracted
            # Integrate the accepted bottom flux in mm. Grow the proposed time
            # step by 25 percent after success, up to 0.05 h (3 minutes).
            drained += outflow*delta*1000
            t = stop if delta == stop-t else t + delta
            dt = min(0.05, dt*1.25)
        theta = hydraulic(h)[0]
        rows.append(diagnostics(target, theta, initial, z, drained, actual))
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
    profiles, rows, history = simulate()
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
    contour = ax.contourf(hours, np.r_[0, depths, DEPTH], field, 30, cmap="YlGnBu")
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
    fig.savefig("management.png", dpi=200)
