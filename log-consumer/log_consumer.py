import json
import time
import requests
from datetime import datetime
import os

class LogConsumer:
    def __init__(self):
        self.anomaly_detector_url = "http://anomaly-detector:5000"
        self.processed_lines = 0
        
    def process_log_file(self):
        """Process log file and send metrics to anomaly detector"""
        log_file = '/app/data/application.log'
        
        while True:
            try:
                if os.path.exists(log_file):
                    with open(log_file, 'r') as f:
                        lines = f.readlines()
                        
                    # Process new lines only
                    new_lines = lines[self.processed_lines:]
                    
                    if new_lines:
                        incident_count = 0
                        warning_count = 0
                        
                        for line in new_lines:
                            try:
                                log_entry = json.loads(line.strip())
                                level = log_entry.get('level', '').upper()
                                
                                if level in ['ERROR', 'CRITICAL']:
                                    incident_count += 1
                                elif level == 'WARNING':
                                    warning_count += 1
                                    
                            except json.JSONDecodeError:
                                continue
                        
                        # Update processed lines count
                        self.processed_lines = len(lines)
                        
                        print(f"Processed {len(new_lines)} new log entries")
                        print(f"Found {incident_count} incidents, {warning_count} warnings")
                
            except Exception as e:
                print(f"Error processing logs: {e}")
                
            time.sleep(10)  # Check every 10 seconds

    def run(self):
        print("Starting log consumer...")
        self.process_log_file()

if __name__ == "__main__":
    consumer = LogConsumer()
    consumer.run()
