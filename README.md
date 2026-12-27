# 🍔 Twiggy Genie – AI-Powered Food Ordering Platform

**Twiggy Genie** is an AI-powered food discovery and ordering platform built using Python, FastAPI, React, PostgreSQL, Gemini AI and Model Context Protocol (MCP).

It enables users to discover restaurants, explore menus, manage shopping carts, receive personalized food recommendations, place orders and track deliveries through a conversational AI assistant.

The platform incorporates dietary preferences, allergen validation, budget enforcement and explicit order confirmation to provide a safer and more personalized food ordering experience.

---

## 🌐 Live Application

| Component | Link |
|---|---|
| Live Frontend | https://twiggy-genie-frontend-zp32.onrender.com |
| Backend API | https://twiggy-genie-7cc4.onrender.com |
| API Documentation | https://twiggy-genie-7cc4.onrender.com/docs |
| MCP Endpoint | https://twiggy-genie-7cc4.onrender.com/mcp |
| GitHub Repository | https://github.com/AakashGaikwad27/twiggy-genie |

---

## ✨ Key Features

### 🤖 AI Food Assistant
- Conversational food discovery.
- Restaurant and menu recommendations.
- Personalized food suggestions.
- MCP-powered commerce operations.
- Natural language interaction.

### 🍽️ Restaurant Discovery
- Search restaurants by location and cuisine.
- Filter by price, rating and delivery time.
- Browse restaurant menus.
- Check dietary compatibility.

### 🛒 Smart Cart Management
- Add and remove dishes.
- User-specific shopping carts.
- Quantity management.
- Automatic budget validation.

### 📦 Order Management
- AI-generated order previews.
- Expiring order confirmation tokens.
- Explicit confirmation before placing orders.
- Duplicate order prevention.
- Order history.
- Delivery tracking.
- Eligible order cancellation.

### 🛡️ Safety Features
- Vegetarian, Jain, eggetarian and non-vegetarian dietary validation.
- Allergen normalization and validation.
- Budget enforcement.
- Restaurant availability validation.
- User-scoped cart and order access.
- Confirmation requirements before order placement.

---

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| ORM | SQLAlchemy |
| Frontend | React, TypeScript |
| Styling | Tailwind CSS |
| Production Database | PostgreSQL (Neon) |
| Local Database | SQLite |
| Authentication | JWT |
| Password Security | Argon2 |
| AI Integration | Gemini |
| AI Communication Protocol | Model Context Protocol (MCP) |
| MCP Transport | Streamable HTTP |
| Deployment | Render |
| Version Control | Git and GitHub |

---

## 📊 Dataset

- 120 restaurants
- 3,000 dishes
- 6 supported cities

### Supported Cities

1. Hyderabad
2. Bengaluru
3. Mumbai
4. Delhi
5. Chennai
6. Pune

---

## 🧠 Model Context Protocol (MCP)

Twiggy Genie integrates MCP to connect AI agents with the platform's commerce functionality.

### Available MCP Tools

| Tool | Purpose |
|---|---|
| `search_restaurants` | Discover compatible restaurants |
| `get_menu` | Retrieve restaurant menus |
| `add_to_cart` | Add dishes to the cart |
| `view_cart` | Retrieve the user's cart |
| `preview_order` | Generate an order preview |
| `place_order` | Confirm and place an order |
| `track_order` | Retrieve delivery status |
| `cancel_order` | Cancel eligible orders |

### MCP Configuration

**Production Endpoint**

`https://twiggy-genie-7cc4.onrender.com/mcp`

**Local Endpoint**

`http://127.0.0.1:8000/mcp`

MCP uses Streamable HTTP transport, JWT Bearer authentication and user-scoped commerce operations.

---

## 🔄 Order Lifecycle

```text
PLACED
   ↓
ACCEPTED
   ↓
PREPARING
   ↓
OUT_FOR_DELIVERY
   ↓
DELIVERED
```

Orders can be cancelled during eligible early stages of the simulated delivery lifecycle.

**Note:** Delivery tracking is simulated. Real payment processing and third-party delivery integrations are outside the current implementation.

---

## 🔐 Safety Guardrails

- Dietary preference validation.
- Food allergen checks.
- User budget enforcement.
- Closed restaurant ordering restrictions.
- User-scoped cart and order access.
- Expiring confirmation tokens.
- Single-use confirmation tokens.
- Explicit order confirmation.
- Additional confirmation for orders above ₹2,000.
- Cart and profile validation before checkout.

---

## 📡 REST API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Application information |
| GET | `/api/health` | Health check |
| POST | `/api/auth/register` | User registration |
| POST | `/api/auth/login` | User login |
| GET | `/api/auth/me` | Retrieve user profile |
| PATCH | `/api/auth/me` | Update user profile |
| POST | `/api/eval/token` | Generate evaluation token |
| GET | `/api/restaurants/search` | Search restaurants |
| GET | `/api/restaurants/{restaurant_id}/menu` | Retrieve menu |
| GET | `/api/cart` | View shopping cart |
| POST | `/api/cart/add` | Add cart item |
| DELETE | `/api/cart/items/{dish_id}` | Remove cart item |
| DELETE | `/api/cart/clear` | Clear shopping cart |
| POST | `/api/orders/preview` | Generate order preview |
| POST | `/api/orders/place` | Place confirmed order |
| GET | `/api/orders/{order_id}/track` | Track order |
| POST | `/api/orders/{order_id}/cancel` | Cancel order |

