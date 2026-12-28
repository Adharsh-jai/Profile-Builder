pipeline {
    agent {
        label 'docker-build'
    }

    environment {
        IMAGE_NAME = 'profile-app'
        IMAGE_TAG = "${BUILD_NUMBER}"
    }

    stages {

        stage('Checkout') {
            steps {
                echo 'Checking out source code'
                checkout scm
            }
        }

        stage('SonarQube Analysis') {
            steps {
                echo 'SonarQube analysis placeholder done'
            }
        }

        stage('Quality Gate') {
            steps {
                echo 'Quality Gate placeholder'
            }
        }

        stage('Build Docker Image') {
            steps {
                sh '''
                    docker build \
                        -t ${IMAGE_NAME}:${IMAGE_TAG} .
                '''
            }
        }

        stage('Trivy Scan') {
            steps {
                echo 'Trivy scan placeholder'
            }
        }
    }

    post {
        success {
            echo 'Pipeline completed successfully'
        }

        failure {
            echo 'Pipeline failed. Check the failed stage.'
        }

        always {
            echo 'Pipeline execution finished'
        }
    }
}
