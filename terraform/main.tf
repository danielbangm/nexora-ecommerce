module "vpc" {
  source = "./vpc"

  project_name         = var.project_name
  vpc_cidr             = var.vpc_cidr
  public_subnet_cidrs  = var.public_subnet_cidrs
  private_subnet_cidrs = var.private_subnet_cidrs
}

module "iam" {
  source = "./iam"

  project_name = var.project_name
}

module "ecr" {
  source = "./ecr"

  project_name = var.project_name
  services     = var.services
}

module "eks" {
  source = "./eks"

  project_name        = var.project_name
  cluster_version     = var.cluster_version
  cluster_role_arn    = module.iam.cluster_role_arn
  node_role_arn       = module.iam.node_role_arn
  private_subnet_ids  = module.vpc.private_subnet_ids
  public_access_cidrs = var.public_access_cidrs

  instance_types = var.instance_types
  desired_size   = var.desired_size
  min_size       = var.min_size
  max_size       = var.max_size

  depends_on = [module.vpc, module.iam]
}

