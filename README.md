# QR Inventory System - Kubernetes Orchestration

A highly available, containerized Flask microservice orchestrated by Kubernetes (AWS EKS). This application utilizes a strict 3-tier architecture (Presentation via AWS Load Balancer, Logic via EKS Worker Nodes, Data via Amazon RDS PostgreSQL).

---

## Prerequisites

### Local Tooling

Ensure your local environment is configured and authenticated to your target AWS account:

- **Docker:** For building and testing images locally.
- **AWS CLI:** Configured with IAM permissions for staging/production.
- **kubectl:** Kubernetes command-line client.
- **eksctl:** Official CLI for Amazon EKS cluster provisioning.

### AWS Infrastructure Requirements

Targeting an existing VPC requires the following:

- **DNS Settings:** Both DNS Resolution and DNS Hostnames must be enabled.
- **Subnet Tagging:** Public subnets designated for the ingress/Load Balancer must contain the tag `kubernetes.io/role/elb` set to `1`.
- **Outbound Internet Access:** If deploying worker nodes to private subnets, a NAT Gateway must be provisioned and associated with the private subnet route tables.

---

## Local Development Setup

To ensure container parity, test the application locally before pushing to ECR.

### 1. Environment Configuration

Create a `.env` file in the root directory. **Never commit this file to source control.**

```env
SECRET_KEY=local-dev-secret-key-do-not-use-in-prod
DATABASE_URL=sqlite:////<HOME_DIR>/qr_inventory_app/app.db
FLASK_APP=run.py
FLASK_DEBUG=1
BASE_URL=http://localhost:5000
```

### 2. Build & Run Locally

```bash
# Build the local Docker image
docker build -t qr-inventory:local-test .

# Run the container (injecting the .env file)
docker run -d \
  --name qr-inventory-dev \
  --env-file .env \
  -p 5000:5000 \
  qr-inventory:local-test
```

_Verify the app is running by navigating to `http://localhost:5000`._

---

## AWS ECR & EKS Deployment

### 1. Push Image to ECR

```bash
# Build and tag the production image
docker build -t qr-app:latest .
docker tag qr-app:latest <AWS_ACCOUNT_ID>.dkr.ecr.<REGION>[.amazonaws.com/](https://.amazonaws.com/)<REPO_NAME>:latest

# Authenticate and push to ECR
aws ecr get-login-password --region <REGION> | docker login --username AWS --password-stdin <AWS_ACCOUNT_ID>.dkr.ecr.<REGION>.amazonaws.com
docker push <AWS_ACCOUNT_ID>.dkr.ecr.<REGION>[.amazonaws.com/](https://.amazonaws.com/)<REPO_NAME>:latest
```

### 2. Provision the EKS Cluster

Deploy the control plane and worker nodes into your VPC using `eksctl` and your `cluster.yaml` manifest.

```bash
eksctl create cluster -f k8s/cluster.yaml
```

### 3. Configure RDS Security Handshake

**Crucial Step:** Before deploying the application, the EKS nodes must be granted access to the RDS database.

1. In the AWS EC2 Console, copy the ID of the newly created **EKS Node Security Group**.
2. Open your existing **RDS Security Group**.
3. Add an Inbound Rule: **PostgreSQL (Port 5432) -> Source: [Paste EKS Node SG ID]**.

### 4. Inject Secrets & Deploy Application

Inject credentials directly into the Kubernetes etcd datastore so they can be mounted securely at runtime.

```bash
# 1. Create Kubernetes Secrets
kubectl create secret generic qrapp-secrets \
  --from-literal=DB_HOST='<RDS_DB_HOST>' \
  --from-literal=DB_NAME='<RDS_DB_NAME>' \
  --from-literal=DB_USER='<RDS_DB_USER>' \
  --from-literal=DB_PASSWORD='<RDS_DB_PASSWORD>' \
  --from-literal=DB_PORT='5432' \
  --from-literal=DATABASE_URL='postgresql+psycopg2://<DB_USER>:<DB_PASSWORD>@<RDS_DB_HOST>:<DB_PORT>/<DB_NAME>' \
  --from-literal=SECRET_KEY='<FLASK_SECRET_KEY>' \
  --from-literal=ADMIN_PASSWORD="<CUSTOM_ADMIN_PASS>"

# 2. Apply Application Logic (ReplicaSet)
kubectl apply -f k8s/deployment.yaml

# 3. Provision the Load Balancer
kubectl apply -f k8s/service.yaml
```

### 5. Verify Deployment

Retrieve your live application status and the external URL for your Load Balancer:

```bash
kubectl get pods
kubectl get service qrapp-test-service
```

_(Note: Access the Load Balancer URL via HTTP port 80; the service maps this internally to container port 5000. It may take a few minutes for the AWS Load Balancer to finish provisioning.)_
