"""
Unit tests for the Ingestion Engine Parsers.
Verifies correct extraction of metrics and safe rejection of malformed data.
"""
import unittest
import sys
import os

# Add the ingestion directory to the path for testing
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../ingestion')))
from apache_parser import parse_apache_line
from json_parser import parse_json_line

class TestParsers(unittest.TestCase):
    
    def test_apache_valid_line(self):
        line = '192.168.1.1 - - [03/Jun/2026:10:05:00 +0000] "GET /api/data HTTP/1.1" 200 145'
        result = parse_apache_line(line, "web-frontend")
        
        self.assertIsNotNone(result)
        self.assertEqual(result['service'], "web-frontend")
        self.assertEqual(result['status_code'], 200)
        self.assertEqual(result['status'], "success")
        self.assertEqual(result['latency_ms'], 145.0)

    def test_apache_malformed_line(self):
        # Missing quotes around the request, letters instead of latency numbers
        line = '192.168.1.1 - - [03/Jun/2026:10:05:00 +0000] GET /api HTTP/1.1 200 fast'
        self.assertIsNone(parse_apache_line(line))

    def test_json_valid_line(self):
        line = '{"timestamp": "2026-06-03T10:05:00", "service": "auth-api", "endpoint": "/login", "status_code": 500, "latency_ms": 300}'
        result = parse_json_line(line)
        
        self.assertIsNotNone(result)
        self.assertEqual(result['service'], "auth-api")
        self.assertEqual(result['status_code'], 500)
        self.assertEqual(result['status'], "error")
        self.assertEqual(result['latency_ms'], 300.0)

    def test_json_missing_fields(self):
        # Missing latency_ms
        line = '{"timestamp": "2026-06-03T10:05:00", "service": "auth-api", "status_code": 200}'
        self.assertIsNone(parse_json_line(line))

if __name__ == '__main__':
    unittest.main()