# HW 0 • Orientation

Ungraded. Download the ZIP from GitHub and extract the entire folder.

- [Orientation.xlsx](Orientation.xlsx)

From the project folder, run `python run_model.py --run-homework 0`.
Each workbook produces a separate folder under `Results/HW00/` inside
a new timestamped run. Open summary.csv for final values. Each case includes
a copy of its input, Results.xlsx, balance.txt, graphs and CSV files.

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
