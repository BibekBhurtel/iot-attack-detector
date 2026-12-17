"""Flag devices that send unusually many packets in a Wireshark CSV export."""
import argparse
import csv
import statistics
import sys
from collections import Counter


def load_packets(path):
    """Return a list of (time_in_seconds, source) from a Wireshark CSV export."""
    with open(path, newline="", encoding="utf-8-sig", errors="replace") as f:
        reader = csv.DictReader(f)
        if not {"Time", "Source"} <= set(reader.fieldnames or []):
            raise ValueError("CSV needs 'Time' and 'Source' columns")
        # Frames such as 802.15.4 ACKs have no source address, so skip them.
        return [(float(row["Time"]), row["Source"]) for row in reader if row["Source"]]


def count_per_window(packets, window):
    """Count packets for each (source, window number) pair."""
    return Counter((source, int(time // window)) for time, source in packets)


def find_alerts(counts, factor, min_packets):
    """A window is suspicious if it is far above the typical (median) window."""
    if not counts:
        return [], 0
    limit = max(min_packets, factor * statistics.median(counts.values()))
    alerts = sorted(
        ((w, source, n) for (source, w), n in counts.items() if n > limit)
    )
    return alerts, limit


def save_chart(counts, window, limit, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    last = max(w for _, w in counts)
    times = [w * window for w in range(last + 1)]
    plt.figure(figsize=(10, 5))
    for source in sorted({s for s, _ in counts}):
        plt.plot(times, [counts[(source, w)] for w in range(last + 1)], label=source)
    plt.axhline(limit, linestyle="--", color="black", label="alert limit")
    plt.xlabel("Time (s)")
    plt.ylabel(f"Packets per {window:g} s")
    plt.title("IoT traffic by source device")
    plt.legend(fontsize=8)
    plt.tight_layout()
    plt.savefig(path, dpi=120)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture", help="Wireshark CSV export")
    parser.add_argument("--window", type=float, default=10, help="window size in seconds")
    parser.add_argument("--factor", type=float, default=5, help="times above the median")
    parser.add_argument("--min-packets", type=int, default=20, help="never alert at or below this")
    parser.add_argument("--chart", help="save a chart to this PNG file")
    args = parser.parse_args()
    if args.window <= 0:
        parser.error("--window must be greater than 0")

    try:
        packets = load_packets(args.capture)
    except (OSError, ValueError) as error:
        sys.exit(f"Could not read {args.capture}: {error}")
    if not packets:
        sys.exit("No packets with a source address found")

    counts = count_per_window(packets, args.window)
    alerts, limit = find_alerts(counts, args.factor, args.min_packets)

    print(f"Packets analysed: {len(packets)}")
    print(f"Alert limit: more than {limit:g} packets per {args.window:g} s")
    for w, source, n in alerts:
        print(f"ALERT {w * args.window:g}-{(w + 1) * args.window:g} s: {source} sent {n} packets")
    if not alerts:
        print("No suspicious traffic found")

    if args.chart:
        save_chart(counts, args.window, limit, args.chart)
        print(f"Chart saved to {args.chart}")


if __name__ == "__main__":
    main()
