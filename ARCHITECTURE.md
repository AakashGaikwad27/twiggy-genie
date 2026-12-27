# Twiggy Genie – System Architecture

## 1. Overview

Twiggy Genie is an AI-powered food ordering platform that combines a React frontend, FastAPI backend, PostgreSQL database and Model Context Protocol (MCP).

The system allows authenticated users to discover restaurants, browse menus, manage carts, preview orders, confirm purchases and track simulated deliveries.

## 2. High-Level Architecture

```mermaid
flowchart TD
    U[User] --> FE[React Frontend]
    FE --> API[FastAPI Backend]
    FE --> AI[Genie AI Chat Interface]

    AI --> MCP[MCP Client]
    MCP --> MS[MCP Streamable HTTP Server]

    MS --> TOOLS[MCP Commerce Tools]
    TOOLS --> SERVICES[Backend Business Services]

    API --> SERVICES
    SERVICES --> AUTH[Authentication and Validation]
    SERVICES --> DB[(PostgreSQL - Neon)]

    DB --> DATA[Restaurants, Dishes, Users, Carts and Orders]
```

## 3. Application Components

### Frontend
- React-based user interface.
- Tailwind CSS for styling.
- User authentication and profile interface.
- Restaurant discovery and menu browsing.
- Shopping cart and checkout.
- Order confirmation and order history.
- Conversational Genie AI interface.

### Backend
- Python and FastAPI.
- REST API endpoints.
- SQLAlchemy ORM.
- Authentication using JWT.
- Password hashing using Argon2.
- Business logic for restaurants, menus, carts and orders.
- Dietary, allergen and budget validation.

### Database
- Local development: SQLite.
- Production: PostgreSQL hosted on Neon.
- Database access through SQLAlchemy.

### MCP Integration
- MCP Python SDK.
- Streamable HTTP transport.
- Stateless HTTP communication.
- JWT Bearer authentication.
- User-scoped commerce operations.

## 4. Database Model

The logical data model consists of the following entities:

| Entity | Responsibility |
|---|---|
| User | Authentication, profile and preferences |
| Restaurant | Restaurant information, location and availability |
| Dish | Menu items, prices and dietary information |
| Cart | User-specific shopping cart |
| Cart Item | Dish, quantity and cart association |
| Order | Confirmed order information and status |
| Order Item | Ordered dishes, quantities and prices |
| User Preferences | Dietary restrictions, allergies and budget |

### Entity Relationships

```mermaid
erDiagram
    USER ||--o{ CART : owns
    USER ||--o{ ORDER : places
    USER ||--o| USER_PREFERENCES : has
    RESTAURANT ||--o{ DISH : offers
    RESTAURANT ||--o{ CART : associated_with
    CART ||--o{ CART_ITEM : contains
    DISH ||--o{ CART_ITEM : selected_in
    ORDER ||--o{ ORDER_ITEM : contains
    DISH ||--o{ ORDER_ITEM : referenced_by
```

This diagram represents the logical relationships between the platform's main data entities.

## 5. MCP Tool Architecture

Twiggy Genie exposes eight commerce tools through its MCP server.

| MCP Tool | Responsibility |
|---|---|
| search_restaurants | Discover restaurants |
| get_menu | Retrieve restaurant menus |
| add_to_cart | Add dishes to the user's cart |
| view_cart | Retrieve the current cart |
| preview_order | Generate an order preview |
| place_order | Confirm and place an order |
| track_order | Retrieve delivery status |
| cancel_order | Cancel eligible orders |

### MCP Communication Flow

```mermaid
sequenceDiagram
    participant User
    participant Frontend
    participant AI as Genie AI
    participant MCP as MCP Server
    participant Backend
    participant DB as PostgreSQL

    User->>Frontend: Ask for food recommendations
    Frontend->>AI: Send conversation
    AI->>MCP: Invoke commerce tool
    MCP->>Backend: Execute validated operation
    Backend->>DB: Read or update data
    DB-->>Backend: Return result
    Backend-->>MCP: Operation result
    MCP-->>AI: Tool response
    AI-->>Frontend: Conversational response
    Frontend-->>User: Display result
```

## 6. Order Lifecycle

Orders follow the simulated delivery lifecycle:

```mermaid
flowchart LR
    A[PLACED] --> B[ACCEPTED]
    B --> C[PREPARING]
    C --> D[OUT_FOR_DELIVERY]
    D --> E[DELIVERED]
```

Order placement requires an explicit confirmation.

The checkout workflow includes:
1. Retrieve the user's cart.
2. Validate the cart and user preferences.
3. Check restaurant availability.
4. Validate dietary and allergen constraints.
5. Enforce the user's budget.
6. Generate an expiring confirmation token.
7. Require explicit confirmation.
8. Create the order and clear the cart.

Additional confirmation is required for orders above ₹2,000.

## 7. Security Architecture

- JWT-based authentication.
- Argon2 password hashing.
- User-scoped cart and order access.
- Dietary preference validation.
- Allergen normalization and checks.
- Budget enforcement.
- Expiring and single-use confirmation tokens.
- Explicit confirmation before order placement.
- Duplicate order prevention.
- Environment variables for deployment configuration.

Further automated security testing and production hardening remain ongoing tasks.

## 8. Deployment Architecture

| Component | Platform |
|---|---|
| Frontend | Render |
| Backend | Render |
| Database | Neon PostgreSQL |
| Source Control | GitHub |
| MCP Endpoint | FastAPI backend |

### Production URLs

- Frontend: https://twiggy-genie-frontend-zp32.onrender.com
- Backend: https://twiggy-genie-7cc4.onrender.com
- API Documentation: https://twiggy-genie-7cc4.onrender.com/docs
- MCP Endpoint: https://twiggy-genie-7cc4.onrender.com/mcp

## 9. Technical Trade-offs

| Decision | Reason |
|---|---|
| FastAPI | Lightweight Python API framework with asynchronous support |
| SQLAlchemy | Structured database access and ORM support |
| PostgreSQL | Reliable relational production database |
| SQLite | Simple local development setup |
| JWT | Stateless authentication |
| Argon2 | Secure password hashing |
| MCP | Standardized communication between AI agents and application tools |
| Streamable HTTP | Remote MCP communication over HTTP |
| Render | Simplified frontend and backend deployment |
| Neon | Managed PostgreSQL hosting |

## 10. Current Limitations and Future Improvements

- Delivery tracking is simulated.
- Real payment gateway integration is not implemented.
- Third-party delivery integrations are not implemented.
- Automated end-to-end and security testing needs expansion.
- Concurrent cart and order operation hardening is recommended.
- Agent-level prompt injection protection requires further validation.
- Real-time delivery updates are a future improvement.

## 11. Developer

**Aakash Gaikwad**

Project: Twiggy Genie  
Repository: https://github.com/AakashGaikwad27/twiggy-genie
