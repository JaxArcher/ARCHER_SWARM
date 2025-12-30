#!/bin/bash

# ARCHER Production Deployment Script
# Comprehensive deployment automation for production environments

set -euo pipefail

# Configuration
DEPLOYMENT_ENV="production"
K8S_NAMESPACE="archer-production"
DOCKER_REGISTRY="ghcr.io"
DOCKER_IMAGE="archer-swarm"
VERSION="$(git rev-parse --short HEAD)"
TIMESTAMP="$(date +"%Y%m%d_%H%M%S")"
LOG_FILE="/tmp/archer_deployment_${TIMESTAMP}.log"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Log function
log() {
    echo "[$(date +'%Y-%m-%d %H:%M:%S')] $1" | tee -a "$LOG_FILE"
}

log_info() {
    log "${BLUE}[INFO]${NC} $1"
}

log_success() {
    log "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    log "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    log "${RED}[ERROR]${NC} $1"
}

# Check prerequisites
check_prerequisites() {
    log_info "Checking prerequisites..."
    
    # Check if kubectl is installed
    if ! command -v kubectl &> /dev/null; then
        log_error "kubectl is not installed. Please install Kubernetes CLI."
        exit 1
    fi
    
    # Check if docker is installed
    if ! command -v docker &> /dev/null; then
        log_error "docker is not installed. Please install Docker."
        exit 1
    fi
    
    # Check if helm is installed
    if ! command -v helm &> /dev/null; then
        log_warning "helm is not installed. Helm functionality will be limited."
    fi
    
    log_success "All prerequisites are met."
}

# Build Docker image
build_docker_image() {
    log_info "Building Docker image..."
    
    # Build the enhanced Docker image
    docker build -f Dockerfile.enhanced -t "${DOCKER_IMAGE}:latest" .
    docker tag "${DOCKER_IMAGE}:latest" "${DOCKER_IMAGE}:${VERSION}"
    
    # Test the image
    if docker run --rm "${DOCKER_IMAGE}:latest" python -c "import src.main; print('OK')"; then
        log_success "Docker image built and tested successfully."
    else
        log_error "Docker image test failed."
        exit 1
    fi
}

# Push Docker image to registry
push_docker_image() {
    log_info "Pushing Docker image to registry..."
    
    # Log in to registry
    if [ -n "${DOCKER_REGISTRY_TOKEN:-}" ]; then
        echo "${DOCKER_REGISTRY_TOKEN}" | docker login "${DOCKER_REGISTRY}" -u "${DOCKER_REGISTRY_USER:-${USER}}" --password-stdin
    else
        log_warning "No registry credentials provided. Skipping login."
    fi
    
    # Tag and push
    docker tag "${DOCKER_IMAGE}:latest" "${DOCKER_REGISTRY}/${DOCKER_IMAGE}:latest"
    docker tag "${DOCKER_IMAGE}:${VERSION}" "${DOCKER_REGISTRY}/${DOCKER_IMAGE}:${VERSION}"
    
    docker push "${DOCKER_REGISTRY}/${DOCKER_IMAGE}:latest"
    docker push "${DOCKER_REGISTRY}/${DOCKER_IMAGE}:${VERSION}"
    
    log_success "Docker image pushed to registry successfully."
}

# Deploy to Kubernetes
deploy_to_kubernetes() {
    log_info "Deploying to Kubernetes..."
    
    # Check if namespace exists, create if not
    if ! kubectl get namespace "${K8S_NAMESPACE}" &> /dev/null; then
        log_info "Creating namespace ${K8S_NAMESPACE}..."
        kubectl create namespace "${K8S_NAMESPACE}"
    fi
    
    # Apply Kubernetes manifests
    log_info "Applying Kubernetes manifests..."
    
    # Apply ConfigMap and Secrets
    kubectl apply -f kubernetes/archer-configmap.yaml -n "${K8S_NAMESPACE}"
    
    # Apply Persistent Volume Claims
    kubectl apply -f kubernetes/archer-pvc.yaml -n "${K8S_NAMESPACE}"
    
    # Apply Deployment and HPA
    kubectl apply -f kubernetes/archer-deployment.yaml -n "${K8S_NAMESPACE}"
    
    # Apply Services
    kubectl apply -f kubernetes/archer-service.yaml -n "${K8S_NAMESPACE}"
    
    # Update deployment with new image
    log_info "Updating deployment with new image..."
    kubectl set image deployment/archer-core archer-core="${DOCKER_REGISTRY}/${DOCKER_IMAGE}:${VERSION}" -n "${K8S_NAMESPACE}"
    
    # Wait for rollout to complete
    log_info "Waiting for rollout to complete..."
    if kubectl rollout status deployment/archer-core -n "${K8S_NAMESPACE}" --timeout=300s; then
        log_success "Deployment rollout completed successfully."
    else
        log_error "Deployment rollout failed."
        kubectl describe deployment archer-core -n "${K8S_NAMESPACE}"
        exit 1
    fi
    
    # Verify deployment
    log_info "Verifying deployment..."
    kubectl get pods -n "${K8S_NAMESPACE}"
    kubectl get services -n "${K8S_NAMESPACE}"
    kubectl get hpa -n "${K8S_NAMESPACE}"
}

