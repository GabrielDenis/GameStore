# GameStore Microservices

A modern, scalable e-commerce platform built with a Microservices Architecture. It features a React Frontend, FastAPI Backend services, and robust containerization with Docker.

**Project URL**: [https://github.com/GabrielDenis/GameStore](https://github.com/GabrielDenis/GameStore)

## Features

### Frontend (React + Vite)
- **Dynamic Catalog**: Fetches mixed game categories (Batman, Lego, Final Fantasy, etc.) on load.
- **Search & Filter**: Real-time search and category filtering.
- **Shopping Cart**: Slide-out drawer cart with optimistic UI updates.
- **Checkout Process**: Secure checkout with custom email notifications.
- **Dark Mode UI**: Premium, responsive, and "sharp" design aesthetics.

### Backend Microservices (FastAPI)
- **Product Service**: Aggregates game deals from external APIs (CheapShark) with Redis caching.
- **Cart Service**: Manages temporary user carts using high-performance Redis storage.
- **Order Service**: Orchestrates order creation, payment validation, and inventory management.
- **User Service**: Handles user registration and authentication (JWT).
- **Payment Service**: Mock payment processing integrated with Stripe.
- **Notification Service**: Background email delivery system using SendGrid.

### Infrastructure
- **API Gateway (NGINX)**: Single entry point routing traffic to appropriate microservices.
- **Docker Compose**: Orchestrates 8+ containers (Services + DBs + Gateway) for one-command deployment.
- **CI/CD**: GitHub Actions pipeline for automated builds.

## Requirements

- Docker Desktop
- Node.js 18+ (for local frontend dev, optional)

## Installation

1.  Clone this repository:
    ```bash
    git clone https://github.com/GabrielDenis/GameStore.git
    cd GameStore
    ```

2.  Create a `.env` file in the root directory (see `.env.example`):
    ```env
    # Core
    POSTGRES_USER=postgres
    POSTGRES_PASSWORD=yourpassword
    POSTGRES_DB=gamestore

    # External APIs
    SENDGRID_API_KEY=your_sendgrid_key
    SENDER_EMAIL=your_email@domain.com
    STRIPE_API_KEY=sk_test_...
    ```

3.  Build and Run with Docker Compose:
    ```bash
    docker-compose up --build
    ```

## Usage

Once Docker is running, access the application:

- **Frontend Store**: [http://localhost:5173](http://localhost:5173) (or mapped port) - *Note: If running purely via Docker without local Node, accessing via Gateway/Nginx is planned.*
- **API Gateway**: [http://localhost](http://localhost) (Routes requests to services)

### API Documentation (Swagger UI)
Each service exposes its own Swagger docs (mapped ports may vary):
- **Products**: http://localhost:8001/docs
- **Users**: http://localhost:8002/docs
- **Cart**: http://localhost:8003/docs
- **Orders**: http://localhost:8004/docs

## Project Structure

```
GameStore/
├── frontend/           # React + Vite Application
├── services/
│   ├── cart/           # Redis-based Cart
│   ├── gateway/        # NGINX Configuration
│   ├── notifications/  # Email Service (SendGrid)
│   ├── orders/         # Order Orchestrator
│   ├── payments/       # Payment Provider Mock
│   ├── products/       # Catalog & Caching
│   └── users/          # Auth & Profiles
├── .github/workflows/  # CI/CD Pipelines
└── docker-compose.yml  # Orchestration
```

## Testing

Run tests for specific services using pytest (requires local python env or docker exec):

```bash
docker exec -it gamestore-products-1 pytest
```
