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

## Pipeline stages

1. Code Linting with Flake8
2. Code Build with Python dependency installation and compilation
3. Containerized Deployment of the Flask app and PostgreSQL database
4. Containerized Selenium Testing with a JUnit `report.xml`
5. Email Notification with the Selenium report attached
