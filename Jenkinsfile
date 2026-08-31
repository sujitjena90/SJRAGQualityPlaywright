pipeline {
  agent any
  environment {
    HEADLESS = 'true'
  }
  stages {
    stage('Test') {
      steps {
        dir('SJRAGQualityPlaywright') {
          bat 'python -m venv .venv && .venv\\Scripts\\pip install -r requirements.txt && .venv\\Scripts\\playwright install chromium && .venv\\Scripts\\pytest -q'
        }
      }
    }
  }
  post {
    always {
      publishHTML(target: [
        reportDir: 'SJRAGQualityPlaywright/reports',
        reportFiles: 'quality-report.html',
        reportName: 'RAG Quality Report',
        keepAll: true,
        alwaysLinkToLastBuild: true
      ])
      archiveArtifacts artifacts: 'SJRAGQualityPlaywright/reports/**', allowEmptyArchive: true
    }
  }
}
