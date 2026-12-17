# IoT Attack Detector

A small Python tool that reads a Wireshark CSV export of IoT network traffic and flags
devices that send unusually many packets, a common sign of a flooding (DoS) attack.

## How it works
1. Packets are counted per source device in fixed time windows (default 10 s).
2. The alert limit is 5 times the median window count, and never below 20 packets.
3. Windows above the limit are reported and can be shown on a chart.

## Run it
    pip install -r requirements.txt
    python make_sample.py
    python detector.py sample_capture.csv --chart traffic.png
    python -m unittest

## Use your own capture
In Wireshark, set View > Time Display Format to "Seconds Since Beginning of Capture",
then choose File > Export Packet Dissections > As CSV.

![Traffic chart](traffic.png)

## Limitations
- The sample capture is synthetic, not from a real network.
- It only detects high-volume attacks; slow or stealthy attacks are missed.
- If most devices flood at once, the median rises and alerts can be missed.
- It trusts source addresses, which an attacker can spoof.

## Next steps
- Test on Cooja simulation captures.
- Learn the normal baseline from a separate clean capture.
