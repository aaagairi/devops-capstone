pipeline {
  agent any
  environment {
    IMAGE = 'aaaaaadi/task-manager'
    TAG   = "${env.BUILD_NUMBER}"
  }
  triggers { pollSCM('* * * * *') }
  stages {
    stage('Checkout') { steps { checkout scm } }
    stage('Test') {
      steps {
        sh '''
          cd app
          python3 -m venv .venv
          . .venv/bin/activate
          pip install -q -r requirements.txt
          pytest -v
        '''
      }
    }
    stage('Build Image') {
      steps { sh 'docker build -t $IMAGE:$TAG -t $IMAGE:latest app/' }
    }
    stage('Push Image') {
      steps {
        withCredentials([usernamePassword(credentialsId: 'dockerhub-creds', usernameVariable: 'U', passwordVariable: 'P')]) {
          sh '''
            echo "$P" | docker login -u "$U" --password-stdin
            docker push $IMAGE:$TAG
            docker push $IMAGE:latest
          '''
        }
      }
    }
  }
  post {
    success { echo "Pipeline passed: $IMAGE:$TAG" }
    failure { echo 'Pipeline failed' }
  }
}
