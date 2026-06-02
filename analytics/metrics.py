"""
Global Metrics Summary Module
Computes high-level operational summaries from aggregated time-window data.
Useful for generating executive service-level reports.
"""
from typing import Dict, Tuple, Any

def compute_global_summary(aggregated_data: Dict[Tuple[str, str], Dict[str, Any]]) -> Dict[str, Any]:
    """
    Computes global totals and identifies top failing services across all time windows.
    
    Args:
        aggregated_data (Dict): Output from LogAggregator.
        
    Returns:
        Dict: A summary dictionary of global metrics.
    """
    if not aggregated_data:
        return {"error": "No data provided"}

    total_requests = 0
    total_errors = 0
    service_stats = {}

    for (service, _), metrics in aggregated_data.items():
        reqs = metrics.get("request_volume", 0)
        errs = int(reqs * (metrics.get("error_rate", 0.0) / 100))
        
        total_requests += reqs
        total_errors += errs
        
        if service not in service_stats:
            service_stats[service] = {"requests": 0, "errors": 0}
            
        service_stats[service]["requests"] += reqs
        service_stats[service]["errors"] += errs

    # Compute global error rate
    global_error_rate = round((total_errors / total_requests * 100), 2) if total_requests > 0 else 0.0

    # Calculate error rates per service to find the worst performer
    for service, stats in service_stats.items():
        stats["error_rate"] = round((stats["errors"] / stats["requests"] * 100), 2) if stats["requests"] > 0 else 0.0

    # Sort services by highest error rate
    sorted_services = sorted(service_stats.items(), key=lambda x: x[1]["error_rate"], reverse=True)

    return {
        "total_requests": total_requests,
        "total_errors": total_errors,
        "global_error_rate_pct": global_error_rate,
        "most_impacted_services": [{"service": k, "error_rate": v["error_rate"]} for k, v in sorted_services[:3]]
    }

if __name__ == "__main__":
    # Local execution test
    mock_data = {
        ("auth-api", "window1"): {"request_volume": 1000, "error_rate": 5.0},
        ("auth-api", "window2"): {"request_volume": 1000, "error_rate": 10.0},
        ("payment-db", "window1"): {"request_volume": 5000, "error_rate": 0.1},
    }
    
    summary = compute_global_summary(mock_data)
    print("Global Summary:")
    for k, v in summary.items():
        print(f"{k}: {v}")