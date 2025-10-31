pipeline{
    agent{
        node
        {
            label 'local'

        }
    }
    stages{
        stage('Checkout Code'){
            steps{
                git branch: 'main', url: 'https://github.com/DrishyaShah/mlops-cancer-pred.git'
            }
        }
        stage('Show Workspace'){
            steps{
                bat 'cd'
            }
        }
        stage('Build Images'){
            steps{
                bat '"C:\\Program Files\\Docker\\Docker\\resources\\bin\\docker-compose.exe" build'
            }
        }
        // stage('Run Tests'){
        //     steps{
        //         bat 'docker run --rm demo3_jenkins_webapp pytest || echo "No tests found"'
        //     }
        // }
        stage('Deploy Containers'){
            steps{
                bat '"C:\\Program Files\\Docker\\Docker\\resources\\bin\\docker-compose.exe" up -d'
            }
        }
    }
}
