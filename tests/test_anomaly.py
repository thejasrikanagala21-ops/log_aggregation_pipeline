"""
Unit tests for the Anomaly Detection Engine.
Verifies that the False Positive Reduction Layer correctly ignores noise 
and low-traffic spikes, but catches sustained degradation.
"""
import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../analytics')))
from anomaly_detector import AnomalyDetector

class TestAnomalyDetector(unittest.TestCase):

    def setUp(self):
        self.thresholds = {"max_error_rate": 5.0, "max_latency_ms": 500.0}
        self.detector = AnomalyDetector(
            thresholds=self.thresholds, 
            min_sustained_intervals=2, 
            min_traffic=50 # Require at least 50 requests to evaluate
        )

    def test_ignore_transient_spike(self):
        # Spike happens for 1 interval, then recovers. Should NOT trigger.
        data = {
            ("api", "T1"): {"request_volume": 100, "error_rate": 10.0, "avg_latency_ms": 100},
            ("api", "T2"): {"request_volume": 100, "error_rate": 1.0, "avg_latency_ms": 100},
        }
        anomalies = self.detector.detect(data)
        self.assertEqual(len(anomalies), 0)

    def test_ignore_low_traffic_noise(self):
        # 100% error rate, sustained for 2 intervals, BUT traffic is below minimum threshold.
        data = {
            ("api", "T1"): {"request_volume": 5, "error_rate": 100.0, "avg_latency_ms": 100},
            ("api", "T2"): {"request_volume": 5, "error_rate": 100.0, "avg_latency_ms": 100},
        }
        anomalies = self.detector.detect(data)
        self.assertEqual(len(anomalies), 0)

    def test_detect_sustained_outage(self):
        # High error rate, high traffic, sustained for 2 intervals. SHOULD trigger.
        data = {
            ("api", "T1"): {"request_volume": 100, "error_rate": 15.0, "avg_latency_ms": 100},
            ("api", "T2"): {"request_volume": 100, "error_rate": 20.0, "avg_latency_ms": 100},
        }
        anomalies = self.detector.detect(data)
        self.assertEqual(len(anomalies), 1)
        self.assertEqual(anomalies[0]["type"], "SUSTAINED_ERROR_SPIKE")

if __name__ == '__main__':
    unittest.main()