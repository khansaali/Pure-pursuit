import csv
import glob
import os
import statistics as st

print('| run | laps | mean lap (s) | best (s) | std (s) | avg speed (m/s) | collisions | min clearance (m) |')
print('|---|---|---|---|---|---|---|---|')
for path in sorted(glob.glob(os.path.expanduser('~/ftg_racer/results/*.csv'))):
    try:
        rows = list(csv.DictReader(open(path)))
        flying = rows[1:] if len(rows) > 1 else rows       # drop lap 1 (standing start)
        t = [float(r['lap_time_sim_s']) for r in flying]
        clear = [float(r['min_clearance_m']) for r in rows if r.get('min_clearance_m')]
        print(f"| {os.path.basename(path)[:-4]} | {len(rows)} | {st.mean(t):.2f} | {min(t):.2f} | "
              f"{(st.pstdev(t) if len(t) > 1 else 0):.2f} | "
              f"{st.mean(float(r['avg_speed_mps']) for r in flying):.2f} | "
              f"{sum(int(r['collisions']) for r in rows)} | {min(clear) if clear else float('nan'):.2f} |")
    except (KeyError, ValueError, StopIteration):
        print(f'| {os.path.basename(path)[:-4]} | (skipped: unreadable header) | | | | | | |')