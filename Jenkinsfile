pipeline {
    agent any

    stages {
        stage('Checkout Repo') {
            steps {
                git url: 'https://github.com/AhsanHussain007/dev-rental.git', branch: 'master'
            }
        }

        stage('Build & Run Containers') {
            steps {
                sh '''
                docker compose down
                docker compose up -d --build
                '''
            }
        }
    }

    post {
        success {
            echo 'Build & deployment successful!'
        }
        failure {
            echo 'Pipeline failed!'
        }
    }
}
