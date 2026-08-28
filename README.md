# Orbital DevOps Platform

## About This Project

I built this project to get hands-on experience with the main tools and concepts used in a DevOps environment. The project started with a simple Python API and then I worked through containerizing it with Docker, deploying it with Kubernetes, building a CI pipeline with GitHub Actions, and using Terraform to create infrastructure in Azure.

The application itself is intentionally simple because my main focus for this project was the infrastructure, deployment, automation, and troubleshooting around it.

## What I Built

The project includes:

- A Python FastAPI service with health and readiness endpoints
- Automated API tests using pytest
- A Docker image for running the service in a container
- A Kubernetes Deployment running two replicas of the service
- Kubernetes readiness and liveness probes
- Resource requests and limits for the containers
- A ConfigMap for environment configuration
- A Kubernetes Service for accessing the application
- A GitHub Actions CI pipeline that runs tests, builds the Docker image, and validates the Terraform configuration
- Terraform configuration for creating infrastructure in Azure
- A real Azure resource group created and managed through Terraform
- A simulated failed Kubernetes deployment that I diagnosed and rolled back

## Architecture

The basic flow of the project is:

```text
Developer
    |
    | git push
    v
GitHub
    |
    v
GitHub Actions
    |
    |-- Run pytest tests
    |-- Build Docker image
    |-- Check Terraform formatting
    |-- Initialize Terraform
    |-- Validate Terraform
    |
    v
Docker Image
    |
    v
Kubernetes
    |
    |-- Deployment
    |-- 2 application pods
    |-- Readiness probe
    |-- Liveness probe
    |-- Resource limits
    |-- ConfigMap
    |
    v
Orbital Mission Service

Terraform
    |
    v
Azure
    |
    v
Resource Group
```

One thing I wanted to understand while building this was how all of these tools connect instead of learning each one separately. GitHub Actions handles the automated checks, Docker packages the application, Kubernetes manages the running containers, and Terraform defines the Azure infrastructure as code.

## Docker

I used Docker to package the application and its dependencies into a container so it can run in a consistent environment instead of depending on what is installed on my computer.

The Dockerfile:

- Uses Python 3.13 as the base image
- Installs the dependencies from `requirements.txt`
- Copies the application into the container
- Runs the application on port 8000
- Creates a non-root user instead of running the application as root

I built the image locally and ran the container with port 8000 mapped to my computer. I also used commands like `docker logs` and `docker exec` to inspect the running container and troubleshoot it.

I tested passing `APP_ENV=production` into the container to see how environment configuration can be provided without changing the application code.

## Kubernetes

I used a local Kubernetes cluster with kind to deploy and manage the containerized application.

The Kubernetes Deployment runs two replicas of the application. I did this so I could see how Kubernetes manages multiple copies of the same service and keeps the desired number of pods running.

I also added:

- A readiness probe using `/ready`
- A liveness probe using `/health`
- CPU and memory requests and limits
- A ConfigMap that provides the `APP_ENV` environment variable
- A ClusterIP Service that routes traffic to the application pods

I used port forwarding to access the Kubernetes Service locally and confirmed that requests were being routed to the application.

### Self-Healing Test

To test Kubernetes recovery behavior, I manually deleted one of the running pods.

The Deployment detected that there was only one pod remaining even though I configured it to have two replicas. Kubernetes automatically created another pod and returned the Deployment to two healthy replicas.

This helped me understand that a Deployment is not just starting containers. It is continuously trying to keep the actual state of the application matched with the state I defined.

## GitHub Actions CI

I created a GitHub Actions workflow so the project is automatically checked whenever I push changes to `main` or open a pull request.

The pipeline:

1. Checks out the repository
2. Sets up Python 3.13
3. Installs the application dependencies
4. Runs the pytest tests
5. Builds the Docker image
6. Sets up Terraform
7. Checks the Terraform formatting
8. Initializes Terraform without using a backend
9. Validates the Terraform configuration

I tested these commands locally first and then pushed the workflow to GitHub. This gave me a way to make sure the project still works in a clean Linux environment instead of only knowing that it works on my computer.

I kept this as a CI pipeline instead of automatically deploying infrastructure from GitHub Actions. The pipeline validates the Terraform configuration, but it does not run `terraform apply` or make changes to my Azure account.

## Terraform and Azure

I used Terraform to define and create an Azure resource group as infrastructure as code.

I separated the Terraform configuration into files for the provider, variables, resources, and outputs so it was easier for me to understand what each part was doing.

My Terraform workflow was:

```text
terraform init
    |
    v
terraform fmt
    |
    v
terraform validate
    |
    v
terraform plan
    |
    v
terraform apply
    |
    v
Verify resource in Azure
    |
    v
terraform plan
    |
    v
No changes
```

Before creating anything in Azure, I used `terraform plan` to review what Terraform was going to create. The plan showed one resource group being added and no other infrastructure.

After reviewing the plan, I used `terraform apply` to create the resource group. I verified the resource directly with the Azure CLI and then ran another Terraform plan.

The second plan returned `No changes`, which confirmed that the real Azure infrastructure matched the Terraform configuration.

I keep the Terraform state file and local `.terraform` directory out of Git. I also provide the Azure subscription ID through a Terraform variable instead of keeping it hardcoded in the current configuration.

