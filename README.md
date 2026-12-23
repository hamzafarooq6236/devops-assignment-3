# DevOps Notes App

A simple Flask web application backed by a PostgreSQL database server.
Users can add notes through the web page, and the notes are stored in and
retrieved from PostgreSQL.

## Run with Docker Compose

```bash
docker compose up --build
```

Open http://localhost:5000

## CI/CD

The `Jenkinsfile` implements:

1. Code linting with Flake8
2. Dependency installation and build verification
3. Docker deployment of the app and PostgreSQL in separate containers
4. Containerized Selenium tests producing `test-reports/report.xml`
5. Email notification with the JUnit report attached
