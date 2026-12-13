# ServiceWatch AI
Local-first telemetry and evidence-grounded incident analysis.
```mermaid
graph LR
Services --> FastAPI --> PostgreSQL --> Grafana
FastAPI --> Redis
FastAPI --> LangGraph --> FAISS --> Ollama
PostgreSQL --> CloudWatch
```
## Run
`docker compose up --build -d`, then `docker compose exec ollama ollama pull nomic-embed-text` and `docker compose exec ollama ollama pull llama3.2:3b`. Models require several GB of disk and RAM. API docs: http://localhost:8001/docs. Grafana: http://localhost:3000 (default admin/admin, change password).
```sh
curl -X POST localhost:8001/telemetry -H 'Content-Type: application/json' -d '{"service":"checkout","latency":950,"error":true,"message":"Database connection pool exhausted"}'
curl -X POST localhost:8001/diagnose -H 'Content-Type: application/json' -d '{"service":"checkout","question":"Why is checkout slow?"}'
```
GET /metrics shows aggregate p99, errors and heartbeat age. The Grafana dashboard queries PostgreSQL. LangGraph retrieves FAISS matches using real Ollama embeddings and generates a diagnosis with evidence. Redis caches by question and log content and applies a global sliding-window limit. CloudWatch exporter is optional: configure AWS credentials and run cloudwatch.py in an environment with database access. CloudWatch dashboard provisioning is not included. No automatic remediation. Local demo has no authentication; do not expose publicly. Runtime integrations not verified.
