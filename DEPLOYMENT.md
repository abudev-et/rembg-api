# VPS Deployment Guide

This guide covers deploying the Portrait Background Remover API to a Virtual Private Server (VPS).

## Prerequisites

### VPS Requirements

- **Minimum**: 2GB RAM, 1 CPU core, 20GB storage
- **Recommended**: 4GB RAM, 2 CPU cores, 40GB storage
- **Operating System**: Ubuntu 20.04+ or CentOS 8+
- **Internet access** for AI model downloads

### Software Requirements

- Docker Engine 20.10+
- Docker Compose 2.0+
- Git
- (Optional) Nginx for reverse proxy
- (Optional) SSL certificates

## Step 1: Server Setup

### Update System

```bash
# Ubuntu/Debian
sudo apt update && sudo apt upgrade -y

# CentOS/RHEL
sudo yum update -y
```

### Install Docker

```bash
# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Start and enable Docker
sudo systemctl start docker
sudo systemctl enable docker

# Add user to docker group
sudo usermod -aG docker $USER
```

### Install Docker Compose

```bash
# Download Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose

# Make executable
sudo chmod +x /usr/local/bin/docker-compose

# Verify installation
docker-compose --version
```

## Step 2: Application Deployment

### Clone Repository

```bash
# Clone the application
git clone <repository-url>
cd portrait-bg-api

# Copy environment file
cp .env.example .env
```

### Configure Environment

Edit `.env` file:

```bash
nano .env
```

Key settings for production:

```env
# Production settings
DEBUG=false
WORKERS=4
LOG_LEVEL=INFO

# Security
RATE_LIMIT_REQUESTS=20
RATE_LIMIT_WINDOW=60
MAX_FILE_SIZE=10485760

# CORS (restrict to your domain)
CORS_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
```

## Step 3: Deploy Application

### Basic Deployment

```bash
# Build and start
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f portrait-bg-api
```

### Production Deployment with Nginx

```bash
# Start with nginx reverse proxy
docker-compose --profile production up -d
```

## Step 4: SSL Certificate Setup

### Option 1: Let's Encrypt (Recommended)

```bash
# Install certbot
sudo apt install certbot python3-certbot-nginx

# Get SSL certificate
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com

# Auto-renewal
sudo crontab -e
# Add: 0 12 * * * /usr/bin/certbot renew --quiet
```

### Option 2: Self-signed Certificate

```bash
# Create SSL directory
mkdir -p ssl

# Generate self-signed certificate
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
    -keyout ssl/nginx.key \
    -out ssl/nginx.crt
```

## Step 5: Nginx Configuration

Create `nginx.conf`:

```nginx
events {
    worker_connections 1024;
}

http {
    upstream portrait_api {
        server portrait-bg-api:8000;
    }

    # HTTP redirect to HTTPS
    server {
        listen 80;
        server_name yourdomain.com www.yourdomain.com;
        return 301 https://$server_name$request_uri;
    }

    # HTTPS server
    server {
        listen 443 ssl http2;
        server_name yourdomain.com www.yourdomain.com;

        ssl_certificate /etc/nginx/ssl/nginx.crt;
        ssl_certificate_key /etc/nginx/ssl/nginx.key;
        
        ssl_protocols TLSv1.2 TLSv1.3;
        ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512;
        ssl_prefer_server_ciphers off;

        client_max_body_size 10M;

        location / {
            proxy_pass http://portrait_api;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            
            # Timeout settings
            proxy_connect_timeout 60s;
            proxy_send_timeout 60s;
            proxy_read_timeout 60s;
        }
    }
}
```

## Step 6: Firewall Configuration

### UFW (Ubuntu)

```bash
# Enable firewall
sudo ufw enable

# Allow SSH
sudo ufw allow ssh

# Allow HTTP/HTTPS
sudo ufw allow 80
sudo ufw allow 443

# Check status
sudo ufw status
```

### iptables (CentOS)

