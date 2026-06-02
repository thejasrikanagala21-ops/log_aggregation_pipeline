"""
Log Aggregation and Anomaly Detection Pipeline Orchestrator
Ties together Ingestion, Aggregation, Detection, and Visualization.
"""
import logging
from ingestion.ingestion_engine import IngestionEngine
from analytics.aggregator import LogAggregator
from analytics.anomaly_detector import AnomalyDetector
from analytics.metrics import compute_global_summary
from visualization.heatmap import generate_traffic_heatmap
from visualization.latency_plot import generate_latency_trend
from visualization.anomaly_plot import generate_anomaly_overlay

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger("PipelineOrchestrator")

def run_pipeline():
    logger.info("Starting Log Analytics Pipeline...")

    # 1. INGESTION
    engine = IngestionEngine()
    apache_logs = engine.process_directory("data/apache_logs", "*.log", "apache")
    json_logs = engine.process_directory("data/json_logs", "*.json", "json")
    all_logs = apache_logs + json_logs
    
    logger.info(f"Ingestion Metrics: {engine.get_ingestion_metrics()}")

    # 2. AGGREGATION (5-minute windows)
    aggregator = LogAggregator(window_minutes=5)
    aggregated_data = aggregator.aggregate(all_logs)
    
    # 3. GLOBAL METRICS
    summary = compute_global_summary(aggregated_data)
    logger.info(f"Global Summary: {summary}")

    # 4. ANOMALY DETECTION
    # Thresholds: 5% error rate or 400ms latency, sustained for 2 intervals (10 mins)
    detector = AnomalyDetector(thresholds={'max_error_rate': 5.0, 'max_latency_ms': 400.0})
    anomalies = detector.detect(aggregated_data)
    
    logger.warning(f"Detected {len(anomalies)} persistent anomalies!")
    for a in anomalies:
        logger.warning(f"ANOMALY: {a}")

    # 5. VISUALIZATION
    logger.info("Generating operational dashboards...")
    generate_traffic_heatmap(aggregated_data, metric="request_volume", output_path="docs/traffic_heatmap.png")
    generate_latency_trend(aggregated_data, output_path="docs/latency_trend.png")
    generate_anomaly_overlay(aggregated_data, anomalies, output_path="docs/anomaly_overlay.png")
    
    logger.info("Pipeline execution complete. Dashboards saved to docs/ directory.")

if __name__ == "__main__":
    run_pipeline()