# SignalOps
Independent wireless validation dashboard with synthetic measurements. Not affiliated with any employer.
```mermaid
graph LR
React --> Django --> MongoDB
Django --> S3
```
Run `docker compose up --build` and open http://localhost:3001. Enter synthetic measurements; demo thresholds are RSSI >= -80 dBm and SNR >= 20 dB, not a regulatory standard. Dashboard refreshes every five seconds. Export stores CSV in LocalStack S3. For EC2, install Docker and deploy the compose stack behind authenticated HTTPS; configure actual S3 bucket and instance role, remove emulator credentials and endpoint. EC2 provisioning and authentication are not implemented. Do not expose this demo publicly. Run `pip install -r requirements.txt && pytest` for validation tests. Container execution not verified.
