# CLAUDE.md - MarketHub

## Project Overview

MarketHub is a multi-vendor marketplace built with Nuxt 4 (Vue 3) + Python FastAPI + MongoDB. It demonstrates a full-stack e-commerce platform with product catalog, cart, checkout, seller dashboard, and search.

## Tech Stack

- **Frontend**: Nuxt 4, Vue 3, Nuxt UI, Tailwind CSS 4, Villus (GraphQL), Pinia
- **Backend**: Python 3.11, FastAPI, Strawberry GraphQL, Beanie (MongoDB ODM)
- **Database**: MongoDB 7 (Docker)
- **Cache**: Redis (DB 2)
- **Payments**: Stripe (test mode)
- **Containers**: Docker Compose

## Development Commands

```bash
# Start everything
docker compose up -d          # MongoDB + backend on :8000
cd frontend && npm run dev    # Nuxt on :3100

# Backend only
docker compose up -d mongodb
docker compose up backend

# Seed database
docker compose exec backend python -m scripts.seed

# Frontend build
cd frontend && npm run build
```

## Ports

| Service | Port |
|---------|------|
| Nuxt dev | 3100 |
| FastAPI | 8000 |
| MongoDB | 27017 |
| Redis | 6379 (DB 2) |

## Project Structure

```
markethub/
├── frontend/          # Nuxt 4 app
│   └── app/
│       ├── components/
│       ├── composables/
│       ├── graphql/
│       ├── layouts/
│       ├── pages/
│       ├── plugins/
│       └── stores/
├── backend/           # FastAPI app
│   └── app/
│       ├── api/       # REST endpoints (auth, health, payments, webhooks)
│       ├── graphql/   # Strawberry schema, queries, mutations
│       ├── models/    # Beanie documents
│       ├── services/  # Business logic (auth, cart)
│       └── middleware/
└── docker-compose.yml
```

## Demo Accounts

Password for all: `password123`

**Buyers**: alice.johnson@example.com, bob.smith@example.com
**Sellers**: alex@techvault.com, morgan@ecowear.com, taylor@homenest.com

## API Endpoints

- `GET /health` - Health check
- `POST /auth/register` - User registration
- `POST /auth/login` - User login
- `POST /auth/refresh` - Token refresh
- `POST /graphql` - GraphQL endpoint
- `POST /payments/create-intent` - Stripe PaymentIntent
- `POST /webhooks/stripe` - Stripe webhook
