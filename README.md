# MarketHub

A full-featured multi-vendor marketplace built with **Nuxt 4** (Vue 3) and **Python FastAPI**. Sellers create storefronts, list products, and track analytics. Buyers browse, search, filter, add to cart, and check out with Stripe — all powered by a Strawberry GraphQL API backed by MongoDB and Redis.

**Live:** https://markethub-c8787.web.app
**API:** https://markethub-api-583736339516.us-central1.run.app

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Nuxt 4 + Vue 3 Composition API |
| UI | Nuxt UI 4 + Tailwind CSS 4 |
| State | Pinia |
| Charts | Apache ECharts (vue-echarts) |
| Payments | Stripe Elements (@stripe/stripe-js) |
| Backend | Python 3.11 + FastAPI |
| GraphQL | Strawberry GraphQL |
| Database | MongoDB 7 (Beanie async ODM) |
| Cache | Redis (Upstash) |
| Auth | JWT (access + refresh tokens) |
| Testing | pytest + mongomock-motor + fakeredis |
| Frontend Hosting | Firebase Hosting |
| Backend Hosting | Google Cloud Run |
| CI/CD | GitHub Actions |

## Features

### Buyer Experience
- **Product browsing** with faceted filters (category, price range, rating, vendor)
- **Full-text search** with autocomplete suggestions and faceted results
- **Product detail** pages with image galleries, variant selection, and customer reviews
- **Persistent cart** — Redis-backed for logged-in users, localStorage for guests, auto-synced on login
- **Multi-step checkout** with Stripe Elements (Shipping → Payment → Review → Confirmation)
- **Order history** with expandable details, item breakdown, shipping address, and tracking info
- **Wishlist** — save products for later, remove with one click
- **Responsive design** with dark mode support and smooth page transitions

### Seller Experience
- **Analytics dashboard** with animated KPI counters and 3 interactive ECharts:
  - Revenue overview (30-day area chart)
  - Orders by status (donut chart)
  - Top products by revenue (horizontal bar chart)
- **Product management** — create, edit, publish, and archive products with variants
- **Order fulfillment** — view and manage orders from your storefront
- **Public storefront** — branded vendor pages with banner, logo, stats, and product grid

### Technical Highlights
- **GraphQL API** — 15 queries + 12 mutations via Strawberry GraphQL
- **Relay-style cursor pagination** for scalable product listing
- **MongoDB text search** with `$facet` aggregation for search facets (categories, price ranges)
- **JWT authentication** with access/refresh tokens and role-based access (buyer/seller/admin)
- **Hybrid cart** — guest carts in localStorage merge with server cart on login
- **Redis caching** — cart state cached with 30-day TTL
- **ECharts tree-shaking** — only imported chart types are bundled
- **Stripe Elements** — PCI-compliant card input, never touches raw card data
- **Backend test suite** — pytest with mongomock-motor and fakeredis for isolated testing

## Quick Start

### Prerequisites

- Node.js 22+
- Docker & Docker Compose
- Redis running locally on port 6379 (or use Docker)

### Setup

```bash
# 1. Start MongoDB and backend
docker compose up -d

# 2. Seed the database with demo data
docker compose exec backend python -m scripts.seed

# 3. Install frontend dependencies and start dev server
cd frontend
npm install
npm run dev
```

Visit:
- **Frontend:** http://localhost:3100
- **API:** http://localhost:8000
- **GraphQL Playground:** http://localhost:8000/graphql

### Demo Accounts

All passwords: `password123`

| Role | Email | Store |
|------|-------|-------|
| Buyer | alice.johnson@example.com | — |
| Buyer | bob.smith@example.com | — |
| Seller | alex@techvault.com | TechVault |
| Seller | morgan@ecowear.com | EcoWear |
| Seller | taylor@homenest.com | HomeNest |
| Seller | jordan@activeedge.com | ActiveEdge |
| Seller | casey@crafthouse.com | CraftHouse |

### Seed Data

- 29 products across 5 vendor stores
- 24 categories in a nested tree (7 root categories with subcategories)
- 10 buyer accounts + 5 seller accounts
- 50 orders with realistic status distribution
- 29 product reviews with ratings

## Architecture

```
┌─────────────────┐        GraphQL / REST        ┌──────────────────┐
│                 │ ◄──────────────────────────► │                  │
│   Nuxt 4        │                              │   FastAPI        │
│   Vue 3 SPA     │    Stripe Elements           │   Strawberry GQL │
│   Pinia Stores  │ ──────────────────────────► │   Beanie ODM     │
│   ECharts       │                              │   JWT Auth       │
│                 │                              │                  │
│   :3100 (dev)   │                              │   :8000          │
└─────────────────┘                              └────────┬─────────┘
                                                          │
                                              ┌───────────┴───────────┐
                                              │                       │
                                       ┌──────┴──────┐       ┌───────┴──────┐
                                       │  MongoDB 7  │       │    Redis     │
                                       │  (Atlas)    │       │  (Upstash)   │
                                       │  Documents  │       │  Cart Cache  │
                                       └─────────────┘       └──────────────┘
```

## Project Structure

