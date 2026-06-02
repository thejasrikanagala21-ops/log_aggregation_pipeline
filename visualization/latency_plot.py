"""
Latency Trend Visualization Module
Generates a time-series line chart tracking the average latency of services over time.
Essential for identifying performance degradation before it becomes an outage.
"""
import pandas as pd
import matplotlib.pyplot as plt
import os
from typing import Dict, Tuple, Any

def generate_latency_trend(
    aggregated_data: Dict[Tuple[str, str], Dict[str, Any]], 
    output_path: str = "docs/latency_trend.png"
):
    """
    Generates and saves a line chart tracking average latency over time.
    
    Args:
        aggregated_data (Dict): Output from LogAggregator.
        output_path (str): File path to save the generated PNG.
    """
    if not aggregated_data:
        print("No data available to generate latency trend.")
        return

    # Convert the aggregated dictionary into a Pandas DataFrame
    records = []
    for (service, time_bucket), metrics in aggregated_data.items():
        records.append({
            "service": service,
            "time": time_bucket,
            "avg_latency": metrics.get("avg_latency_ms", 0.0)
        })
        
    df = pd.DataFrame(records)
    
    # Ensure time is a proper datetime object and sort it
    df['time'] = pd.to_datetime(df['time'])
    df = df.sort_values('time')
    
    # Pivot the data: Rows = Time, Columns = Services, Values = Latency
    pivot_df = df.pivot(index="time", columns="service", values="avg_latency").fillna(0)
    
    # Plotting using matplotlib
    fig, ax = plt.subplots(figsize=(12, 6))
    
    # Plot each service as a line
    for service_column in pivot_df.columns:
        ax.plot(pivot_df.index, pivot_df[service_column], marker='o', linestyle='-', linewidth=2, label=service_column)
    
    # Formatting the plot
    ax.set_title("Service Latency Trends Over Time", fontsize=14, pad=15)
    ax.set_xlabel("Time", fontsize=12)
    ax.set_ylabel("Average Latency (ms)", fontsize=12)
    
    # Format x-axis to show readable time labels
    ax.set_xticks(pivot_df.index)
    ax.set_xticklabels([t.strftime('%H:%M') for t in pivot_df.index], rotation=45, ha='right')
    
    # Add a grid for readability and a legend
    ax.grid(True, linestyle='--', alpha=0.7)
    ax.legend(title="Services", bbox_to_anchor=(1.05, 1), loc='upper left')
    
    plt.tight_layout()
    
    # Ensure output directory exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()
    
    print(f"Latency trend chart successfully saved to {output_path}")

if __name__ == "__main__":
    # Local execution test with mock data
    mock_data = {
        ("web-frontend", "2026-06-03T10:00:00"): {"avg_latency_ms": 45.5},
        ("web-frontend", "2026-06-03T10:05:00"): {"avg_latency_ms": 48.2},
        ("web-frontend", "2026-06-03T10:10:00"): {"avg_latency_ms": 250.0}, # Spike!
        ("database-tier", "2026-06-03T10:00:00"): {"avg_latency_ms": 12.0},
        ("database-tier", "2026-06-03T10:05:00"): {"avg_latency_ms": 15.0},
        ("database-tier", "2026-06-03T10:10:00"): {"avg_latency_ms": 14.5},
    }
    generate_latency_trend(mock_data, output_path="docs/test_latency.png")