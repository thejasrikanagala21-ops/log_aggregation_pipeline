"""
Apache Log Parser Module
Uses regular expressions to parse standard/extended Apache access logs.
Gracefully handles malformed entries without crashing, returning None for rejection counting.
"""
import re
from datetime import datetime
from typing import Dict, Any, Optional

# Regex to capture: IP - - [Timestamp] "Method Endpoint Protocol" StatusCode Latency
# Note: For observability, we treat the final number as latency in ms rather than bytes transferred.
APACHE_LOG_REGEX = re.compile(
    r'^(?P<ip>\S+) \S+ \S+ \[(?P<timestamp>[\w:/]+\s[+\-]\d{4})\] '
    r'"(?P<method>\S+) (?P<endpoint>\S+)\s*(?P<protocol>[^"]+)?" '
    r'(?P<status_code>\d{3}) (?P<latency>\d+)$'
)

def parse_apache_line(line: str, default_service: str = "web-frontend") -> Optional[Dict[str, Any]]:
    """
    Parses a single line of an Apache log into a structured observability dictionary.
    
    Args:
        line (str): Raw log line.
        default_service (str): The service name to assign to these logs.
        
    Returns:
        Optional[Dict[str, Any]]: Structured log data, or None if malformed.
    """
    if not line.strip():
        return None

    match = APACHE_LOG_REGEX.match(line.strip())
    if not match:
        return None
        
    data = match.groupdict()
    
    try:
        # Convert Apache timestamp to standard ISO 8601 format
        # Example: 03/Jun/2026:03:25:29 +0530
        dt_obj = datetime.strptime(data['timestamp'], "%d/%b/%Y:%H:%M:%S %z")
        
        status_code = int(data['status_code'])
        
        return {
            "timestamp": dt_obj.isoformat(),
            "service": default_service,
            "endpoint": data['endpoint'],
            "status_code": status_code,
            "status": "error" if status_code >= 400 else "success",
            "latency_ms": float(data['latency'])
        }
    except ValueError:
        # Catch datetime parsing errors or float casting errors (malformed data)
        return None

if __name__ == "__main__":
    # Local execution test
    sample_log = '192.168.1.10 - - [03/Jun/2026:03:25:29 +0530] "GET /api/v1/users HTTP/1.1" 200 120'
    bad_log = '192.168.1.10 - - [BAD_DATE] "GET /api HTTP/1.1" 200 string'
    
    print("Valid log parsing:", parse_apache_line(sample_log))
    print("Malformed log parsing:", parse_apache_line(bad_log))