# NEXORA | AWS EKS Microservices & GitOps

An end-to-end Cloud and DevOps engineering lab deploying a five-component ecommerce application on Amazon EKS using Terraform, Docker, Kubernetes, Helm and Argo CD.

![AWS](https://img.shields.io/badge/AWS-EKS-orange) ![Terraform](https://img.shields.io/badge/IaC-Terraform-844FBA) ![Kubernetes](https://img.shields.io/badge/Orchestration-Kubernetes-326CE5) ![Helm](https://img.shields.io/badge/Packaging-Helm-0F1689) ![Argo CD](https://img.shields.io/badge/GitOps-Argo_CD-EF7B4D)

## Overview

This project demonstrates how to provision AWS infrastructure from scratch, containerize independent application components, deploy them to Kubernetes, expose them through an Application Load Balancer, package their manifests into a reusable Helm chart and configure declarative delivery with Argo CD.

The ecommerce application is a demonstration workload; the primary focus is cloud infrastructure and platform engineering.

## Architecture

```mermaid
flowchart TD
    U[Browser] --> ALB[Public Application Load Balancer]
    subgraph AWS[AWS us-east-1]
      subgraph VPC[VPC - two availability zones]
        ALB
        NAT[NAT Gateway in public subnet]
        subgraph EKS[EKS managed nodes in private subnets]
          F[Frontend - Nginx]
          P[Product service]
          US[User service]
          C[Cart service]
          O[Order service]
          A[Argo CD]
          L[AWS Load Balancer Controller]
          O --> P
          O --> US
          O --> C
        end
      end
      R[Amazon ECR]
      R -->|Node image pulls| EKS
    end
    ALB -->|/| F
    ALB -->|/api/products| P
    ALB -->|/api/users| US
    ALB -->|/api/cart| C
    ALB -->|/api/orders| O
    G[GitHub - Helm chart] -->|Desired state| A
    A -->|Kubernetes API| EKS
    L -.->|Reconciles| ALB
    T[Terraform] -.->|Provisions infrastructure| AWS
```

The ALB routes requests directly to pod IP targets using Ingress and Service definitions. Internal service-to-service communication uses Kubernetes DNS and ClusterIP Services. Private nodes use NAT for outbound internet access.

## Technology stack

| Layer | Technology |
|---|---|
| Infrastructure | Terraform, AWS VPC, IAM, EKS, ECR |
| Application | Python Flask, JavaScript, HTML, CSS, Nginx |
| Containers | Docker |
| Orchestration | Kubernetes Deployments, Services, ConfigMaps, probes |
| Networking | AWS Load Balancer Controller, ALB, Ingress, IRSA |
| Packaging | Helm 3 |
| Continuous delivery | Argo CD, GitHub |

## Application components

| Component | Container port | Service port | Ingress path | Initial replicas |
|---|---:|---:|---|---:|
| Frontend | 80 | 80 | `/` | 2 |
| Product service | 5001 | 80 | `/api/products` | 2 |
| User service | 5002 | 80 | `/api/users` | 2 |
| Cart service | 5003 | 80 | `/api/cart` | 1 |
| Order service | 5004 | 80 | `/api/orders` | 1 |

Order service discovers its dependencies through `PRODUCT_URL`, `USER_URL` and `CART_URL` supplied by a ConfigMap. Cart and order state are in memory, so those services initially run one replica. The frontend uses same-origin API requests when deployed behind the ALB.

## Repository structure

```text
.
├── nexora/                 # Application source and Dockerfiles
├── terraform/              # Root Terraform configuration
│   ├── vpc/                # VPC, subnets, routing, NAT and IGW
│   ├── iam/                # EKS cluster and node roles
│   ├── ecr/                # Five container repositories
│   └── eks/                # EKS cluster and managed node group
├── k8s/                    # Original Kubernetes manifests
├── helm/nexora/            # Reusable Helm chart
│   ├── Chart.yaml
│   ├── values.yaml
│   └── templates/
└── argocd/                 # Application manifest (add and commit if not yet tracked)
```

## Implementation highlights

- Modular Terraform provisioning across two availability zones, with public and private subnets, private worker nodes and a single NAT gateway for lab cost control.
- ECR repositories with immutable image tags, scan-on-push and encryption at rest.
- EKS managed node group using two initial t3.medium nodes and Kubernetes 1.34 in the original lab.
- Kubernetes resource requests and limits, readiness and liveness probes, and internal service discovery.
- ALB path-based routing with IP targets and backend-specific health checks.
- AWS Load Balancer Controller authenticated using IAM Roles for Service Accounts (IRSA).
- A single parameterized Helm chart generates five Deployments, five Services, one ConfigMap and one Ingress.
- Existing Kubernetes resources adopted into Helm without replacing the observed running pods or ALB.
- Argo CD Application configured to track the main branch, render the Helm chart and enable automated sync, pruning and self-healing.

## Reproduce the lab

Prerequisites: AWS account and suitable permissions, AWS CLI, Terraform, Docker, kubectl, eksctl, Helm 3.17+ (3.22 used in the lab), Git and GitHub. AWS resources incur charges. Review versions and permissions before deployment.

### 1. Provision infrastructure

Create `terraform/terraform.tfvars` locally using the root variables. Set project name `nexora`, environment `dev`, region `us-east-1`, VPC CIDR `10.0.0.0/16`, public subnets `10.0.1.0/24` and `10.0.2.0/24`, private subnets `10.0.3.0/24` and `10.0.4.0/24`, the five component names, cluster version, instance type and scaling settings. Restrict public API access to your own trusted CIDR. Consult `variables.tf` for exact variable names.

```bash
cd terraform
terraform init
terraform fmt -recursive
terraform validate
terraform plan -out=tfplan
terraform apply tfplan
terraform output
aws eks update-kubeconfig --region us-east-1 --name nexora-eks
kubectl get nodes
cd ..
```

### 2. Build and push images

```bash
REGION=us-east-1
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
ECR="$ACCOUNT_ID.dkr.ecr.$REGION.amazonaws.com"
aws ecr get-login-password --region "$REGION" | docker login --username AWS --password-stdin "$ECR"
for svc in frontend product-service user-service cart-service order-service; do
  docker build -t "$ECR/nexora/$svc:v1" "nexora/$svc"
  docker push "$ECR/nexora/$svc:v1"
done
```

Update the image registry in `helm/nexora/values.yaml` and the image references in the raw Kubernetes manifests to match your account. Immutable tags require a new tag for subsequent image builds.

### 3. Configure networking and deploy

Create the namespace and install the AWS Load Balancer Controller using its [official installation guide](https://docs.aws.amazon.com/eks/latest/userguide/lbc-helm.html). The original lab used an OIDC provider, IRSA and chart version 3.6.3 with a matching IAM policy. These controller resources were installed outside Terraform.

```bash
kubectl create namespace nexora
helm lint helm/nexora
helm template nexora helm/nexora -n nexora
helm upgrade --install nexora helm/nexora -n nexora --wait --timeout 5m
kubectl get pods,svc,ingress -n nexora
```

For the original learning sequence, apply the raw manifests first (ConfigMap before order Deployment), then adopt them with `helm upgrade --install nexora helm/nexora -n nexora --take-ownership --wait --timeout 5m`. Only adopt resources you intend Helm to manage. The Helm chart includes ALB health check annotations; when using raw manifests, ensure backend Services specify `/health` and frontend uses `/`.

### 4. Configure GitOps

```bash
helm repo add argo https://argoproj.github.io/argo-helm
helm repo update
helm upgrade --install argocd argo/argo-cd --namespace argocd --create-namespace --wait --timeout 5m
kubectl port-forward svc/argocd-server -n argocd 8082:443
```

Open `https://localhost:8082`. Retrieve the initial admin password locally from `argocd-initial-admin-secret`; change it and never publish it. Configure repository credentials separately if using a private repository.

Update the Application repository URL to your fork, commit the chart to Git, then apply the Application manifest:

```bash
kubectl apply -f argocd/application.yaml
kubectl get applications -n argocd
```

Once Argo CD manages the workload, avoid independent Helm upgrades or uninstalling the previously adopted release. Argo CD renders Helm templates rather than operating the Helm release lifecycle.

## Validation and troubleshooting

Observed during the original lab: EKS nodes Ready, eight application pods Running with zero restarts at Helm migration, five ClusterIP Services, ALB provisioned and preserved during migration, Helm revision 1 deployed, and seven Argo CD pods Ready. A malformed repository URL caused a ComparisonError and was corrected. Final GitOps sync and end-to-end checkout evidence should be captured before claiming those tests passed.

Useful commands:

```bash
kubectl get pods,svc,ingress -n nexora
kubectl get endpointslices -n nexora
kubectl describe pod <pod> -n nexora
kubectl logs <pod> -n nexora --previous
kubectl rollout status deployment/product-service-deployment -n nexora
kubectl describe application nexora -n argocd
helm history nexora -n nexora
```

Planned GitOps demonstration: change product replicas from 2 to 3 in Git, push, observe automated sync, then manually scale to 1 and observe self-healing restore 3. Record the actual results.

## Security, limitations and future improvements

This is a lab, not a production ecommerce system. It uses HTTP, demo user data, Flask development servers, in-memory cart/order state, a single NAT gateway and local Terraform state. No automated CI pipeline, real payment processing, persistent database or production authentication is implemented. Future improvements include TLS, durable storage, CI image builds and scans, remote encrypted Terraform state, monitoring, autoscaling, least-privilege workload identities and high availability.

Do not publish AWS credentials, tokens, Terraform state, saved plans or private configuration. The original repository contains account-specific image references; replace these when reproducing the lab.

## Cleanup

Disable Argo CD automated reconciliation or remove the Application without cascading deletion, then delete the NEXORA Ingress and wait for the ALB and target groups to be removed while the controller is still running. Remove remaining workloads and controllers, clean up the dedicated IRSA role/CloudFormation stack, IAM policy and OIDC provider if no longer used, and run `terraform destroy` from the Terraform directory. Review the destroy plan and verify no billable resources remain. Do not uninstall the NEXORA Helm release while Argo CD is actively managing it.

## Author

[Daniel — GitHub](https://github.com/danielbangm) | Cloud infrastructure, DevOps and platform engineering.
