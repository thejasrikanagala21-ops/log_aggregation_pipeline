"""
Synthetic Log Generator Module
Generates 100,000+ lines of realistic Apache and JSON logs.
Injects normal traffic, latency spikes, error bursts, and malformed entries.
"""
import os
import random
import json
from datetime import datetime, timedelta

def generate_logs(num_entries=100000):
    print(f"Generating {num_entries} synthetic logs...")
    
    # Setup directories
    os.makedirs("data/apache_logs", exist_ok=True)
    os.makedirs("data/json_logs", exist_ok=True)
    
    apache_file = open("data/apache_logs/access.log", "w")
    json_file = open("data/json_logs/services.json", "w")
    
    start_time = datetime(2026, 6, 3, 10, 0, 0)
    
    # Outage / Spike windows
    outage_start = start_time + timedelta(minutes=45)
    outage_end = start_time + timedelta(minutes=55)
    
    for i in range(num_entries):
        # Time progression
        current_time = start_time + timedelta(seconds=(i * 0.05)) # ~1.4 hours of data
        time_str_apache = current_time.strftime("%d/%b/%Y:%H:%M:%S +0000")
        time_str_json = current_time.isoformat() + "+00:00"
        
        # Inject an outage / anomaly window
        if outage_start <= current_time <= outage_end:
            status = 500 if random.random() < 0.8 else 200 # 80% error rate
            latency = random.randint(500, 2000) # Latency spike
        else:
            status = 200 if random.random() < 0.95 else random.choice([400, 401, 404, 500])
            latency = random.randint(20, 150)
            
        # Inject malformed data (~0.5%)
        if random.random() < 0.005:
            if random.random() < 0.5:
                apache_file.write(f"MALFORMED_LINE_AT_{current_time}\n")
            else:
                json_file.write('{"broken": "json", "timestamp": \n')
            continue

        # Write Apache Log (web-frontend)
        if random.random() < 0.5:
            endpoint = random.choice(["/api/v1/users", "/login", "/home"])
            apache_file.write(f'192.168.1.{random.randint(1,255)} - - [{time_str_apache}] "GET {endpoint} HTTP/1.1" {status} {latency}\n')
        # Write JSON Log (auth-api, payment-db)
        else:
            service = random.choice(["auth-api", "payment-db"])
            endpoint = "/auth" if service == "auth-api" else "/query"
            log_entry = {
                "timestamp": time_str_json,
                "service": service,
                "endpoint": endpoint,
                "status_code": status,
                "latency_ms": latency
            }
            json_file.write(json.dumps(log_entry) + "\n")

    apache_file.close()
    json_file.close()
    print("Log generation complete. Files saved to data/apache_logs/ and data/json_logs/")

if __name__ == "__main__":
    generate_logs(100000)