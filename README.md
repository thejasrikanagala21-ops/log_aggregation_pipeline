# Production-Style Log Analysis Pipeline with False-Positive-Aware Anomaly Detection

*A collaborative Site Reliability Engineering (SRE) and Observability project engineered by G. Varun Sai Kumar and Theja Sri Kanagala.*

## 1. Motivation
In distributed microservice architectures, millions of log lines are generated every hour. Raw logs are useless without aggregation, and naive alerting leads to severe alert fatigue for on-call engineers. This project builds a production-style log ingestion and analytics pipeline from scratch. It solves the challenge of parsing heterogeneous log formats (Apache and JSON), aggregates them efficiently, and implements a robust anomaly detection engine designed specifically to filter out false positives.

## 2. Architecture
The pipeline is modular and draws inspiration from industry-standard observability stacks (ELK, Splunk, Datadog):
* **Synthetic Data Generator:** Simulates 100,000+ realistic log lines, injecting routine traffic, latency spikes, hard outages, and malformed data.
* **Ingestion & Parsing Engine:** Safely parses Apache access logs via Regex and structured JSON logs. It implements strict exception handling to reject and count malformed logs without crashing the pipeline.
* **Hash-Based Aggregation:** Uses Python's `defaultdict` to index logs by service and time-window in near O(N) time complexity, calculating request volumes, error rates, and average latencies.
* **Anomaly Detection Engine:** Evaluates aggregated time-series data against configurable SLA thresholds.
* **Visualization Engine:** Uses `pandas` and `matplotlib` to generate operational dashboards (Heatmaps, Latency Trends, Anomaly Overlays).

## 3. False Positive Reduction Strategy
A core SRE principle is reducing noisy alerts. Our anomaly detector implements a two-stage filter:
1. **Minimum Traffic Threshold:** Prevents a single failing request during a low-traffic window from triggering a 100% error rate alert.
2. **Sustained Interval Requirement:** Requires a threshold breach (e.g., > 500ms latency) to persist across *multiple consecutive time windows* before firing an alert. This successfully ignores transient network blips while catching sustained service degradation.

## 4. Results & Visualization
Running the pipeline against a generated dataset of 100,000 logs successfully identifies synthetic outages while ignoring injected transient noise. The pipeline generates three core artifacts:
* `docs/traffic_heatmap.png`: For spotting cascading service failures.
* `docs/latency_trend.png`: For identifying performance degradation.
* `docs/anomaly_overlay.png`: A time-series chart explicitly marking where the False-Positive-Aware engine triggered actionable alerts.

## 5. Tools & Technologies
* **Language:** Python 3.10+
* **Data Processing:** `pandas`, `collections.defaultdict`
* **Visualization:** `matplotlib`
* **File I/O:** `json`, standard `logging`, `glob`
* **Concepts:** Time-window analytics, Hash-map aggregation, Regex parsing, Statistical anomaly detection.

## 6. Rubrik Relevance
This project demonstrates production-style log ingestion, metric aggregation, anomaly surfacing, malformed-data resilience, and operational observability workflows aligned with modern Site Reliability Engineering practices.