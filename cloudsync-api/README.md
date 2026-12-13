# CloudSync API
Asynchronous statistics jobs using FastAPI, SQS and DynamoDB. Original portfolio implementation.
```mermaid
graph LR
Client --> API[FastAPI / API Gateway] --> SQS --> Worker --> DynamoDB
API --> DynamoDB
SQS --> DLQ
```
## Local demo
Install Docker Compose, then `docker compose up --build`. Wait for LocalStack initialization. Open http://localhost:8000/docs.
```sh
curl -X POST localhost:8000/jobs -H 'Content-Type: application/json' -H 'Idempotency-Key: demo-1' -d '{"values":[1,2,3]}'
```
Copy the returned id into GET /jobs/{id}. The local worker polls real emulated SQS; the AWS worker uses Lambda event mapping. Repeat the request to see idempotency. Different payload with same key returns 409. Pending requests can be re-submitted if enqueue fails; duplicate deliveries may repeat deterministic computation but converge on the same result. No transactional outbox is implemented.
## AWS deployment (optional, charges apply)
Build lambda.zip with Linux x86_64 Python 3.12 dependencies and app.py/worker.py at archive root. Run `terraform -chdir=infra init`, `terraform -chdir=infra plan`, then apply only after review. Destroy when done. The example gateway is public: add authentication and throttling before exposing it. Terraform includes queue DLQ alarm, scoped IAM and Lambda event mapping. Local demo does not exercise API Gateway or Lambda runtime. AWS deployment is not verified.
## Tests
`pip install -r requirements.txt && pytest`.
