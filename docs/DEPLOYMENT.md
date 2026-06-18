# Production Deployment Guide

## Prerequisites

- Linux server (Ubuntu 22.04+ recommended) or cloud VM
- Docker 24+ and Docker Compose v2
- Domain name with SSL certificate
- PostgreSQL 16 (managed or self-hosted)
- Redis 7 (managed or self-hosted)
- AI provider API keys (OpenAI, Anthropic, and/or Gemini)

## Environment Configuration

Copy and configure production environment variables:

```bash
cp .env.example .env
```

**Critical production settings:**

```env
APP_ENV=production
DEBUG=false
SECRET_KEY=<generate-64-char-random-string>
JWT_SECRET_KEY=<generate-64-char-random-string>
CSRF_SECRET=<generate-random-string>

DATABASE_URL=postgresql+asyncpg://user:pass@db-host:5432/sdlc_orchestrator
DATABASE_URL_SYNC=postgresql://user:pass@db-host:5432/sdlc_orchestrator

REDIS_URL=redis://redis-host:6379/0
CELERY_BROKER_URL=redis://redis-host:6379/1
CELERY_RESULT_BACKEND=redis://redis-host:6379/2

ALLOWED_ORIGINS=https://your-domain.com

OPENAI_API_KEY=sk-...
ANTHROPIC_API_KEY=sk-ant-...
GEMINI_API_KEY=...

GOOGLE_CLIENT_ID=...
GOOGLE_CLIENT_SECRET=...
GOOGLE_REDIRECT_URI=https://api.your-domain.com/api/v1/auth/google/callback
```

Generate secrets:
```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

## Docker Compose Production

Create `docker-compose.prod.yml`:

```yaml
services:
  backend:
    build: ./backend
    restart: always
    env_file: .env
    command: >
      sh -c "alembic upgrade head &&
             gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000"
    deploy:
      replicas: 2
      resources:
        limits:
          memory: 1G

  celery-worker:
    build: ./backend
    restart: always
    env_file: .env
    command: celery -A app.workers.celery_app worker --loglevel=info --concurrency=4
    deploy:
      replicas: 2

  frontend:
    build: ./frontend
    restart: always
    ports:
      - "80:80"
      - "443:443"
```

Deploy:
```bash
docker compose -f docker-compose.prod.yml up -d
```

## Database Migration

```bash
docker compose exec backend alembic upgrade head
```

## SSL/TLS

Place SSL certificates and configure nginx reverse proxy:

```nginx
server {
    listen 443 ssl http2;
    server_name your-domain.com;

    ssl_certificate /etc/ssl/certs/your-domain.crt;
    ssl_certificate_key /etc/ssl/private/your-domain.key;

    location / {
        proxy_pass http://frontend:80;
    }

    location /api/ {
        proxy_pass http://backend:8000/api/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## Kubernetes (Optional)

For large-scale deployments:

1. Deploy PostgreSQL via Cloud SQL / RDS / managed service
2. Deploy Redis via ElastiCache / managed service
3. Create Kubernetes deployments for backend, celery-worker, frontend
4. Configure Ingress with cert-manager for SSL
5. Set secrets via Kubernetes Secrets or external vault

## Monitoring

Recommended stack:
- **Logs**: Structured JSON logging → ELK / CloudWatch
- **Metrics**: Prometheus + Grafana
- **Errors**: Sentry integration
- **Uptime**: Health check on `/health`

## Backup Strategy

| Component | Frequency | Retention |
|-----------|-----------|-----------|
| PostgreSQL | Daily automated | 30 days |
| File uploads | Daily sync to S3 | 90 days |
| Redis | Not required (transient) | N/A |

```bash
pg_dump -h db-host -U sdlc sdlc_orchestrator | gzip > backup_$(date +%Y%m%d).sql.gz
```

## Scaling Guidelines

| Load | Backend Replicas | Celery Workers | DB |
|------|-----------------|----------------|-----|
| < 100 users | 2 | 2 | db.t3.medium |
| 100-1000 | 4 | 4 | db.r6g.large |
| 1000+ | 8+ | 8+ | db.r6g.xlarge + read replicas |

## Post-Deployment Checklist

- [ ] All secrets rotated from defaults
- [ ] SSL certificate installed and auto-renewal configured
- [ ] Database migrations applied
- [ ] Health check endpoint responding
- [ ] Admin user created
- [ ] AI provider keys validated
- [ ] Backup jobs scheduled
- [ ] Monitoring alerts configured
- [ ] Rate limiting verified
- [ ] CORS origins restricted to production domain

## Rollback Procedure

```bash
# Rollback database
docker compose exec backend alembic downgrade -1

# Rollback containers
docker compose pull
docker compose up -d --force-recreate
```

## Support

For issues, check logs:
```bash
docker compose logs -f backend
docker compose logs -f celery-worker
```
