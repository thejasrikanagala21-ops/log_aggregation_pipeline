"""
Log Aggregation Engine Module
Uses hashmap-based indexing (defaultdict) to group parsed logs by service and time window.
Computes request volumes, error rates, and average latencies efficiently.
"""
from collections import defaultdict
from datetime import datetime, timedelta
from typing import List, Dict, Any, Tuple

class LogAggregator:
    def __init__(self, window_minutes: int = 5):
        """
        Initializes the aggregator.
        
        Args:
            window_minutes (int): The size of the time bucket in minutes.
        """
        self.window_minutes = window_minutes
        # Structure: {(service, time_bucket_str): {"req_count": 0, "err_count": 0, "total_latency": 0}}
        self.aggregated_data = defaultdict(lambda: {"req_count": 0, "err_count": 0, "total_latency": 0.0})

    def _round_time(self, dt: datetime) -> datetime:
        """Rounds down a datetime to the nearest configured time window."""
        discard = timedelta(
            minutes=dt.minute % self.window_minutes,
            seconds=dt.second,
            microseconds=dt.microsecond
        )
        return dt - discard

    def aggregate(self, parsed_logs: List[Dict[str, Any]]) -> Dict[Tuple[str, str], Dict[str, Any]]:
        """
        Aggregates raw log entries into time-windowed metrics.
        
        Args:
            parsed_logs (List[Dict]): The flattened list of parsed dictionaries.
            
        Returns:
            Dict: Aggregated metrics keyed by (service, time_bucket).
        """
        for log in parsed_logs:
            try:
                # Handle standard ISO format from our ingestion engine
                # Using fromisoformat requires cleaning the timezone or handling strictly, 
                # but standardizing to the first 19 chars handles basic ISO strings: 'YYYY-MM-DDTHH:MM:SS'
                dt_str = log["timestamp"][:19]
                dt = datetime.strptime(dt_str, "%Y-%m-%dT%H:%M:%S")
                time_bucket = self._round_time(dt).isoformat()
                
                key = (log["service"], time_bucket)
                
                self.aggregated_data[key]["req_count"] += 1
                self.aggregated_data[key]["total_latency"] += log["latency_ms"]
                if log["status"] == "error":
                    self.aggregated_data[key]["err_count"] += 1
                    
            except (ValueError, KeyError, TypeError):
                # Safely skip any structurally invalid records that slipped through
                continue
                
        return self._finalize_metrics()

    def _finalize_metrics(self) -> Dict[Tuple[str, str], Dict[str, Any]]:
        """Calculates final rates and averages from the raw counts."""
        final_metrics = {}
        for key, metrics in self.aggregated_data.items():
            req_count = metrics["req_count"]
            err_count = metrics["err_count"]
            total_latency = metrics["total_latency"]
            
            final_metrics[key] = {
                "request_volume": req_count,
                "error_rate": round((err_count / req_count) * 100, 2) if req_count > 0 else 0.0,
                "avg_latency_ms": round(total_latency / req_count, 2) if req_count > 0 else 0.0
            }
        return final_metrics

if __name__ == "__main__":
    # Local execution test
    sample_logs = [
        {"timestamp": "2026-06-03T10:05:12", "service": "auth-api", "status": "success", "latency_ms": 45.0},
        {"timestamp": "2026-06-03T10:05:45", "service": "auth-api", "status": "error", "latency_ms": 120.0},
        {"timestamp": "2026-06-03T10:12:00", "service": "auth-api", "status": "error", "latency_ms": 500.0},
    ]
    
    aggregator = LogAggregator(window_minutes=5)
    results = aggregator.aggregate(sample_logs)
    
    print("Aggregation Results:")
    for key, val in results.items():
        print(f"Service: {key[0]} | Window: {key[1]} | Metrics: {val}")