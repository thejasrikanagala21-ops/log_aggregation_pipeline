"""
Heatmap Visualization Module
Generates a heatmap of request volume or error rates across services and time windows.
Useful for spotting cascading failures or isolated service traffic spikes.
"""
import pandas as pd
import matplotlib.pyplot as plt
import os
from typing import Dict, Tuple, Any

def generate_traffic_heatmap(
    aggregated_data: Dict[Tuple[str, str], Dict[str, Any]], 
    metric: str = "request_volume",
    output_path: str = "docs/traffic_heatmap.png"
):
    """
    Generates and saves a heatmap from the aggregated data.
    
    Args:
        aggregated_data (Dict): Output from LogAggregator.
        metric (str): The metric to plot ('request_volume', 'error_rate', 'avg_latency_ms').
        output_path (str): File path to save the generated PNG.
    """
    if not aggregated_data:
        print("No data available to generate heatmap.")
        return

    # Convert the dictionary tuple keys into a Pandas DataFrame
    records = []
    for (service, time_bucket), metrics in aggregated_data.items():
        records.append({
            "service": service,
            "time": time_bucket,
            "value": metrics.get(metric, 0)
        })
        
    df = pd.DataFrame(records)
    
    # Format the time column to be more readable (HH:MM)
    try:
        df['time'] = pd.to_datetime(df['time']).dt.strftime('%H:%M')
    except Exception:
        pass # Fallback to raw string if parsing fails
        
    # Pivot the data: Rows = Services, Columns = Time, Values = Metric
    pivot_df = df.pivot(index="service", columns="time", values="value").fillna(0)
    
    # Plotting using matplotlib
    fig, ax = plt.subplots(figsize=(10, 6))
    cax = ax.matshow(pivot_df, cmap="YlOrRd", aspect="auto")
    fig.colorbar(cax, label=metric.replace("_", " ").title())
    
    # Set axis labels
    ax.set_xticks(range(len(pivot_df.columns)))
    ax.set_xticklabels(pivot_df.columns, rotation=45, ha="left")
    ax.set_yticks(range(len(pivot_df.index)))
    ax.set_yticklabels(pivot_df.index)
    
    ax.set_title(f"Service Activity Heatmap ({metric.replace('_', ' ').title()})", pad=20)
    ax.set_xlabel("Time Window")
    ax.set_ylabel("Service")
    
    plt.tight_layout()
    
    # Ensure output directory exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    plt.savefig(output_path, dpi=300)
    plt.close()
    
    print(f"Heatmap successfully saved to {output_path}")

if __name__ == "__main__":
    # Local execution test with mock data
    mock_data = {
        ("auth-api", "2026-06-03T10:00:00"): {"request_volume": 150},
        ("auth-api", "2026-06-03T10:05:00"): {"request_volume": 1200}, # Spike
        ("payment-db", "2026-06-03T10:00:00"): {"request_volume": 300},
        ("payment-db", "2026-06-03T10:05:00"): {"request_volume": 310},
    }
    generate_traffic_heatmap(mock_data, metric="request_volume", output_path="docs/test_heatmap.png")