"""
Unit tests for the Hash-Based Aggregation Engine.
Verifies correct computation of request volumes, error rates, and averages over time windows.
"""
import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../analytics')))
from aggregator import LogAggregator

class TestAggregator(unittest.TestCase):

    def test_time_window_aggregation(self):
        logs = [
            {"timestamp": "2026-06-03T10:01:15", "service": "db-tier", "status": "success", "latency_ms": 10.0},
            {"timestamp": "2026-06-03T10:03:45", "service": "db-tier", "status": "error", "latency_ms": 50.0},
            {"timestamp": "2026-06-03T10:04:10", "service": "db-tier", "status": "success", "latency_ms": 15.0},
        ]
        
        aggregator = LogAggregator(window_minutes=5)
        results = aggregator.aggregate(logs)
        
        # All 3 logs should fall into the 10:00:00 bucket
        key = ("db-tier", "2026-06-03T10:00:00")
        
        self.assertIn(key, results)
        metrics = results[key]
        self.assertEqual(metrics["request_volume"], 3)
        # 1 error out of 3 requests = 33.33%
        self.assertAlmostEqual(metrics["error_rate"], 33.33, places=2)
        # (10 + 50 + 15) / 3 = 25.0 ms
        self.assertEqual(metrics["avg_latency_ms"], 25.0)

if __name__ == '__main__':
    unittest.main()