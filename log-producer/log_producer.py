import random
import time
import json
import os
from datetime import datetime

from kafka import KafkaProducer



class LogProducer:
    def __init__(self):
        self.kafka_bootstrap_servers = os.getenv("KAFKA_BOOTSTRAP_SERVERS", "kafka:29092")
        self.kafka_topic = os.getenv("KAFKA_TOPIC", "log-events")
        self.producer = KafkaProducer(
            bootstrap_servers=[s.strip() for s in self.kafka_bootstrap_servers.split(",") if s.strip()],
            value_serializer=lambda v: json.dumps(v).encode("utf-8"),
            retries=5,
            acks='all'
        )
        
    def generate_log(self):
        """Generate realistic log entries"""
        log_levels = ['INFO', 'WARNING', 'ERROR', 'CRITICAL']
        
        # Simulate realistic distribution
        weights = [0.70, 0.20, 0.08, 0.02]  # Most logs are INFO
        
        # Simulate anomaly periods (higher error rates)
        current_minute = datetime.now().minute
        if current_minute % 15 == 0:  # Every 15 minutes, simulate high activity
            weights = [0.40, 0.35, 0.20, 0.05]  # More warnings and errors
            
        level = random.choices(log_levels, weights=weights)[0]
        
        messages = {
            'INFO': [
                'User authentication successful',
                'Database query executed successfully', 
                'API request processed',
                'Cache hit for user session',
                'File uploaded successfully'
            ],
            'WARNING': [
                'Database connection pool running low',
                'Memory usage at 75%',
                'API rate limit approaching',
                'Disk space usage high',
                'Slow query detected'
            ],
            'ERROR': [
                'Database connection timeout',
                'Authentication failed',
                'File not found',
                'API request failed',
                'Memory allocation error'
            ],
            'CRITICAL': [
                'System out of memory',
                'Database server unreachable',
                'Security breach detected',
                'Service unavailable'
            ]
        }
        
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'level': level,
            'message': random.choice(messages[level]),
            'service': random.choice(['auth-service', 'user-service', 'payment-service', 'notification-service']),
            'instance': f"instance-{random.randint(1, 5)}"
        }
        
        return log_entry
    
    def send_to_kafka(self, log_entry):
        """Send log to Kafka topic"""
        try:
            future = self.producer.send(self.kafka_topic, log_entry)
            # Optionally block for send confirmation to surface errors promptly
            future.get(timeout=10)
        except Exception as e:
            print(f"Error sending log to Kafka: {e}")
    
    def run(self):
        print("Starting log producer...")
        
        while True:
            # Generate 1-10 logs per cycle
            num_logs = random.randint(1, 10)
            
            for _ in range(num_logs):
                log_entry = self.generate_log()
                
                # Send to Kafka
                self.send_to_kafka(log_entry)
                
                # Also save to file
                try:
                    with open('/app/data/application.log', 'a') as f:
                        f.write(json.dumps(log_entry) + '\n')
                except Exception as e:
                    print(f"Error writing to file: {e}")
            
            # Wait 2-5 seconds before next batch
            try:
                self.producer.flush(timeout=10)
            except Exception:
                pass
            time.sleep(random.uniform(2, 5))

if __name__ == "__main__":
    producer = LogProducer()
    producer.run()
