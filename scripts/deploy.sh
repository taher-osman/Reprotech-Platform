#!/bin/bash

# Reprotech Authentication System - Deployment Script
# This script automates the deployment process for different environments

set -e  # Exit on any error

# =============================================================================
# Configuration
# =============================================================================

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"
DOCKER_DIR="$PROJECT_DIR/docker"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Default values
ENVIRONMENT="development"
SKIP_BUILD=false
SKIP_TESTS=false
VERBOSE=false
FORCE=false

# =============================================================================
# Helper Functions
# =============================================================================

log() {
    echo -e "${BLUE}[$(date +'%Y-%m-%d %H:%M:%S')]${NC} $1"
}

success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

error() {
    echo -e "${RED}[ERROR]${NC} $1"
    exit 1
}

usage() {
    cat << EOF
Reprotech Authentication System - Deployment Script

Usage: $0 [OPTIONS] COMMAND

Commands:
    deploy          Deploy the application
    start           Start the services
    stop            Stop the services
    restart         Restart the services
    logs            Show service logs
    status          Show service status
    clean           Clean up containers and volumes
    backup          Backup database
    restore         Restore database from backup

Options:
    -e, --env ENV           Environment (development|staging|production) [default: development]
    -s, --skip-build        Skip building Docker images
    -t, --skip-tests        Skip running tests
    -v, --verbose           Enable verbose output
    -f, --force             Force operation without confirmation
    -h, --help              Show this help message

Examples:
    $0 deploy                           # Deploy in development mode
    $0 -e production deploy             # Deploy in production mode
    $0 -e staging --skip-tests deploy   # Deploy in staging, skip tests
    $0 logs backend                     # Show backend service logs
    $0 backup                           # Backup database

EOF
}

check_dependencies() {
    log "Checking dependencies..."
    
    # Check Docker
    if ! command -v docker &> /dev/null; then
        error "Docker is not installed. Please install Docker first."
    fi
    
    # Check Docker Compose
    if ! command -v docker-compose &> /dev/null; then
        error "Docker Compose is not installed. Please install Docker Compose first."
    fi
    
    # Check if Docker daemon is running
    if ! docker info &> /dev/null; then
        error "Docker daemon is not running. Please start Docker first."
    fi
    
    success "All dependencies are available"
}

setup_environment() {
    log "Setting up environment for: $ENVIRONMENT"
    
    cd "$DOCKER_DIR"
    
    # Copy environment file if it doesn't exist
    if [[ ! -f .env ]]; then
        if [[ -f .env.example ]]; then
            cp .env.example .env
            warning "Created .env file from .env.example. Please review and update the configuration."
        else
            error ".env.example file not found. Cannot create environment configuration."
        fi
    fi
    
    # Set environment-specific configurations
    case $ENVIRONMENT in
        development)
            export COMPOSE_FILE="docker-compose.yml"
            export COMPOSE_PROJECT_NAME="reprotech-auth-dev"
            ;;
        staging)
            export COMPOSE_FILE="docker-compose.yml:docker-compose.staging.yml"
            export COMPOSE_PROJECT_NAME="reprotech-auth-staging"
            ;;
        production)
            export COMPOSE_FILE="docker-compose.yml:docker-compose.prod.yml"
            export COMPOSE_PROJECT_NAME="reprotech-auth-prod"
            ;;
        *)
            error "Unknown environment: $ENVIRONMENT"
            ;;
    esac
    
    success "Environment setup complete"
}

run_tests() {
    if [[ $SKIP_TESTS == true ]]; then
        warning "Skipping tests as requested"
        return 0
    fi
    
    log "Running tests..."
    
    # Backend tests
    log "Running backend tests..."
    cd "$PROJECT_DIR/backend"
    if [[ -f requirements-dev.txt ]]; then
        python -m pytest tests/ --cov=src --cov-report=term-missing
    else
        warning "Backend tests not configured"
    fi
    
    # Frontend tests
    log "Running frontend tests..."
    cd "$PROJECT_DIR/frontend"
    if [[ -f package.json ]] && grep -q "test" package.json; then
        npm test -- --coverage --watchAll=false
    else
        warning "Frontend tests not configured"
    fi
    
    success "All tests passed"
}

build_images() {
    if [[ $SKIP_BUILD == true ]]; then
        warning "Skipping build as requested"
        return 0
    fi
    
    log "Building Docker images..."
    cd "$DOCKER_DIR"
    
    # Build images
    docker-compose build --parallel
    
    success "Docker images built successfully"
}

deploy_services() {
    log "Deploying services..."
    cd "$DOCKER_DIR"
    
    # Pull latest images for base services
    docker-compose pull postgres redis
    
    # Start services
    docker-compose up -d
    
    # Wait for services to be healthy
    log "Waiting for services to be ready..."
    sleep 10
    
    # Check service health
    check_service_health
    
    success "Services deployed successfully"
}