```
markethub/
├── frontend/                      # Nuxt 4 app
│   ├── app/
│   │   ├── components/
│   │   │   ├── product/           # ProductCard, ProductGallery
│   │   │   ├── cart/              # CartDrawer, CartItem
│   │   │   ├── checkout/          # StripePayment
│   │   │   ├── search/            # SearchBar (autocomplete)
│   │   │   ├── vendor/            # VendorCard
│   │   │   └── shared/            # Reusable UI
│   │   ├── graphql/               # Query + mutation string constants
│   │   ├── layouts/               # default, seller
│   │   ├── pages/
│   │   │   ├── index.vue          # Homepage (featured + categories)
│   │   │   ├── products/          # Product list + detail
│   │   │   ├── cart.vue           # Shopping cart
│   │   │   ├── checkout.vue       # 3-step checkout
│   │   │   ├── account/           # Orders, wishlist, profile
│   │   │   ├── seller/            # Dashboard, product CRUD
│   │   │   └── vendor/            # Public vendor storefronts
│   │   ├── plugins/               # Auth client plugin
│   │   └── stores/                # Pinia (auth, cart)
│   ├── nuxt.config.ts
│   └── package.json
├── backend/                       # Python FastAPI
│   ├── app/
│   │   ├── api/                   # REST: auth, health, payments, webhooks
│   │   ├── graphql/
│   │   │   ├── schema.py          # Strawberry schema root
│   │   │   ├── types/             # GraphQL type definitions
│   │   │   ├── queries/           # Product, category, search, analytics, wishlist
│   │   │   └── mutations/         # Cart, order, review, product, vendor, wishlist
│   │   ├── models/                # Beanie document models (7 collections)
│   │   ├── services/              # Business logic layer
│   │   └── middleware/            # JWT auth middleware
│   ├── scripts/seed.py            # Database seeder
│   ├── tests/                     # pytest suite
│   │   ├── conftest.py            # Fixtures (mongomock, fakeredis, test users)
│   │   ├── test_auth.py           # Auth endpoint tests
│   │   ├── test_graphql_queries.py
│   │   └── test_graphql_mutations.py
│   ├── requirements.txt
│   ├── pyproject.toml
│   └── Dockerfile
├── .github/workflows/deploy.yml   # CI/CD: Cloud Run + Firebase
├── docker-compose.yml             # Local dev: MongoDB + backend
├── firebase.json                  # Hosting config with cache headers
└── .firebaserc                    # Firebase project: markethub-c8787
```

## API Overview

### GraphQL Queries
| Query | Description |
|-------|-------------|
| `products` | Paginated product list with filters (category, price, rating, vendor, search) |
| `product(slug)` | Single product by slug |
| `featuredProducts` | Curated featured products |
| `categories` / `categoryTree` | Flat list or nested category tree |
| `search(query)` | Full-text search with faceted results |
| `searchSuggestions(query)` | Autocomplete suggestions (name, image, price) |
| `vendors` / `vendor(slug)` | Vendor listings and detail |
| `vendorAnalytics(vendorId)` | Revenue, orders, top products, charts |
| `myOrders` / `sellerOrders` | Order history for buyers/sellers |
| `cart` | Current user's cart |
| `myWishlist` | Current user's wishlist products |
| `productReviews(productId)` | Reviews for a product |
| `me` | Current authenticated user |

### GraphQL Mutations
| Mutation | Description |
|----------|-------------|
| `addToCart` / `updateCartQuantity` / `removeFromCart` / `clearCart` | Cart operations |
| `createOrder(shippingAddress)` | Place order from cart |
| `updateOrderStatus` | Seller updates order status + tracking |
| `createProduct` / `publishProduct` / `archiveProduct` | Product lifecycle |
| `createReview(input)` | Submit product review |
| `toggleWishlist(productId)` | Add/remove from wishlist |
| `createVendor` / `updateVendor` | Vendor management |

### REST Endpoints
| Endpoint | Description |
|----------|-------------|
| `POST /auth/register` | Create account |
| `POST /auth/login` | Get access + refresh tokens |
| `POST /auth/refresh` | Refresh access token |
| `GET /health` | Health check |
| `POST /payments/create-intent` | Create Stripe PaymentIntent |
| `POST /webhooks/stripe` | Stripe webhook handler |

## Deployment

### Production Stack
- **Frontend:** Firebase Hosting (static, CDN-distributed)
- **Backend:** Google Cloud Run (512MB, 2 workers, auto-scaling 0-2 instances)
- **Database:** MongoDB Atlas (free M0 cluster)
- **Cache:** Upstash Redis (free tier)
- **CI/CD:** GitHub Actions deploys on push to `main`

### Environment Variables (Backend)
| Variable | Description |
|----------|-------------|
| `MONGODB_URL` | MongoDB Atlas connection string |
| `REDIS_URL` | Upstash Redis URL |
| `JWT_SECRET` | Secret for signing JWT tokens |
| `STRIPE_SECRET_KEY` | Stripe secret key (test mode) |
| `CORS_ORIGINS` | Allowed origins (comma-separated) |

### Manual Deploy

```bash
# Backend: build, push, deploy
docker build -t us-central1-docker.pkg.dev/markethub-c8787/markethub/api:latest backend/
docker push us-central1-docker.pkg.dev/markethub-c8787/markethub/api:latest
gcloud run deploy markethub-api --image=... --region=us-central1

# Frontend: generate static site and deploy
cd frontend
NUXT_PUBLIC_API_BASE=https://markethub-api-583736339516.us-central1.run.app \
NUXT_PUBLIC_GRAPHQL_URL=https://markethub-api-583736339516.us-central1.run.app/graphql \
npx nuxi generate
cd .. && npx firebase deploy --only hosting

# Seed production database
docker run --rm -e MONGODB_URL="mongodb+srv://..." \
  us-central1-docker.pkg.dev/markethub-c8787/markethub/api:latest \
  python -m scripts.seed
```

## Running Tests

```bash
# Install test dependencies
cd backend
pip install -r requirements-test.txt

# Run tests
pytest -v
```

Test suite uses mongomock-motor and fakeredis for fully isolated tests — no external services needed.
