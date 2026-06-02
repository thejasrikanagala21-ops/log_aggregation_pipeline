"""
JSON Log Parser Module
Parses structured JSON logs natively emitted by modern microservices.
Validates the presence of required observability fields and rejects malformed entries.
"""
import json
from typing import Dict, Any, Optional

def parse_json_line(line: str) -> Optional[Dict[str, Any]]:
    """
    Parses a single line of JSON log into a structured observability dictionary.
    
    Args:
        line (str): Raw JSON log line.
        
    Returns:
        Optional[Dict[str, Any]]: Structured log data, or None if malformed/incomplete.
    """
    if not line.strip():
        return None

    try:
        data = json.loads(line)
        
        # Enforce strict schema validation for our observability pipeline
        required_keys = {"timestamp", "service", "endpoint", "status_code", "latency_ms"}
        if not required_keys.issubset(data.keys()):
            return None
            
        status_code = int(data["status_code"])
            
        return {
            "timestamp": str(data["timestamp"]),
            "service": str(data["service"]),
            "endpoint": str(data["endpoint"]),
            "status_code": status_code,
            "status": "error" if status_code >= 400 else "success",
            "latency_ms": float(data["latency_ms"])
        }
        
    except (json.JSONDecodeError, ValueError, TypeError):
        # Catch malformed JSON or type casting errors (e.g., latency_ms is a string that can't be float)
        return None

if __name__ == "__main__":
    # Local execution test
    sample_json = '{"timestamp": "2026-06-03T03:25:29+05:30", "service": "auth-api", "endpoint": "/login", "status_code": 500, "latency_ms": 145.2}'
    bad_json = '{"timestamp": "2026-06-03", "service": "auth-api"}' # Missing required fields
    invalid_json = '{timestamp: "2026", "service": "auth"}' # Invalid JSON syntax
    
    print("Valid JSON parsing:", parse_json_line(sample_json))
    print("Incomplete JSON parsing:", parse_json_line(bad_json))
    print("Invalid JSON syntax:", parse_json_line(invalid_json))