# Run health checks
run_health_checks() {
    log_info "Running health checks..."
    
    # Check if pods are running
    if kubectl get pods -n "${K8S_NAMESPACE}" | grep -q "Running"; then
        log_success "All pods are running."
    else
        log_error "Some pods are not running."
        kubectl get pods -n "${K8S_NAMESPACE}"
        exit 1
    fi
    
    # Check service endpoints
    if kubectl get endpoints -n "${K8S_NAMESPACE}" | grep -q "archer-core"; then
        log_success "Service endpoints are available."
    else
        log_error "Service endpoints are not available."
        exit 1
    fi
    
    # Check HPA status
    if kubectl get hpa -n "${K8S_NAMESPACE}" | grep -q "archer-core-hpa"; then
        log_success "HPA is configured."
    else
        log_warning "HPA configuration not found."
    fi
}

# Run smoke tests
run_smoke_tests() {
    log_info "Running smoke tests..."
    
    # Get service URL
    SERVICE_URL=$(kubectl get svc archer-core -n "${K8S_NAMESPACE}" -o jsonpath='{.status.loadBalancer.ingress[0].hostname}')
    
    if [ -z "${SERVICE_URL}" ]; then
        log_warning "Service URL not available yet. Using localhost for testing."
        SERVICE_URL="localhost:8000"
    fi
    
    # Test health endpoint
    if curl -sSf "http://${SERVICE_URL}/health" | grep -q "OK"; then
        log_success "Health check passed."
    else
        log_error "Health check failed."
        exit 1
    fi
    
    # Test API status
    if curl -sSf "http://${SERVICE_URL}/api/status" | grep -q "running"; then
        log_success "API status check passed."
    else
        log_error "API status check failed."
        exit 1
    fi
}

# Backup configuration
backup_configuration() {
    log_info "Backing up configuration..."
    
    # Create backup directory
    BACKUP_DIR="backups/${TIMESTAMP}"
    mkdir -p "${BACKUP_DIR}"
    
    # Copy Kubernetes manifests
    cp -r kubernetes/ "${BACKUP_DIR}/"
    
    # Copy configuration files
    cp -r config/ "${BACKUP_DIR}/"
    cp docker-compose.prod.yml "${BACKUP_DIR}/"
    
    # Create deployment info file
    cat > "${BACKUP_DIR}/deployment_info.txt" << EOF
ARCHER Deployment Backup
Timestamp: ${TIMESTAMP}
Version: ${VERSION}
Environment: ${DEPLOYMENT_ENV}
Namespace: ${K8S_NAMESPACE}
Docker Image: ${DOCKER_REGISTRY}/${DOCKER_IMAGE}:${VERSION}
EOF
    
    log_success "Configuration backed up to ${BACKUP_DIR}"
}

# Rollback function
rollback_deployment() {
    log_info "Rolling back deployment..."
    
    # Rollback to previous revision
    if kubectl rollout undo deployment/archer-core -n "${K8S_NAMESPACE}"; then
        log_info "Waiting for rollback to complete..."
        if kubectl rollout status deployment/archer-core -n "${K8S_NAMESPACE}" --timeout=300s; then
            log_success "Rollback completed successfully."
        else
            log_error "Rollback failed."
            exit 1
        fi
    else
        log_error "Rollback command failed."
        exit 1
    fi
}

# Main deployment function
main() {
    log_info "Starting ARCHER production deployment..."
    log_info "Environment: ${DEPLOYMENT_ENV}"
    log_info "Version: ${VERSION}"
    log_info "Namespace: ${K8S_NAMESPACE}"
    
    # Check prerequisites
    check_prerequisites
    
    # Build Docker image
    build_docker_image
    
    # Push Docker image
    push_docker_image
    
    # Deploy to Kubernetes
    deploy_to_kubernetes
    
    # Run health checks
    run_health_checks
    
    # Run smoke tests
    run_smoke_tests
    
    # Backup configuration
    backup_configuration
    
    log_success "ARCHER production deployment completed successfully!"
    log_success "Deployment details:"
    log_success "  - Environment: ${DEPLOYMENT_ENV}"
    log_success "  - Version: ${VERSION}"
    log_success "  - Namespace: ${K8S_NAMESPACE}"
    log_success "  - Docker Image: ${DOCKER_REGISTRY}/${DOCKER_IMAGE}:${VERSION}"
    log_success "  - Log File: ${LOG_FILE}"
}

# Parse command line arguments
while [[ $# -gt 0 ]]; do
    case $1 in
        --environment|-e)
            DEPLOYMENT_ENV="$2"
            shift 2
            ;;
        --namespace|-n)
            K8S_NAMESPACE="$2"
            shift 2
            ;;
        --version|-v)
            VERSION="$2"
            shift 2
            ;;
        --rollback|-r)
            rollback_deployment
            exit 0
            ;;
        --help|-h)
            echo "Usage: $0 [OPTIONS]"
            echo ""
            echo "Options:"
            echo "  -e, --environment   Deployment environment (default: production)"
            echo "  -n, --namespace     Kubernetes namespace (default: archer-production)"
            echo "  -v, --version       Deployment version (default: git commit hash)"
            echo "  -r, --rollback      Rollback to previous deployment"
            echo "  -h, --help          Show this help message"
            exit 0
            ;;
        *)
            echo "Unknown option: $1"
            exit 1
            ;;
    esac
done

# Run main function
main "$@"