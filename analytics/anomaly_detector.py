"""
Anomaly Detection Engine Module
Identifies statistical anomalies in aggregated log data (error spikes, latency bursts).
Implements a False Positive Reduction Layer by requiring sustained threshold breaches.
"""
import logging
from collections import defaultdict
from typing import Dict, Any, Tuple, List

logger = logging.getLogger("AnomalyDetector")

class AnomalyDetector:
    def __init__(self, thresholds: Dict[str, float], min_sustained_intervals: int = 2, min_traffic: int = 10):
        """
        Initializes the detector with false-positive reduction configurations.
        
        Args:
            thresholds (Dict): Cutoff values. e.g., {'max_error_rate': 5.0, 'max_latency_ms': 500.0}
            min_sustained_intervals (int): Required consecutive failing intervals to trigger an alert.
            min_traffic (int): Minimum request volume to evaluate. Prevents 1 failed request out of 1 
                               from triggering a 100% error rate anomaly.
        """
        self.thresholds = thresholds
        self.min_sustained_intervals = min_sustained_intervals
        self.min_traffic = min_traffic

    def detect(self, aggregated_data: Dict[Tuple[str, str], Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Scans aggregated time-series data for actionable anomalies.
        """
        anomalies = []
        
        # Group data by service and sort by time to evaluate the time series
        service_timeseries = defaultdict(list)
        for (service, time_bucket), metrics in aggregated_data.items():
            service_timeseries[service].append((time_bucket, metrics))
            
        for service, series in service_timeseries.items():
            # Sort chronologically
            series.sort(key=lambda x: x[0])
            
            consecutive_errors = 0
            consecutive_latency = 0
            
            for time_bucket, metrics in series:
                req_vol = metrics.get("request_volume", 0)
                err_rate = metrics.get("error_rate", 0.0)
                latency = metrics.get("avg_latency_ms", 0.0)
                
                # 1. Skip evaluation if traffic is too low (False Positive Reduction)
                if req_vol < self.min_traffic:
                    consecutive_errors = 0
                    consecutive_latency = 0
                    continue
                    
                # 2. Evaluate Error Rate Spike
                if err_rate >= self.thresholds.get("max_error_rate", 5.0):
                    consecutive_errors += 1
                    if consecutive_errors >= self.min_sustained_intervals:
                        anomalies.append({
                            "service": service,
                            "time": time_bucket,
                            "type": "SUSTAINED_ERROR_SPIKE",
                            "value": err_rate,
                            "threshold": self.thresholds.get("max_error_rate"),
                            "message": f"Error rate sustained at {err_rate}% for {consecutive_errors} intervals."
                        })
                else:
                    consecutive_errors = 0
                    
                # 3. Evaluate Latency Spike
                if latency >= self.thresholds.get("max_latency_ms", 500.0):
                    consecutive_latency += 1
                    if consecutive_latency >= self.min_sustained_intervals:
                        anomalies.append({
                            "service": service,
                            "time": time_bucket,
                            "type": "SUSTAINED_LATENCY_SPIKE",
                            "value": latency,
                            "threshold": self.thresholds.get("max_latency_ms"),
                            "message": f"Latency sustained at {latency}ms for {consecutive_latency} intervals."
                        })
                else:
                    consecutive_latency = 0

        return anomalies

if __name__ == "__main__":
    # Local execution test demonstrating false positive reduction
    mock_data = {
        # Interval 1: Spike (Ignored - not sustained)
        ("auth-api", "2026-06-03T10:00:00"): {"request_volume": 100, "error_rate": 10.0, "avg_latency_ms": 100},
        # Interval 2: Recovers (Resets counter)
        ("auth-api", "2026-06-03T10:05:00"): {"request_volume": 100, "error_rate": 1.0, "avg_latency_ms": 100},
        # Interval 3 & 4: Sustained Spike (Triggers Alert)
        ("auth-api", "2026-06-03T10:10:00"): {"request_volume": 100, "error_rate": 25.0, "avg_latency_ms": 100},
        ("auth-api", "2026-06-03T10:15:00"): {"request_volume": 100, "error_rate": 30.0, "avg_latency_ms": 100},
        # Interval 5: 100% Error rate but only 2 requests (Ignored - low traffic / noise reduction)
        ("auth-api", "2026-06-03T10:20:00"): {"request_volume": 2, "error_rate": 100.0, "avg_latency_ms": 100},
    }
    
    detector = AnomalyDetector(thresholds={'max_error_rate': 5.0, 'max_latency_ms': 500.0})
    detected = detector.detect(mock_data)
    
    print(f"Anomalies Detected: {len(detected)}")
    for a in detected:
        print(a)