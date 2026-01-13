#!/usr/bin/env python3
"""
Log Analyzer Script
===================

Usage:
    python log_analyzer.py --file <path_to_log_file> [--report-type {json,text}]

"""

import os
import sys
import re
import json
import argparse
import logging
from collections import Counter
from typing import Dict, List, Tuple, Optional, Any

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

LOG_PATTERN = re.compile(
    r'(?P<ip>\S+) \S+ \S+ \[(?P<timestamp>.*?)\] '
    r'"(?P<method>\S+) (?P<path>\S+) (?P<protocol>\S+)" '
    r'(?P<status>\d{3}) (?P<size>\S+)'
)


class LogAnalyzer:

    def __init__(self, file_path: str):
        """
        Args:
            file_path (str): Absolute or relative path to the log file.
        """
        self.file_path = file_path
        self.stats: Dict[str, Any] = {
            "total_requests": 0,
            "errors_4xx": 0,
            "errors_5xx": 0,
            "top_error_ips": []
        }
        self.error_ips: List[str] = []

    def validate_file(self) -> None:
        if not os.path.exists(self.file_path):
            raise FileNotFoundError(f"Log file not found: {self.file_path}")
        if not os.access(self.file_path, os.R_OK):
            raise PermissionError(f"Permission denied for file: {self.file_path}")

    def parse_logs(self) -> None:

        logger.info(f"Starting analysis of {self.file_path}...")
        
        try:
            with open(self.file_path, 'r', encoding='utf-8', errors='ignore') as f:
                for line_num, line in enumerate(f, 1):
                    self._process_line(line, line_num)
            
            self._finalize_stats()
            logger.info("Analysis complete.")

        except Exception as e:
            logger.error(f"Error reading file: {e}")
            sys.exit(1)

    def _process_line(self, line: str, line_num: int) -> None:

        line = line.strip()
        if not line:
            return

        match = LOG_PATTERN.match(line)
        if match:
            data = match.groupdict()
            status_code = int(data['status'])
            ip_address = data['ip']

            self.stats["total_requests"] += 1

            if 400 <= status_code < 500:
                self.stats["errors_4xx"] += 1
                self.error_ips.append(ip_address)
            elif 500 <= status_code < 600:
                self.stats["errors_5xx"] += 1
                self.error_ips.append(ip_address)
        else:
            # logger.warning(f"Line {line_num} did not match pattern")
            pass

    def _finalize_stats(self) -> None:
        ip_counts = Counter(self.error_ips)
        # Get top 5 IPs causing errors
        self.stats["top_error_ips"] = ip_counts.most_common(5)

    def generate_report(self, report_type: str = 'text') -> None:
        """
        Args:
            report_type (str): 'json' or 'text'.
        """
        if report_type == 'json':
            print(json.dumps(self.stats, indent=4))
        else:
            self._print_text_report()

    def _print_text_report(self) -> None:
        print("\n" + "="*40)
        print(f"LOG ANALYSIS REPORT: {self.file_path}")
        print("="*40)
        print(f"Total Requests Processed : {self.stats['total_requests']}")
        print(f"Total 4xx Errors       : {self.stats['errors_4xx']}")
        print(f"Total 5xx Errors       : {self.stats['errors_5xx']}")
        print("-" * 40)
        print("Top IPs Causing Errors:")
        if not self.stats['top_error_ips']:
            print("  No errors found.")
        else:
            for ip, count in self.stats['top_error_ips']:
                print(f"  {ip:<15} : {count} errors")
        print("="*40 + "\n")


def main():
    parser = argparse.ArgumentParser(
        description="Analyze server logs for request counts and errors."
    )
    parser.add_argument(
        '--file', 
        required=True, 
        help="Path to the log file to analyze."
    )
    parser.add_argument(
        '--report-type', 
        choices=['json', 'text'], 
        default='text', 
        help="Format of the output report (default: text)."
    )

    args = parser.parse_args()

    analyzer = LogAnalyzer(args.file)

    try:
        analyzer.validate_file()
        analyzer.parse_logs()
        analyzer.generate_report(args.report_type)
    except (FileNotFoundError, PermissionError) as e:
        logger.error(str(e))
        sys.exit(1)
    except KeyboardInterrupt:
        logger.info("Analysis interrupted by user.")
        sys.exit(0)
    except Exception as e:
        logger.critical(f"Unexpected error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
