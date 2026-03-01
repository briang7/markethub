# MarketHub

A multi-vendor marketplace built with **Nuxt 4** (Vue 3) and **Python FastAPI**, featuring product catalog, search, cart, checkout with Stripe, seller dashboard, and order management.

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Nuxt 4 + Vue 3 + Nuxt UI + Tailwind CSS 4 |
| GraphQL Client | Villus |
| State | Pinia |
| Backend | Python 3.11 + FastAPI |
| GraphQL API | Strawberry GraphQL |
| Database | MongoDB 7 (Beanie ODM) |
| Cache | Redis |
| Payments | Stripe (test mode) |
| Containers | Docker Compose |

## Quick Start

### Prerequisites

- Node.js 22+
- Docker & Docker Compose
- Redis running on port 6379

### Setup

```bash
# 1. Start MongoDB and backend
docker compose up -d

# 2. Seed the database
docker compose exec backend python -m scripts.seed

# 3. Install frontend dependencies and start dev server
cd frontend
npm install
npm run dev
```

Visit:
- **Frontend**: http://localhost:3100
- **API**: http://localhost:8000
- **GraphQL Playground**: http://localhost:8000/graphql

### Demo Accounts

All passwords: `password123`

| Role | Email |
|------|-------|
| Buyer | alice.johnson@example.com |
| Buyer | bob.smith@example.com |
| Seller (TechVault) | alex@techvault.com |
| Seller (EcoWear) | morgan@ecowear.com |
| Seller (HomeNest) | taylor@homenest.com |
| Seller (ActiveEdge) | jordan@activeedge.com |
| Seller (CraftHouse) | casey@crafthouse.com |

## Features

### Buyer Experience
- Browse products with filters (category, price, rating) and search
- Product detail with image gallery, variants, and reviews
- Cart with Redis-backed persistence
- Multi-step checkout with Stripe integration
- Order history with status tracking
- Wishlist

### Seller Experience
- Seller dashboard with revenue charts and KPIs
- Product management (create, edit, publish, archive)
- Order fulfillment with tracking
- Analytics

### Technical
- JWT authentication (access + refresh tokens)
- GraphQL API with cursor-based pagination
- MongoDB text search with faceted results
- Redis-cached cart (30-day TTL)
- Responsive design with dark mode
- Animated UI with page transitions

## Architecture

```
┌─────────────┐     GraphQL      ┌──────────────┐     ┌─────────┐
│   Nuxt 4    │ ◄──────────────► │   FastAPI     │ ◄──►│ MongoDB │
│   :3100     │     REST (auth)  │   :8000       │     │  :27017 │
└─────────────┘                  └──────┬───────┘     └─────────┘
                                        │
                                        ▼
                                 ┌──────────────┐
                                 │    Redis     │
                                 │  :6379 DB 2  │
                                 └──────────────┘
```

## Project Structure

```
markethub/
├── frontend/                  # Nuxt 4 app
│   ├── app/
│   │   ├── components/        # Vue components (product, cart, search, etc.)
│   │   ├── composables/       # useGraphql, useAuth, etc.
│   │   ├── graphql/           # Query and mutation strings
│   │   ├── layouts/           # default, seller
│   │   ├── pages/             # File-system routing
│   │   ├── plugins/           # Villus GraphQL client
│   │   └── stores/            # Pinia (auth, cart)
│   └── nuxt.config.ts
├── backend/                   # Python FastAPI
│   ├── app/
│   │   ├── api/               # REST endpoints
│   │   ├── graphql/           # Strawberry schema
│   │   ├── models/            # Beanie documents
│   │   ├── services/          # Business logic
│   │   └── middleware/        # JWT auth
│   ├── scripts/seed.py        # Database seeder
│   └── Dockerfile
├── docker-compose.yml
└── README.md
```
