// Jenkinsfile: the same pipeline as image.yml, for Jenkins
pipeline {
    agent any                                        // any Jenkins machine with Docker

    environment {
        IMAGE = 'fadlallahbouchemla/certichain-web'
    }

    stages {
        stage('Récupérer le code') {
            steps { checkout scm }                   // GIT_COMMIT then contains the commit ID
        }
        stage('Construire') {
            steps { sh 'docker build --build-arg VERSION=$GIT_COMMIT -t $IMAGE:$GIT_COMMIT .' }
        }
        stage('Publier') {
            steps {
                // Docker Hub credentials stored in Jenkins under the name "dockerhub"
                withCredentials([usernamePassword(credentialsId: 'dockerhub',
                                 usernameVariable: 'DH_USER', passwordVariable: 'DH_TOKEN')]) {
                    sh 'echo $DH_TOKEN | docker login -u $DH_USER --password-stdin'
                    sh 'docker push $IMAGE:$GIT_COMMIT'
                }
            }
        }
    }
}
