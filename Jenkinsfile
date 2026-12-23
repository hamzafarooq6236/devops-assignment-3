pipeline {
    agent any

    parameters {
        string(name: 'NOTIFICATION_EMAIL', defaultValue: 'hamzafarooq109@gmail.com',
               description: 'Email address for pipeline notifications')
    }

    triggers {
        githubPush()
    }

    environment {
        APP_IMAGE = 'devops-notes-app:latest'
        TEST_IMAGE = 'devops-notes-selenium-tests:latest'
        NETWORK = 'devops-assignment-net'
        APP_CONTAINER = 'devops-notes-app'
        DB_CONTAINER = 'devops-notes-db'
        TEST_CONTAINER = 'devops-notes-tests'
    }

    stages {
        stage('Stage 1: Code Linting') {
            steps {
                checkout scm
                sh '''
                    python3 -m venv venv
                    . venv/bin/activate
                    pip install --upgrade pip flake8
                    flake8 app tests | tee lint-report.txt
                    echo "Linting completed successfully."
                '''
                archiveArtifacts artifacts: 'lint-report.txt', allowEmptyArchive: true
            }
        }

        stage('Stage 2: Code Build') {
            steps {
                sh '''
                    . venv/bin/activate
                    pip install -r app/requirements.txt
                    python -m compileall app tests
                    echo "Build completed successfully."
                '''
            }
        }

        stage('Stage 3: Containerized Deployment') {
            steps {
                sh '''
                    docker network inspect "$NETWORK" >/dev/null 2>&1 || \
                        docker network create "$NETWORK"
                    docker rm -f "$APP_CONTAINER" "$DB_CONTAINER" || true
                    docker build -t "$APP_IMAGE" .
                    docker run -d --name "$DB_CONTAINER" --network "$NETWORK" \
                        -e POSTGRES_DB=appdb \
                        -e POSTGRES_USER=appuser \
                        -e POSTGRES_PASSWORD=apppass \
                        -v devops-notes-db-data:/var/lib/postgresql/data \
                        postgres:16-alpine
                    for i in $(seq 1 30); do
                        if docker exec "$DB_CONTAINER" pg_isready -U appuser -d appdb; then
                            break
                        fi
                        sleep 2
                    done
                    docker run -d --name "$APP_CONTAINER" --network "$NETWORK" \
                        -e DATABASE_URL=postgresql://appuser:apppass@devops-notes-db:5432/appdb \
                        -p 5000:5000 "$APP_IMAGE"
                    for i in $(seq 1 30); do
                        if curl -fsS http://localhost:5000/health; then
                            echo
                            echo "Application is accessible on port 5000."
                            exit 0
                        fi
                        sleep 2
                    done
                    docker logs "$APP_CONTAINER"
                    exit 1
                '''
            }
        }

        stage('Stage 4: Containerized Selenium Testing') {
            steps {
                sh '''
                    mkdir -p test-reports
                    docker build -t "$TEST_IMAGE" tests
                    docker rm -f "$TEST_CONTAINER" || true
                    docker run --name "$TEST_CONTAINER" --network "$NETWORK" \
                        -e BASE_URL=http://devops-notes-app:5000 \
                        -v "$WORKSPACE/test-reports:/reports" \
                        "$TEST_IMAGE"
                '''
            }
            post {
                always {
                    junit testResults: 'test-reports/report.xml',
                          allowEmptyResults: true
                    archiveArtifacts artifacts: 'test-reports/report.xml',
                                     allowEmptyArchive: true
                }
            }
        }
    }

    post {
        always {
            script {
                def status = currentBuild.currentResult
                if (params.NOTIFICATION_EMAIL?.trim()) {
                    emailext(
                        from: 'hamzafarooq109@gmail.com',
                        to: params.NOTIFICATION_EMAIL,
                        subject: "Jenkins Build #${env.BUILD_NUMBER}: ${status}",
                        body: """Pipeline execution completed.
Build Number: ${env.BUILD_NUMBER}
Status: ${status}
Jenkins Build URL: ${env.BUILD_URL}
The Selenium JUnit report is attached.""",
                        attachmentsPattern: 'test-reports/report.xml'
                    )
                } else {
                    echo 'NOTIFICATION_EMAIL is empty; email notification skipped.'
                }
            }
        }
    }
}
