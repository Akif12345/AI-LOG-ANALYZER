# summary.md

This file provides guidance  when working with code in this repository.

## Common Development Commands

### Build and Run
```bash
# Start all services
docker-compose up -d

# Build and start (rebuild containers)
docker-compose up --build -d

# Stop all services
docker-compose down

# View logs for specific service
docker-compose logs -f anomaly-detector
docker-compose logs -f log-producer
docker-compose logs -f log-consumer
```

### Development and Testing
```bash
# Run unit tests for anomaly detector
python -m pytest anomaly-detector/test_flask.py

# Test specific Flask endpoints (requires services running)
curl -s http://localhost:5050/health | jq .
curl -s http://localhost:5050/ml-insights | jq .
curl -s http://localhost:5050/executive-summary | jq .
curl -s http://localhost:5050/metrics | jq .

# Run simple endpoints test server
python anomaly-detector/simple_endpoints.py

# Run standalone endpoints service
python endpoints-service.py

# Test log generation locally
python log-producer/log_producer.py

# Manual log consumer testing
python log-consumer/log_consumer.py
```

### Service Access Points
- **Grafana Dashboard**: http://localhost:3000 (admin/admin)
- **Anomaly Detector API**: http://localhost:5050
- **Prometheus Metrics**: http://localhost:9090
- **VictoriaMetrics**: http://localhost:8428

### Environment Setup
```bash
# Create environment file
cp .env.example .env

# Required environment variables:
OPENAI_API_KEY=your_openai_key_here      # Optional for LLM features
GRAFANA_API_KEY=your_grafana_key_here    # Optional for annotations
```

### Kafka Operations
```bash
# Check Kafka topics
docker exec -it kafka kafka-topics.sh --list --bootstrap-server localhost:9092

# Monitor log stream
docker exec -it kafka kafka-console-consumer.sh --bootstrap-server localhost:9092 --topic log-events --from-beginning
```

## High-Level Architecture

### Core Components

**Service Architecture**: This is a microservices-based AI-powered log analysis system with the following key components:

- **anomaly-detector**: Central ML/AI service that processes logs, detects anomalies, and provides AI-powered remediation suggestions
- **log-producer**: Simulates realistic application logs and feeds them via Kafka
- **log-consumer**: Processes log files and feeds data to the anomaly detector
- **Monitoring Stack**: Prometheus + VictoriaMetrics + Grafana for metrics visualization

### Data Flow Pattern

The system follows an event-driven architecture:
1. **Log Generation** → log-producer creates realistic logs and sends to Kafka
2. **Stream Processing** → Kafka handles fault-tolerant log streaming
3. **AI Analysis** → anomaly-detector consumes from Kafka and processes with ML models
4. **Prediction Engine** → Multiple ML models (RandomForest, IsolationForest, LinearRegression) analyze patterns
5. **Metrics Storage** → Results sent to VictoriaMetrics via Prometheus
6. **Visualization** → Grafana displays real-time dashboards

### Machine Learning Pipeline

The AI system uses a **three-model ensemble**:
- **RandomForest Regressor**: Incident prediction with 90%+ accuracy
- **IsolationForest**: Real-time anomaly detection
- **LinearRegression**: Trend analysis and forecasting

**Feature Engineering**: The ML models analyze 11 different features including:
- Time-based patterns (hour, day of week)
- Statistical metrics (rolling averages, standard deviation)
- Trend analysis (gradients, acceleration)
- System metrics (CPU, memory, response time)

### LLM Integration

**AI Remediation Engine**: Uses OpenAI GPT for intelligent incident response suggestions:
- Fallback to rule-based system when OpenAI unavailable
- Context-aware suggestions based on anomaly type and severity
- Structured output with immediate actions, short-term fixes, and preventive measures

### Data Persistence

- **Log Files**: `/app/data/application.log` (main logs), `/app/data/anomalies.log` (detected anomalies), `/app/data/ml_predictions.log` (ML predictions)
- **Metrics Storage**: VictoriaMetrics (time-series database)
- **Model Storage**: In-memory with joblib serialization capability

## Development Guidelines

### Service Communication
- All inter-service communication happens via HTTP APIs or Kafka messaging
- The anomaly-detector serves as the central hub with multiple API endpoints
- Port mapping: Container port 5000 → Host port 5050 (due to macOS port conflicts)

### Testing Strategy
The system has multiple testing approaches:
- **Unit tests**: `test_flask.py` for Flask endpoint testing
- **Integration testing**: `simple_endpoints.py` for isolated endpoint testing
- **System testing**: Commands in `TESTING_COMMANDS.md` for full system validation

### ML Model Development
- Models automatically train when 30+ data points are collected
- Real-time prediction triggers on each log entry
- Model accuracy is continuously tracked and reported via `/ml-insights` endpoint

### Configuration Management
- Environment-based configuration using Docker environment variables
- Kafka bootstrap servers and topics configurable via env vars
- Optional OpenAI integration for enhanced AI features

### Monitoring and Observability
- Prometheus metrics exposed on port 8000 from anomaly-detector
- Custom Victoria Metrics integration for enhanced metric collection
- Grafana annotations automatically created for anomaly alerts
- Comprehensive health checks available via `/health` endpoint

### Error Handling Patterns
- Services use try-catch blocks with graceful degradation
- Kafka consumer auto-reconnects on failures
- ML prediction fallbacks to simpler models when advanced models fail
- All API endpoints return consistent JSON responses
