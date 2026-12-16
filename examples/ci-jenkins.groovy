pipeline {
  agent any
  stages {
    stage('DockerLint') {
      steps { sh 'pip install -e . pytest && pytest -q' }
    }
  }
}
