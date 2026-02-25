# Portrait Background Remover API

A FastAPI-based service for removing backgrounds from portrait images using AI. Built with production-ready deployment in mind.

## Features

- **AI-powered background removal** using rembg library
- **Production-ready** with Docker, Gunicorn, and health checks
- **Security features** including rate limiting and file validation
- **Structured logging** with JSON format support
- **Environment-based configuration** for easy deployment
- **Health monitoring** with `/health` and `/ready` endpoints
- **CORS support** for web applications

## Quick Start

### Using Docker Compose (Recommended)

1. Clone the repository:
```bash
git clone <repository-url>
cd portrait-bg-api
```

2. Copy environment file:
```bash
cp .env.example .env
```

3. Start the service:
```bash
docker-compose up -d
```

4. Check the API:
```bash
curl http://localhost:8000/health
```

### Using Docker directly

```bash
# Build the image
docker build -t portrait-bg-api .

# Run the container
docker run -p 8000:8000 portrait-bg-api
```

### Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run the server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

## API Endpoints

### `POST /remove-bg`
Remove background from an uploaded image.

**Request:**
- Content-Type: `multipart/form-data`
- Field: `file` (image file)

**Response:**
- Content-Type: `image/png`
- Background-removed image

**Example:**
```bash
curl -X POST "http://localhost:8000/remove-bg" \
     -H "accept: image/png" \
     -H "Content-Type: multipart/form-data" \
     -F "file=@portrait.jpg"
```

### `GET /health`
Basic health check endpoint.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": 1640995200.0,
  "version": "1.0.0"
}
```

### `GET /ready`
Readiness check - verifies AI model is loaded.

**Response:**
```json
{
  "status": "ready",
  "timestamp": 1640995200.0,
  "model": "u2net",
  "memory_usage": 45.2
}
```

### `GET /docs`
Interactive API documentation (Swagger UI).

## Configuration

The application can be configured using environment variables. See `.env.example` for all available options.

### Key Configuration Options

- `MODEL_NAME`: AI model to use (`u2net`, `birefnet-portrait`, etc.)
- `MAX_FILE_SIZE`: Maximum upload file size in bytes (default: 10MB)
- `RATE_LIMIT_REQUESTS`: Number of requests allowed per window (default: 10)
- `RATE_LIMIT_WINDOW`: Time window for rate limiting in seconds (default: 60)
- `WORKERS`: Number of Gunicorn worker processes (default: 4)
- `LOG_LEVEL`: Logging level (`DEBUG`, `INFO`, `WARNING`, `ERROR`)
- `LOG_FORMAT`: Log format (`json` or `text`)

## Supported Image Formats

- JPEG (.jpg, .jpeg)
- PNG (.png)
- WebP (.webp)
- TIFF (.tiff)

## Security Features

- **Rate limiting**: Prevents abuse by limiting requests per IP
- **File validation**: Checks file size and extensions
- **CORS protection**: Configurable cross-origin resource sharing
- **Non-root container**: Runs as non-root user for security

## Monitoring

### Health Checks

The service includes built-in health checks:

- **Container health check**: Docker automatically monitors service health
- **Application health**: `/health` endpoint for basic status
- **Readiness check**: `/ready` endpoint verifies AI model is loaded

### Logging

Structured logging in JSON format with:
- Request tracking
- Error details
- Performance metrics
- Security events

## Deployment

### Docker Compose (Production)

```bash
# Start with nginx reverse proxy
docker-compose --profile production up -d

# View logs
docker-compose logs -f portrait-bg-api

# Scale workers
docker-compose up -d --scale portrait-bg-api=2
```

### Environment Setup

1. Copy `.env.example` to `.env`
2. Adjust configuration values
3. Set up SSL certificates if using HTTPS
4. Configure firewall rules

### Performance Tuning

- Adjust `WORKERS` based on CPU cores (2x CPU cores is typical)
- Set appropriate `MAX_FILE_SIZE` for your use case
- Tune rate limiting based on expected traffic
- Monitor memory usage with different AI models

## Development

### Project Structure

```
portrait-bg-api/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI application
│   ├── config.py        # Configuration management
│   ├── model.py         # AI model loading
│   ├── processor.py     # Image processing
│   ├── middleware.py    # Rate limiting middleware
│   └── logging_config.py # Logging configuration
├── Dockerfile           # Multi-stage Docker build
├── docker-compose.yml   # Docker Compose configuration
├── gunicorn_conf.py     # Gunicorn configuration
├── requirements.txt     # Python dependencies
└── .env.example         # Environment variables template
```

### Adding New Features

1. Update configuration in `app/config.py`
2. Add endpoints in `app/main.py`
3. Update tests and documentation
4. Rebuild Docker image

## Troubleshooting

### Common Issues

1. **Model download fails**: Check internet connection and disk space
2. **Memory errors**: Reduce `WORKERS` or use smaller AI model
3. **Slow processing**: Consider GPU acceleration or smaller images
4. **Rate limiting**: Adjust `RATE_LIMIT_REQUESTS` and `RATE_LIMIT_WINDOW`

### Health Check Failures

```bash
# Check container status
docker-compose ps

# View application logs
docker-compose logs portrait-bg-api

# Test health endpoint
curl http://localhost:8000/health
```

## License

[Add your license information here]

## Contributing

[Add contribution guidelines here]
