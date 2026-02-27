pipeline {
    agent any

    environment {
        DOCKER_IMAGE   = "aditisaugat/wine_predict_2022bcs0200:latest"
        CONTAINER_NAME = "wine-test-${BUILD_NUMBER}"
        HOST_PORT      = "18000"
        API_BASE_URL   = "http://localhost:18000"
        TIMEOUT_SECS   = "60"
    }

    stages {

        stage('Pull Image') {
            steps {
                echo "==> [Stage 1] Pulling image: ${DOCKER_IMAGE}"
                sh "docker pull ${DOCKER_IMAGE}"
                sh "docker image inspect ${DOCKER_IMAGE} --format 'Pulled successfully: {{.Id}}'"
            }
        }

        stage('Run Container') {
            steps {
                echo "==> [Stage 2] Starting container: ${CONTAINER_NAME}"
                sh "docker rm -f ${CONTAINER_NAME} || true"
                sh """
                    docker run -d \
                        --name ${CONTAINER_NAME} \
                        -p ${HOST_PORT}:8000 \
                        ${DOCKER_IMAGE}
                """
                sh "docker ps --filter name=${CONTAINER_NAME}"
            }
        }

        stage('Wait for Service Readiness') {
            steps {
                echo "==> [Stage 3] Waiting for API to be healthy..."
                script {
                    def ready   = false
                    def elapsed = 0
                    def timeout = 60

                    while (!ready && elapsed < timeout) {
                        def rc = sh(
                            script: "curl -sf ${API_BASE_URL}/health -o /dev/null",
                            returnStatus: true
                        )
                        if (rc == 0) {
                            ready = true
                        } else {
                            echo "Not ready yet (${elapsed}s elapsed). Retrying in 3s..."
                            sleep 3
                            elapsed += 3
                        }
                    }

                    if (!ready) {
                        error "API did not start within ${timeout} seconds!"
                    }

                    echo "API is healthy!"
                    sh "curl -s ${API_BASE_URL}/health"
                }
            }
        }

        stage('Send Valid Inference Request') {
            steps {
                echo "==> [Stage 4] Sending VALID wine inference request..."
                script {
                    def payload = '{"fixed_acidity":7.4,"volatile_acidity":0.7,"citric_acid":0,"residual_sugar":1.9,"chlorides":0.076,"free_sulfur_dioxide":11,"total_sulfur_dioxide":34,"density":0.9978,"pH":3.51,"sulphates":0.56,"alcohol":9.4}'

                    def response = sh(
                        script: """
                            curl -s -w "\\nHTTP_STATUS:%{http_code}" \
                                -X POST "${API_BASE_URL}/predict" \
                                -H "Content-Type: application/json" \
                                -d '${payload}'
                        """,
                        returnStdout: true
                    ).trim()

                    echo "Raw response: ${response}"

                    def parts    = response.tokenize('\n')
                    def httpCode = parts.last().replace("HTTP_STATUS:", "").trim()
                    def body     = parts[0..-2].join('\n')

                    echo "HTTP Status : ${httpCode}"
                    echo "Body        : ${body}"

                    // Validation 1 - HTTP 200
                    if (httpCode != "200") {
                        error "Expected HTTP 200 for valid input, got ${httpCode}"
                    }

                    // Validation 2 - prediction field exists
                    if (!body.contains('"prediction"')) {
                        error "Missing 'prediction' field in response!"
                    }

                    // Validation 3 - prediction is numeric
                    def matcher = body =~ /"prediction"\s*:\s*([\d.eE+\-]+)/
                    if (!matcher) {
                        error "'prediction' value is not numeric!"
                    }

                    echo "==> VALID REQUEST PASSED. Prediction value: ${matcher[0][1]}"
                }
            }
        }

        stage('Send Invalid Request') {
            steps {
                echo "==> [Stage 5] Sending INVALID request (missing all wine fields)..."
                script {
                    def response = sh(
                        script: """
                            curl -s -w "\\nHTTP_STATUS:%{http_code}" \
                                -X POST "${API_BASE_URL}/predict" \
                                -H "Content-Type: application/json" \
                                -d '{"bad": "data"}'
                        """,
                        returnStdout: true
                    ).trim()

                    echo "Raw response: ${response}"

                    def parts    = response.tokenize('\n')
                    def httpCode = parts.last().replace("HTTP_STATUS:", "").trim()
                    def body     = parts[0..-2].join('\n')

                    echo "HTTP Status : ${httpCode}"
                    echo "Body        : ${body}"

                    // Validation - must NOT be 200
                    if (httpCode == "200") {
                        error "Expected error for invalid input but got HTTP 200!"
                    }

                    // Validation - must contain error detail
                    if (!body.contains("detail") && !body.contains("error")) {
                        error "No meaningful error message in response!"
                    }

                    echo "==> INVALID REQUEST CORRECTLY REJECTED with HTTP ${httpCode}"
                }
            }
        }

        stage('Stop Container') {
            steps {
                echo "==> [Stage 6] Stopping and removing container"
                sh "docker stop ${CONTAINER_NAME}"
                sh "docker rm   ${CONTAINER_NAME}"
                sh """
                    RUNNING=\$(docker ps -q --filter name=${CONTAINER_NAME})
                    if [ -n "\$RUNNING" ]; then
                        echo "ERROR: Container still running!"
                        exit 1
                    fi
                    echo "Container successfully removed."
                """
            }
        }

        stage('Pipeline Result') {
            steps {
                echo "==> [Stage 7] All validation checks PASSED!"
                echo "    Pipeline 2022BCS0200 completed successfully."
            }
        }

    }

    post {
        always {
            sh "docker rm -f ${CONTAINER_NAME} || true"
        }
        success {
            echo "PIPELINE PASSED - All inference validation tests succeeded."
        }
        failure {
            echo "PIPELINE FAILED - Check console logs above for details."
        }
    }
}