```bash
# Allow HTTP/HTTPS
sudo iptables -A INPUT -p tcp --dport 80 -j ACCEPT
sudo iptables -A INPUT -p tcp --dport 443 -j ACCEPT

# Save rules
sudo service iptables save
```

## Step 7: Monitoring and Maintenance

### Health Monitoring

```bash
# Create health check script
cat > healthcheck.sh << 'EOF'
#!/bin/bash
response=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/health)
if [ $response != "200" ]; then
    echo "Health check failed: $response"
    docker-compose restart portrait-bg-api
fi
EOF

chmod +x healthcheck.sh

# Add to crontab (every 5 minutes)
crontab -e
# Add: */5 * * * * /path/to/healthcheck.sh
```

### Log Management

```bash
# View logs
docker-compose logs -f portrait-bg-api

# Log rotation (add to crontab)
0 0 * * * docker system prune -f --volumes
```

### Backup Configuration

```bash
# Backup application and configuration
tar -czf portrait-bg-api-backup-$(date +%Y%m%d).tar.gz \
    .env docker-compose.yml nginx.conf ssl/

# Backup Docker volumes
docker run --rm -v portrait-bg-api_model_cache:/data \
    -v $(pwd):/backup alpine tar czf /backup/model-cache-backup.tar.gz -C /data .
```

## Step 8: Performance Optimization

### System Tuning

```bash
# Optimize system limits
echo "* soft nofile 65536" >> /etc/security/limits.conf
echo "* hard nofile 65536" >> /etc/security/limits.conf

# Optimize network settings
echo "net.core.somaxconn = 65536" >> /etc/sysctl.conf
echo "net.ipv4.tcp_max_syn_backlog = 65536" >> /etc/sysctl.conf
sysctl -p
```

### Docker Optimization

```bash
# Clean up unused images
docker system prune -f

# Monitor resource usage
docker stats portrait-bg-api
```

## Step 9: Scaling

### Horizontal Scaling

```bash
# Scale to multiple instances
docker-compose up -d --scale portrait-bg-api=3

# Update nginx.conf for load balancing
upstream portrait_api {
    server portrait-bg-api:8000;
    # Add more instances as needed
}
```

### Resource Scaling

Update `.env` for better performance:

```env
# Increase workers based on CPU cores
WORKERS=8

# Adjust rate limits for higher traffic
RATE_LIMIT_REQUESTS=50
RATE_LIMIT_WINDOW=60

# Increase timeout for large images
REQUEST_TIMEOUT=600
```

## Troubleshooting

### Common Issues

1. **Container won't start**
   ```bash
   docker-compose logs portrait-bg-api
   # Check for permission issues, port conflicts
   ```

2. **Model download fails**
   ```bash
   # Check internet connection
   curl -I https://github.com/danielgatis/rembg/releases/
   
   # Clear cache and retry
   docker-compose down -v
   docker-compose up -d
   ```

3. **High memory usage**
   ```bash
   # Monitor memory
   docker stats portrait-bg-api
   
   # Reduce workers or use smaller model
   # Edit .env: WORKERS=2, MODEL_NAME=u2netp
   ```

4. **Slow performance**
   ```bash
   # Check disk space
   df -h
   
   # Monitor CPU usage
   top
   
   # Consider adding more RAM or CPU cores
   ```

### Emergency Recovery

```bash
# Restart all services
docker-compose restart

# Full reset (data loss!)
docker-compose down -v
docker-compose up -d

# Restore from backup
tar -xzf portrait-bg-api-backup-YYYYMMDD.tar.gz
```

## Security Considerations

1. **Regular Updates**: Keep Docker and system packages updated
2. **Access Control**: Use SSH keys, disable password auth
3. **Network Security**: Configure firewall properly
4. **SSL/TLS**: Always use HTTPS in production
5. **Monitoring**: Set up alerts for unusual activity

## Support

For issues with:
- **Application**: Check GitHub issues
- **Deployment**: Review logs and configuration
- **Performance**: Monitor resource usage
- **Security**: Follow security best practices
