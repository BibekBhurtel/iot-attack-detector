import unittest

from detector import count_per_window, find_alerts


class DetectorTest(unittest.TestCase):
    def test_flood_is_flagged(self):
        packets = [(t, "a") for t in range(0, 30, 5)]
        packets += [(t, "b") for t in range(0, 30, 5)]
        packets += [(10 + i / 20, "c") for i in range(100)]
        alerts, _ = find_alerts(count_per_window(packets, 10), 5, 20)
        self.assertEqual(alerts, [(1, "c", 100)])

    def test_normal_traffic_is_quiet(self):
        packets = [(t, "a") for t in range(0, 60, 3)]
        alerts, _ = find_alerts(count_per_window(packets, 10), 5, 20)
        self.assertEqual(alerts, [])


if __name__ == "__main__":
    unittest.main()
