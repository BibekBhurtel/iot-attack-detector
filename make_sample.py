"""Create a synthetic capture: four normal sensors, one of which floods for 30 s."""
import csv
import random

random.seed(1)
nodes = [f"fe80::212:740{i}:{i}:{i}0{i}" for i in range(2, 6)]
rows = []
for node in nodes:
    t = random.uniform(0, 3)
    while t < 120:
        rows.append((t, node))
        t += random.uniform(2, 4)
# Node 5 floods the network between 60 s and 90 s.
rows += [(random.uniform(60, 90), nodes[-1]) for _ in range(600)]

with open("sample_capture.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["No.", "Time", "Source", "Destination", "Protocol", "Length", "Info"])
    for number, (t, source) in enumerate(sorted(rows), 1):
        writer.writerow([number, f"{t:.6f}", source, "fe80::1", "UDP", 80, "synthetic data"])
