"""
Anomaly Overlay Visualization Module
Generates a time-series line chart of error rates and overlays explicit markers
where the Anomaly Detection Engine triggered a persistent alert.
"""
import pandas as pd
import matplotlib.pyplot as plt
import os
from typing import Dict, Tuple, Any, List

def generate_anomaly_overlay(
    aggregated_data: Dict[Tuple[str, str], Dict[str, Any]], 
    anomalies: List[Dict[str, Any]],
    output_path: str = "docs/anomaly_overlay.png"
):
    """
    Generates and saves a chart overlaying detected anomalies on top of error rates.
    
    Args:
        aggregated_data (Dict): Output from LogAggregator.
        anomalies (List): Output from AnomalyDetector.
        output_path (str): File path to save the generated PNG.
    """
    if not aggregated_data:
        print("No data available to generate anomaly overlay.")
        return

    # Convert aggregated data into a DataFrame
    records = []
    for (service, time_bucket), metrics in aggregated_data.items():
        records.append({
            "service": service,
            "time": time_bucket,
            "error_rate": metrics.get("error_rate", 0.0)
        })
        
    df = pd.DataFrame(records)
    df['time'] = pd.to_datetime(df['time'])
    df = df.sort_values('time')
    
    # Pivot for plotting
    pivot_df = df.pivot(index="time", columns="service", values="error_rate").fillna(0)
    
    fig, ax = plt.subplots(figsize=(12, 6))
    
    # Plot the base error rates
    for service_column in pivot_df.columns:
        ax.plot(pivot_df.index, pivot_df[service_column], linestyle='-', linewidth=1.5, alpha=0.6, label=service_column)

    # Highlight anomalies
    anomaly_x = []
    anomaly_y = []
    
    for anomaly in anomalies:
        if anomaly["type"] == "SUSTAINED_ERROR_SPIKE":
            a_time = pd.to_datetime(anomaly["time"])
            a_service = anomaly["service"]
            a_val = anomaly["value"]
            
            # Ensure the anomaly point exists in our timeframe
            if a_time in pivot_df.index and a_service in pivot_df.columns:
                anomaly_x.append(a_time)
                anomaly_y.append(a_val)
                # Add text annotation
                ax.annotate(
                    f"ALERT: {a_service}", 
                    (a_time, a_val),
                    xytext=(10, 10), 
                    textcoords='offset points',
                    fontsize=9,
                    color='red',
                    arrowprops=dict(arrowstyle="->", color='red')
                )

    # Scatter plot the specific anomaly trigger points
    if anomaly_x:
        ax.scatter(anomaly_x, anomaly_y, color='red', s=100, zorder=5, label='Anomaly Trigger')

    # Formatting
    ax.set_title("Service Error Rates with Anomaly Detection Overlay", fontsize=14, pad=15)
    ax.set_xlabel("Time", fontsize=12)
    ax.set_ylabel("Error Rate (%)", fontsize=12)
    ax.set_xticks(pivot_df.index)
    ax.set_xticklabels([t.strftime('%H:%M') for t in pivot_df.index], rotation=45, ha='right')
    ax.grid(True, linestyle='--', alpha=0.4)
    
    # Clean up legend
    handles, labels = ax.get_legend_handles_labels()
    by_label = dict(zip(labels, handles))
    ax.legend(by_label.values(), by_label.keys(), bbox_to_anchor=(1.05, 1), loc='upper left')
    
    plt.tight_layout()
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()
    
    print(f"Anomaly overlay chart successfully saved to {output_path}")

if __name__ == "__main__":
    # Local execution test with mock data
    mock_data = {
        ("auth-api", "2026-06-03T10:00:00"): {"error_rate": 2.0},
        ("auth-api", "2026-06-03T10:05:00"): {"error_rate": 2.5},
        ("auth-api", "2026-06-03T10:10:00"): {"error_rate": 35.0},
        ("auth-api", "2026-06-03T10:15:00"): {"error_rate": 40.0},
    }
    mock_anomalies = [
        {"service": "auth-api", "time": "2026-06-03T10:15:00", "type": "SUSTAINED_ERROR_SPIKE", "value": 40.0}
    ]
    generate_anomaly_overlay(mock_data, mock_anomalies, output_path="docs/test_anomaly_overlay.png")