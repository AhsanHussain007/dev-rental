pipeline {
  agent any
  environment {
    COMPOSE_PROJECT_NAME = 'dvd_rental_ci'
    FRONTEND_URL = 'http://localhost:5000'
    API_URL = 'http://localhost:5000'
    SELENIUM_REMOTE_URL = 'http://localhost:4444/wd/hub'
  }
  stages {
    stage('Checkout') {
      steps {
        checkout scm
      }
    }

    stage('Build Images') {
      steps {
        // Build images defined by the repository using the Docker CLI compose plugin
        sh 'docker compose build --pull --parallel'
      }
    }

    stage('Deploy') {
      steps {
        // Start services (web + mongo)
        sh 'docker compose up -d'
      }
    }

    stage('Wait for services') {
      steps {
        // Wait until the backend is reachable (simple polling)
        sh '''
        timeout=60
        # wait for backend
        until curl -sSf http://localhost:5000/ > /dev/null 2>&1 || [ $timeout -le 0 ]
        do
          sleep 2
          timeout=$((timeout-2))
        done
        if [ $timeout -le 0 ]; then
          echo 'Timeout waiting for backend at http://localhost:5000'
          exit 1
        fi

        # wait for selenium
        timeout=30
        until curl -sSf http://localhost:4444/wd/hub/status > /dev/null 2>&1 || [ $timeout -le 0 ]
        do
          sleep 2
          timeout=$((timeout-2))
        done
        if [ $timeout -le 0 ]; then
          echo 'Timeout waiting for Selenium at http://localhost:4444'
          exit 1
        fi
        '''
      }
    }
    stage('Install Test Dependencies') {
      steps {
        // Install Python deps required to run tests inside the Jenkins agent
        sh 'python3 -m pip install --upgrade pip'
        sh 'pip3 install -r requirements.txt'
      }
    }

    stage('Run Tests') {
      steps {
        // Run pytest and produce a JUnit XML for Jenkins reporting
        sh 'pytest -q tests --junitxml=pytest-results.xml'
      }
      post {
        always {
          junit 'pytest-results.xml'
          archiveArtifacts artifacts: 'tests/screenshots/**, pytest-results.xml', allowEmptyArchive: true
        }
      }
    }
  }

  post {
    always {
      // Tear down everything started by docker compose
      sh 'docker compose down -v'
    }
  }
}
