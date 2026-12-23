# Twiggy Genie

AI-powered food ordering platform using Model Context Protocol (MCP) and intelligent AI agents.

## Project Overview

Twiggy Genie enables users to discover restaurants, explore menus, manage shopping carts, place orders and track deliveries through a conversational AI assistant.

The platform is designed to provide personalized food recommendations while respecting dietary preferences, food allergies, delivery requirements and user budgets.

## Technology Stack

- Backend: Python, FastAPI
- ORM: SQLAlchemy
- Local Database: SQLite
- Production Database: PostgreSQL (planned)
- Authentication: JWT and Argon2
- Frontend: React and Tailwind CSS (planned)
- AI: Gemini (planned)
- Protocol: Model Context Protocol (MCP)

## Dataset

- 120 restaurants
- 3,000 dishes
- 6 supported cities

### Supported Cities

- Hyderabad
- Bengaluru
- Mumbai
- Delhi
- Chennai
- Pune

## Development Progress

### Day 1 – 21 December 2026

- [x] Project initialization
- [x] Backend environment setup
- [x] Database configuration
- [x] Restaurant and dish models
- [x] Dataset seeding
- [x] User registration
- [x] User login
- [x] JWT authentication
- [x] User profile retrieval
- [x] Evaluation token endpoint

### Day 2 – 22 December 2026

- [x] User profile editing
- [x] Allergen normalization
- [x] Dietary preference validation
- [x] Food safety validation
- [x] Restaurant discovery
- [x] Cuisine, price, rating and delivery ETA filtering
- [x] Menu retrieval and compatibility filtering
- [x] Distance and delivery ETA calculation
- [x] User-specific cart management
- [x] Cart budget enforcement
- [x] Order preview
- [x] Expiring confirmation tokens
- [x] Explicit order confirmation
- [x] Duplicate order prevention
- [x] High-value order confirmation checks
- [x] Delivery status simulator
- [x] Order tracking
- [x] Order cancellation
- [x] REST API registration verification
- [x] Python compilation verification
- [x] Dependency integrity verification

## Commerce Backend

The commerce backend provides the business logic required for the eight planned MCP tools.

| Tool               | Backend Implementation | MCP Integration |
| ------------------ | ---------------------- | --------------- |
| search_restaurants | Implemented            | Pending         |
| get_menu           | Implemented            | Pending         |
| add_to_cart        | Implemented            | Pending         |
| view_cart          | Implemented            | Pending         |
| preview_order      | Implemented            | Pending         |
| place_order        | Implemented            | Pending         |
| track_order        | Implemented            | Pending         |
| cancel_order       | Implemented            | Pending         |

## REST API Endpoints

| Method | Endpoint                              | Description                    |
| ------ | ------------------------------------- | ------------------------------ |
| GET    | /                                     | Application information        |
| GET    | /api/health                           | Health check                   |
| POST   | /api/auth/register                    | User registration              |
| POST   | /api/auth/login                       | User login                     |
| GET    | /api/auth/me                          | Retrieve user profile          |
| PATCH  | /api/auth/me                          | Update user profile            |
| POST   | /api/eval/token                       | Generate evaluation user token |
| GET    | /api/restaurants/search               | Search restaurants             |
| GET    | /api/restaurants/{restaurant_id}/menu | Retrieve restaurant menu       |
| GET    | /api/cart                             | View shopping cart             |
| POST   | /api/cart/add                         | Add item to cart               |
| DELETE | /api/cart/items/{dish_id}             | Remove cart item               |
| DELETE | /api/cart/clear                       | Clear shopping cart            |
| POST   | /api/orders/preview                   | Generate order preview         |
| POST   | /api/orders/place                     | Confirm and place order        |
| GET    | /api/orders/{order_id}/track          | Track order                    |
| POST   | /api/orders/{order_id}/cancel         | Cancel order                   |

## Safety Guardrails

- Vegetarian, Jain, eggetarian and non-vegetarian dietary validation
- Food allergen normalization and validation
- User budget enforcement
- Closed restaurant ordering restrictions
- User-scoped cart and order access
- Expiring order confirmation tokens
- Explicit confirmation before order placement
- Additional confirmation for orders above ₹2,000
- Single-use confirmation tokens
- Cart and profile validation before checkout

Agent-level safety enforcement and comprehensive security testing are pending.

## Order Lifecycle

PLACED → ACCEPTED → PREPARING → OUT_FOR_DELIVERY → DELIVERED

Orders can be cancelled during eligible early stages of the simulated delivery lifecycle.

Delivery tracking is simulated. Real payment processing and delivery integrations are outside the current implementation.

## Development Verification

- 120 restaurants imported successfully
- 3,000 dishes imported successfully
- Six supported cities verified
- 17 REST API endpoints registered
- Python compilation passed
- Dependency integrity checks passed
- Environment variables, virtual environment and local database excluded from Git
- Local manual API testing performed

## Upcoming Development

- [ ] Remote MCP server
- [ ] Streamable HTTP transport
- [ ] MCP bearer-token authentication
- [ ] Eight MCP tool integrations
- [ ] Genie conversational AI agent
- [ ] Multi-turn conversation management
- [ ] Prompt injection protection
- [ ] Agent-level confirmation enforcement
- [ ] React frontend
- [ ] Automated integration and security tests
- [ ] Comprehensive user isolation testing
- [ ] Concurrent order operation hardening
- [ ] End-to-end evaluation suite
- [ ] PostgreSQL integration
- [ ] Production deployment
- [ ] Final architecture documentation

## Project Status

Under active development as part of the AI Engineer Build Challenge.

## Developer

Aakash Gaikwad

## MCP Server

Twiggy Genie exposes an authenticated Streamable HTTP
MCP endpoint at `/mcp`.

### Technology

- MCP Python SDK 2.4.0
- Streamable HTTP transport
- Stateless HTTP communication
- JWT Bearer authentication
- User-scoped commerce operations

### Available MCP Tools

| Tool               | Purpose                                 |
| ------------------ | --------------------------------------- |
| search_restaurants | Discover compatible restaurants         |
| get_menu           | Retrieve restaurant menus               |
| add_to_cart        | Add dishes with safety validation       |
| view_cart          | Retrieve the current user's cart        |
| preview_order      | Generate an expiring order confirmation |
| place_order        | Place an explicitly confirmed order     |
| track_order        | Retrieve simulated delivery status      |
| cancel_order       | Cancel eligible orders                  |

### Local MCP Endpoint

http://127.0.0.1:8000/mcp

### Integration Testing

Start the backend:

    python -m uvicorn app.main:app --port 8000

From the backend directory, execute:

    python tests/test_mcp_flow.py

The integration script covers authentication, tool
discovery, restaurant search, menu retrieval, cart
management, order confirmation, order placement,
tracking, cancellation and cross-user isolation.

### Known Limitations

- Public deployment is pending.
- Multi-turn cart editing requires additional support.
- Human confirmation must be enforced by the Genie agent.
- Production authentication configuration requires hardening.
- Concurrent cart and order operations require further testing.