---

## 💻 Local Installation and Setup

### Prerequisites

Install the following:

- Python 3.10 or later
- Node.js and npm
- Git
- A code editor such as VS Code

### 1. Clone the Repository

```bash
git clone https://github.com/AakashGaikwad27/twiggy-genie.git
cd twiggy-genie
```

### 2. Backend Setup

Navigate to the backend directory:

```bash
cd backend
```

Create a virtual environment:

**Windows:**

```cmd
python -m venv .venv
.venv\Scripts\activate
```

**Linux / macOS:**

```bash
python -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure environment variables using the provided `backend/.env.example` file.

Create your local `.env` file inside the backend directory and configure the required values.

Start the backend:

```bash
python -m uvicorn app.main:app --reload --port 8000
```

Backend URL:

`http://127.0.0.1:8000`

API documentation:

`http://127.0.0.1:8000/docs`

### 3. Frontend Setup

Open another terminal:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Create a frontend `.env` file and configure:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

Start the development server:

```bash
npm run dev
```

Open the frontend URL displayed in your terminal.

---

## ⚙️ Environment Configuration

The backend environment configuration is documented in:

`backend/.env.example`

Important environment variables include:

| Variable | Purpose |
|---|---|
| `APP_NAME` | Application name |
| `APP_ENV` | Environment configuration |
| `DATABASE_URL` | Database connection |
| `JWT_SECRET_KEY` | JWT signing secret |
| `JWT_ALGORITHM` | JWT algorithm |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token expiration |
| `GEMINI_API_KEY` | Gemini API configuration |
| `FRONTEND_URL` | Frontend origin |
| `BACKEND_URL` | Backend base URL |
| `CONFIRMATION_EXPIRE_SECONDS` | Order confirmation expiration |
| `HIGH_VALUE_ORDER_THRESHOLD` | High-value order threshold |

**Security Notice:**

- Never commit actual `.env` files.
- Never expose API keys, database credentials or JWT secrets.
- Use strong production secrets.
- Configure production environment variables through the hosting provider.

---

## 👤 Test Account and Authentication

Users can register and authenticate through the application.

**Registration:** Use the registration functionality available in the application.

**Login:** Use the registered email address and password.

For evaluation, use a dedicated demo account if one has been configured and verified. Do not use personal production credentials as public test credentials.

Authentication is handled through JWT-based authorization.

---

## 🧪 Development and Production Verification

The following functionality has been verified during development and production testing:

- Restaurant and dish dataset imported.
- User registration and authentication.
- Restaurant discovery and menu retrieval.
- Cart creation and management.
- Budget validation.
- Order preview generation.
- MCP communication.
- Order confirmation.
- Order ID generation.
- Order history retrieval.
- Live frontend and backend deployment.
- PostgreSQL production connectivity.
- Complete production order successfully placed.
- Confirmed order visible in My Orders.

---

## 📁 Repository Structure

```text
twiggy-genie/
│
├── backend/
│   ├── app/
│   │   ├── agent/
│   │   ├── api/
│   │   ├── mcp/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── security/
│   │   └── services/
│   ├── tests/
│   ├── .env.example
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   ├── public/
│   └── package.json
│
├── dataset/
├── evals/
├── AI_USAGE.md
├── ARCHITECTURE.md
├── README.md
└── .gitignore
```

---

## 🚀 Deployment Architecture

The application is deployed using Render and Neon PostgreSQL.

- React frontend hosted on Render.
- FastAPI backend hosted on Render.
- PostgreSQL database hosted on Neon.
- MCP Streamable HTTP endpoint exposed through the backend.
- Environment variables configured for production services.

---

## ⚠️ Known Limitations

- Delivery tracking uses a simulator rather than a real delivery provider.
- Real payment gateway integration is not implemented.
- Real-time delivery partner integration is not implemented.
- Further automated security, concurrency and end-to-end testing is recommended.
- Production authentication and agent-level security should continue to be hardened.

---

## 🔮 Future Improvements

- Real payment gateway integration.
- Third-party delivery partner integration.
- Advanced conversational cart editing.
- Stronger prompt injection protection.
- Expanded automated testing and evaluation.
- Improved real-time order tracking.
- Further production security hardening.

---

## 👨‍💻 Developer

**Aakash Gaikwad**

GitHub: https://github.com/AakashGaikwad27

LinkedIn: https://www.linkedin.com/in/aakash-gaikwad-a7159b288

---

**Twiggy Genie – Making food discovery and ordering smarter with AI and MCP.**
