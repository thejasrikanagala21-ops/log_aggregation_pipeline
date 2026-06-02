"""
Ingestion Engine Module
Orchestrates reading log files from disk, routing them to the appropriate parsers,
and aggregating valid records while tracking malformed data metrics.
"""
import os
import glob
import logging
from typing import List, Dict, Any

# Import our modular parsers
from .apache_parser import parse_apache_line
from .json_parser import parse_json_line

logger = logging.getLogger("IngestionEngine")

class IngestionEngine:
    def __init__(self):
        """Initializes the ingestion engine and sets up tracking metrics."""
        self.metrics = {
            "total_lines_read": 0,
            "parsed_successfully": 0,
            "malformed_lines": 0
        }

    def process_directory(self, directory_path: str, file_pattern: str, parser_type: str) -> List[Dict[str, Any]]:
        """
        Scans a directory for files matching a pattern and processes them.
        
        Args:
            directory_path (str): The folder containing logs.
            file_pattern (str): Glob pattern (e.g., '*.log', '*.json').
            parser_type (str): 'apache' or 'json'.
            
        Returns:
            List[Dict[str, Any]]: A flattened list of all successfully parsed log records.
        """
        parsed_data = []
        search_pattern = os.path.join(directory_path, file_pattern)
        files = glob.glob(search_pattern)
        
        if not files:
            logger.warning(f"No files found matching {search_pattern}")
            return parsed_data

        for file_path in files:
            logger.info(f"Ingesting file: {file_path}")
            parsed_data.extend(self._process_file(file_path, parser_type))
            
        return parsed_data

    def _process_file(self, file_path: str, parser_type: str) -> List[Dict[str, Any]]:
        """Reads a single file line-by-line and applies the specified parser."""
        valid_records = []
        
        # Select the appropriate parsing strategy
        if parser_type.lower() == 'apache':
            parse_func = parse_apache_line
        elif parser_type.lower() == 'json':
            parse_func = parse_json_line
        else:
            logger.error(f"Unsupported parser type configured: {parser_type}")
            return []

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                for line_number, line in enumerate(f, start=1):
                    # Skip empty lines
                    if not line.strip():
                        continue
                        
                    self.metrics["total_lines_read"] += 1
                    
                    # Call the parser
                    parsed_record = parse_func(line)
                    
                    if parsed_record:
                        valid_records.append(parsed_record)
                        self.metrics["parsed_successfully"] += 1
                    else:
                        self.metrics["malformed_lines"] += 1
                        # Log a sample of malformed lines to help operations debug
                        if self.metrics["malformed_lines"] <= 3:
                            logger.debug(f"Malformed line detected in {os.path.basename(file_path)} at line {line_number}")
                            
        except IOError as e:
            logger.error(f"Failed to read log file {file_path}: {e}")
            
        return valid_records

    def get_ingestion_metrics(self) -> Dict[str, int]:
        """Returns the operational metrics for the ingestion run."""
        return self.metrics

if __name__ == "__main__":
    # Local execution test
    logging.basicConfig(level=logging.INFO)
    engine = IngestionEngine()
    print("Ingestion Engine initialized successfully.")