check_service_health() {
    log "Checking service health..."
    cd "$DOCKER_DIR"
    
    local max_attempts=30
    local attempt=1
    
    while [[ $attempt -le $max_attempts ]]; do
        log "Health check attempt $attempt/$max_attempts"
        
        # Check backend health
        if curl -f http://localhost:5001/api/health &> /dev/null; then
            success "Backend service is healthy"
            break
        fi
        
        if [[ $attempt -eq $max_attempts ]]; then
            error "Services failed to become healthy within timeout"
        fi
        
        sleep 5
        ((attempt++))
    done
}

show_logs() {
    cd "$DOCKER_DIR"
    local service=${1:-}
    
    if [[ -n $service ]]; then
        docker-compose logs -f "$service"
    else
        docker-compose logs -f
    fi
}

show_status() {
    cd "$DOCKER_DIR"
    docker-compose ps
}

start_services() {
    log "Starting services..."
    cd "$DOCKER_DIR"
    docker-compose start
    success "Services started"
}

stop_services() {
    log "Stopping services..."
    cd "$DOCKER_DIR"
    docker-compose stop
    success "Services stopped"
}

restart_services() {
    log "Restarting services..."
    cd "$DOCKER_DIR"
    docker-compose restart
    success "Services restarted"
}

clean_up() {
    if [[ $FORCE != true ]]; then
        echo -n "This will remove all containers and volumes. Are you sure? (y/N): "
        read -r response
        if [[ ! $response =~ ^[Yy]$ ]]; then
            log "Operation cancelled"
            exit 0
        fi
    fi
    
    log "Cleaning up containers and volumes..."
    cd "$DOCKER_DIR"
    
    docker-compose down -v --remove-orphans
    docker system prune -f
    
    success "Cleanup completed"
}

backup_database() {
    log "Creating database backup..."
    cd "$DOCKER_DIR"
    
    local backup_file="backup_$(date +%Y%m%d_%H%M%S).sql"
    local backup_dir="$PROJECT_DIR/backups"
    
    mkdir -p "$backup_dir"
    
    docker-compose exec -T postgres pg_dump -U reprotech_user reprotech_auth > "$backup_dir/$backup_file"
    
    success "Database backup created: $backup_dir/$backup_file"
}

restore_database() {
    local backup_file=${1:-}
    
    if [[ -z $backup_file ]]; then
        error "Please specify backup file path"
    fi
    
    if [[ ! -f $backup_file ]]; then
        error "Backup file not found: $backup_file"
    fi
    
    if [[ $FORCE != true ]]; then
        echo -n "This will overwrite the current database. Are you sure? (y/N): "
        read -r response
        if [[ ! $response =~ ^[Yy]$ ]]; then
            log "Operation cancelled"
            exit 0
        fi
    fi
    
    log "Restoring database from: $backup_file"
    cd "$DOCKER_DIR"
    
    docker-compose exec -T postgres psql -U reprotech_user -d reprotech_auth < "$backup_file"
    
    success "Database restored successfully"
}

# =============================================================================
# Main Script Logic
# =============================================================================

main() {
    # Parse command line arguments
    while [[ $# -gt 0 ]]; do
        case $1 in
            -e|--env)
                ENVIRONMENT="$2"
                shift 2
                ;;
            -s|--skip-build)
                SKIP_BUILD=true
                shift
                ;;
            -t|--skip-tests)
                SKIP_TESTS=true
                shift
                ;;
            -v|--verbose)
                VERBOSE=true
                set -x
                shift
                ;;
            -f|--force)
                FORCE=true
                shift
                ;;
            -h|--help)
                usage
                exit 0
                ;;
            deploy|start|stop|restart|logs|status|clean|backup|restore)
                COMMAND="$1"
                shift
                break
                ;;
            *)
                error "Unknown option: $1"
                ;;
        esac
    done
    
    # Check if command is provided
    if [[ -z ${COMMAND:-} ]]; then
        error "No command specified. Use -h for help."
    fi
    
    # Validate environment
    if [[ ! $ENVIRONMENT =~ ^(development|staging|production)$ ]]; then
        error "Invalid environment: $ENVIRONMENT. Must be development, staging, or production."
    fi
    
    # Execute command
    case $COMMAND in
        deploy)
            check_dependencies
            setup_environment
            run_tests
            build_images
            deploy_services
            ;;
        start)
            setup_environment
            start_services
            ;;
        stop)
            setup_environment
            stop_services
            ;;
        restart)
            setup_environment
            restart_services
            ;;
        logs)
            setup_environment
            show_logs "$1"
            ;;
        status)
            setup_environment
            show_status
            ;;
        clean)
            setup_environment
            clean_up
            ;;
        backup)
            setup_environment
            backup_database
            ;;
        restore)
            setup_environment
            restore_database "$1"
            ;;
        *)
            error "Unknown command: $COMMAND"
            ;;
    esac
}

# Run main function with all arguments
main "$@"

