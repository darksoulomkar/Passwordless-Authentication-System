# Deployment Guide

## Development Setup

### Quick Start (SQLite)
```bash
# Clone and setup
cd /home/omkar/Downloads/Final_hackathon
python setup.py

# Start server
python -m uvicorn app.main:app --reload

# Open browser
http://localhost:8000/docs
```

## Docker Deployment

### Single Container (Development)
```bash
# Build image
docker build -t passwordless-auth:latest .

# Run container
docker run -p 8000:8000 \
  -e DATABASE_URL="sqlite:///./auth.db" \
  -v $(pwd)/uploads:/app/uploads \
  passwordless-auth:latest
```

### Docker Compose (Recommended)
```bash
# Start all services
docker-compose up -d

# Check logs
docker-compose logs -f api

# Stop services
docker-compose down
```

Services:
- **API**: http://localhost:8000
- **pgAdmin**: http://localhost:5050
- **Database**: localhost:5432

## Production Deployment

### Prerequisites
- Ubuntu 20.04+ or similar Linux distribution
- Docker & Docker Compose installed
- SSL certificate (Let's Encrypt recommended)
- Domain name
- 2+ CPU cores, 4GB RAM

### Step 1: Server Setup
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
sudo apt install docker.io docker-compose -y
sudo usermod -aG docker $USER

# Create application directory
mkdir -p /opt/auth-app
cd /opt/auth-app
```

### Step 2: Configure Environment
```bash
# Clone or copy application files
git clone <repo-url> .

# Create production .env
cat > .env << EOF
DATABASE_URL=postgresql://authuser:$(openssl rand -base64 16)@db:5432/passwordless_auth
SECRET_KEY=$(openssl rand -base64 32)
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
FACE_RECOGNITION_THRESHOLD=0.6
ENVIRONMENT=production
DEBUG=false
EOF

# Secure permissions
chmod 600 .env
```

### Step 3: Update docker-compose.yml for Production
```yaml
version: '3.8'

services:
  db:
    image: postgres:15-alpine
    environment:
      POSTGRES_USER: authuser
      POSTGRES_PASSWORD: ${DB_PASSWORD}
      POSTGRES_DB: passwordless_auth
    volumes:
      - postgres_data:/var/lib/postgresql/data
    restart: always
    networks:
      - auth_network

  api:
    build: .
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: ${DATABASE_URL}
      SECRET_KEY: ${SECRET_KEY}
    depends_on:
      db:
        condition: service_healthy
    restart: always
    networks:
      - auth_network

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - /etc/letsencrypt:/etc/letsencrypt:ro
    depends_on:
      - api
    restart: always
    networks:
      - auth_network

volumes:
  postgres_data:

networks:
  auth_network:
```

### Step 4: Setup Nginx with SSL
```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx -y

# Obtain SSL certificate
sudo certbot certonly --standalone -d your-domain.com

# Create nginx.conf
cat > nginx.conf << 'EOF'
events {
    worker_connections 1024;
}

http {
    upstream api {
        server api:8000;
    }

    server {
        listen 80;
        server_name your-domain.com;
        return 301 https://$server_name$request_uri;
    }

    server {
        listen 443 ssl http2;
        server_name your-domain.com;

        ssl_certificate /etc/letsencrypt/live/your-domain.com/fullchain.pem;
        ssl_certificate_key /etc/letsencrypt/live/your-domain.com/privkey.pem;

        ssl_protocols TLSv1.2 TLSv1.3;
        ssl_ciphers HIGH:!aNULL:!MD5;
        ssl_prefer_server_ciphers on;

        client_max_body_size 50M;

        location / {
            proxy_pass http://api;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }
    }
}
EOF
```

### Step 5: Deploy
```bash
# Create and start services
docker-compose -f docker-compose.yml up -d

# Run migrations
docker-compose exec api alembic upgrade head

# Check status
docker-compose ps
docker-compose logs api
```

### Step 6: Monitoring & Maintenance

#### Health Checks
```bash
curl https://your-domain.com/health
```

#### Backup Database
```bash
docker-compose exec db pg_dump -U authuser passwordless_auth > backup.sql
```

#### View Logs
```bash
docker-compose logs -f api
docker-compose logs -f db
```

#### Update Application
```bash
git pull origin main
docker-compose build --no-cache
docker-compose up -d
```

## AWS Deployment (ECS + RDS)

### Setup RDS PostgreSQL
```bash
# AWS CLI
aws rds create-db-instance \
  --db-instance-identifier auth-db \
  --db-instance-class db.t3.micro \
  --engine postgres \
  --master-username authuser \
  --master-user-password <secure-password> \
  --allocated-storage 20
```

### Deploy to ECS
1. Create ECS cluster
2. Create task definition with Docker image
3. Configure RDS connection in environment variables
4. Launch ECS service
5. Configure Application Load Balancer
6. Setup auto-scaling policies

## Kubernetes Deployment

### Create Namespace
```bash
kubectl create namespace auth-app
```

### Secrets & ConfigMaps
```bash
# Create secrets
kubectl create secret generic auth-secrets \
  --from-literal=DATABASE_URL=postgresql://... \
  --from-literal=SECRET_KEY=... \
  -n auth-app

# Create configmap
kubectl create configmap auth-config \
  --from-literal=ENVIRONMENT=production \
  -n auth-app
```

### Deploy Application
```bash
# Apply deployment
kubectl apply -f k8s/deployment.yaml -n auth-app
kubectl apply -f k8s/service.yaml -n auth-app
kubectl apply -f k8s/ingress.yaml -n auth-app

# Check status
kubectl get pods -n auth-app
kubectl get svc -n auth-app
```

## Performance Optimization

### Database
- Enable connection pooling: `pool_size=20, max_overflow=0`
- Add indices on frequently queried columns
- Regular VACUUM and ANALYZE
- Backup strategy: Daily full backups, hourly incremental

### API
- Enable gzip compression
- Implement caching for device checks
- Use CDN for static assets
- Rate limiting on endpoints

### Monitoring
```bash
# Setup Prometheus metrics
# Setup Grafana dashboards
# Setup ELK stack for logs
# Setup alerts in PagerDuty/Opsgenie
```

## Troubleshooting

### Database Connection Issues
```bash
# Check connectivity
docker-compose exec api psql -h db -U authuser -d passwordless_auth -c "SELECT 1"

# View database logs
docker-compose logs db
```

### API Not Starting
```bash
# View logs
docker-compose logs api

# Check environment variables
docker-compose exec api env | grep DATABASE

# Recreate containers
docker-compose down --volumes
docker-compose up -d
```

### Facial Recognition Issues
```bash
# Install face_recognition dependencies
pip install dlib face_recognition

# Test facial service
python -c "from app.services.facial_service import FacialRecognitionService; print('OK')"
```

## Scaling Considerations

### Horizontal Scaling
- Use load balancer (ALB/NLB)
- Run multiple API instances
- Use PgBouncer for connection pooling
- Cache with Redis

### Vertical Scaling
- Increase instance size
- Upgrade database tier
- Optimize queries with better indices

### Separate Services (Long-term)
- Facial recognition as separate microservice
- Bluetooth device checking as async worker
- OTP delivery with message queue

## Security Checklist

- [ ] Change all default passwords
- [ ] Enable SSL/TLS
- [ ] Setup firewall rules
- [ ] Enable database encryption
- [ ] Rotate JWT secret periodically
- [ ] Setup API rate limiting
- [ ] Enable audit logging
- [ ] Regular security patches
- [ ] Backup encryption keys separately
- [ ] Setup intrusion detection
- [ ] Enable WAF rules
- [ ] Regular penetration testing

---

**For questions or issues, contact the development team.**