## Failed Deployment and Rollback

I wanted to practice what I would actually do when a deployment fails, so I intentionally changed the Kubernetes Deployment to use an image tag that did not exist:

`orbital-mission-service:v2-broken`

The new pod first entered `ErrImagePull` and then `ImagePullBackOff`.

I used:

- `kubectl get pods` to see the failed pod
- `kubectl describe pod` to get more information about the failure
- `kubectl get events` to inspect the Kubernetes events
- `kubectl rollout history` to check the Deployment revisions

The events showed that Kubernetes was trying to pull an image that did not exist.

One thing I noticed was that the two existing healthy pods continued running while the new deployment was failing. The failed rollout did not immediately remove the working replicas.

After finding the problem, I used `kubectl rollout undo` to roll the Deployment back. I then checked the rollout status, confirmed that both replicas were healthy again, and verified that the Deployment was using the working `v1` image.

I documented the full test in [`docs/incidents/failed-deployment.md`](docs/incidents/failed-deployment.md).

## Security Decisions

I kept a few basic security practices in mind while building the project.

- The Docker container runs the application as a non-root user.
- Terraform state files are excluded from Git using `.gitignore`.
- The local Terraform `.terraform` directory is also excluded from Git.
- The Azure subscription ID is provided through a Terraform variable instead of being hardcoded in the current configuration.
- I did not store Azure credentials in the GitHub Actions workflow.
- The Kubernetes ConfigMap only contains the non-secret `APP_ENV` configuration.

For a larger production environment, I would use a dedicated secret management solution for sensitive values instead of storing them directly in application or Kubernetes configuration files.

## Project Structure

```text
orbital-devops-platform/
|
|-- app/
|   |-- __init__.py
|   `-- main.py
|
|-- tests/
|   `-- test_api.py
|
|-- kubernetes/
|   |-- namespace.yaml
|   |-- configmap.yaml
|   |-- deployment.yaml
|   `-- service.yaml
|
|-- terraform/
|   |-- providers.tf
|   |-- variables.tf
|   |-- main.tf
|   |-- outputs.tf
|   `-- .terraform.lock.hcl
|
|-- docs/
|   `-- incidents/
|       `-- failed-deployment.md
|
|-- .github/
|   `-- workflows/
|       `-- ci.yml
|
|-- Dockerfile
|-- .dockerignore
|-- .gitignore
|-- requirements.txt
`-- README.md
```

## Running the Project Locally

### Run the Python API

Create and activate a Python virtual environment and install the dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Run the automated tests:

```powershell
python -m pytest -v
```

Start the API:

```powershell
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

The health endpoint can then be accessed at:

```text
http://localhost:8000/health
```

### Run with Docker

Build the image:

```powershell
docker build -t orbital-mission-service:v1 .
```

Run the container:

```powershell
docker run --name orbital-api -p 8000:8000 orbital-mission-service:v1
```

### Deploy to Kubernetes

This project uses kind for the local Kubernetes cluster.

Create the cluster:

```powershell
kind create cluster --name orbital-cluster
```

Load the local Docker image into kind:

```powershell
kind load docker-image orbital-mission-service:v1 --name orbital-cluster
```

Apply the Kubernetes configuration:

```powershell
kubectl apply -f kubernetes/namespace.yaml
kubectl apply -f kubernetes/configmap.yaml
kubectl apply -f kubernetes/deployment.yaml
kubectl apply -f kubernetes/service.yaml
```

Check the Deployment:

```powershell
kubectl get pods -n orbital
kubectl get deployment -n orbital
```

Access the Service locally:

```powershell
kubectl port-forward service/orbital-mission-service 8080:80 -n orbital
```

The health endpoint can then be accessed at:

```text
http://localhost:8080/health
```

## Terraform

The Terraform configuration creates an Azure resource group.

I provide the Azure subscription ID locally through the `TF_VAR_subscription_id` environment variable.

After authenticating with the Azure CLI, I can set it in PowerShell with:

```powershell
$env:TF_VAR_subscription_id = (az account show --query id -o tsv)
```

Then from the `terraform` directory:

```powershell
terraform init
terraform fmt
terraform validate
terraform plan
```

`terraform apply` creates the resource after the plan has been reviewed.

## What I Learned

The biggest thing I learned from this project was how the different DevOps tools fit together.

Before building it, I understood some of these tools separately. Working through the full project helped me understand the flow from writing an application, testing it, putting it into a Docker image, running it through CI, deploying it with Kubernetes, and defining cloud infrastructure with Terraform.

The troubleshooting exercises were also important for me. Deleting a pod helped me see Kubernetes self-healing in action, and intentionally deploying a bad image gave me practice finding the cause of a failed rollout and recovering the working version.

I also got more comfortable using the command line to inspect what was happening instead of only relying on a graphical interface.

## Future Improvements

There are several things I would add if I continued developing the project:

- Push versioned Docker images to a container registry instead of only using local images
- Add an automated deployment stage after CI
- Deploy the application to a managed Kubernetes environment
- Add centralized logging and monitoring
- Use a secret management service for sensitive configuration
- Store Terraform state in a remote backend for team use
- Add controlled cloud authentication to CI instead of using personal credentials

For this version of the project, I kept the infrastructure small so I could focus on understanding and testing each part of the deployment process.