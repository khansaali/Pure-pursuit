import csv
import glob
import os
import re
import statistics as st

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# Correct paths
results_dir = os.path.expanduser('~/ftg_racer/results')
media_dir = os.path.expanduser('~/ftg_racer/media')

os.makedirs(media_dir, exist_ok=True)

# Find CSV files
files = glob.glob(os.path.join(results_dir, '*.csv'))

print(f"Results directory: {results_dir}")
print(f"CSV files found: {len(files)}")

best = {}

for path in files:
    name = os.path.basename(path)

    # Extract speeds such as 5.5, 6, 6.0, speed_5.5
    m = re.search(r'_(\d+(?:\.\d+)?)_\d+laps\.csv$', name)

    if not m or 'profile' in name.lower():
        print("Skipping:", name)
        continue

    speed = float(m.group(1))

    with open(path, newline='') as f:
        rows = list(csv.DictReader(f))

    if not rows:
        print("Empty CSV:", name)
        continue

    if 'lap_time_sim_s' not in rows[0]:
        print("Missing lap_time_sim_s column:", name)
        continue

    # Keep the file with the most laps for each speed
    if speed not in best or len(rows) > len(best[speed]):
        best[speed] = rows

    print(f"Loaded {name}: speed={speed}, laps={len(rows)}")


if not best:
    print("\nERROR: No valid speed CSV files found.")
    print("Check your filenames and CSV column names.")
    raise SystemExit


# Plot results
speeds = sorted(best)

fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.2))

lap_times = []
clearances = []

for v in speeds:
    rows = best[v]

    # Exclude first lap if multiple laps exist
    flying = rows[1:] if len(rows) > 1 else rows

    valid_times = [
        float(r['lap_time_sim_s'])
        for r in flying
        if r.get('lap_time_sim_s', '').strip()
    ]

    if not valid_times:
        print(f"No valid lap times for {v} m/s")
        continue

    t = st.mean(valid_times)
    multi = len(rows) > 1

    a1.plot(
        v, t, 'o',
        color='tab:blue',
        mfc='tab:blue' if multi else 'white'
    )

    lap_times.append((v, t))

    clear = [
        float(r['min_clearance_m'])
        for r in rows
        if r.get('min_clearance_m', '').strip()
    ]

    if clear:
        minimum = min(clear)

        a2.plot(
            v, minimum, 's',
            color='tab:orange',
            mfc='tab:orange' if multi else 'white'
        )

        clearances.append((v, minimum))

    print(
        f"{v:4.1f} m/s | "
        f"laps: {len(rows)} | "
        f"mean lap: {t:.2f} s | "
        f"clearance: {min(clear) if clear else float('nan'):.2f} m"
    )


# Connect lap-time points
if lap_times:
    x, y = zip(*lap_times)
    a1.plot(x, y, '-', color='tab:blue', alpha=0.4)

a1.set_xlabel('Commanded speed (m/s)')
a1.set_ylabel('Lap time (s, simulation time)')
a1.set_title('Lap time vs speed')
a1.grid(alpha=0.3)

a2.axhline(0.3, ls=':', color='gray')
a2.set_xlabel('Commanded speed (m/s)')
a2.set_ylabel('Minimum wall clearance (m)')
a2.set_title('Safety margin (dotted: 0.3 m)')
a2.grid(alpha=0.3)

out = os.path.join(media_dir, 'lap_time_vs_speed.png')

fig.savefig(out, dpi=110, bbox_inches='tight')
plt.close(fig)

print("\nGraph saved:", out)
print("Speeds included:", speeds)