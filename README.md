# Vehicle Marketplace - Second-Hand Vehicle Trading Platform

A full-stack web application for buying and selling second-hand vehicles with secure authentication, payment processing, and comprehensive marketplace features.

## Tech Stack

- **Frontend**: React 18 + TypeScript + TailwindCSS + Vite
- **Backend**: Python FastAPI + SQLAlchemy + PostgreSQL
- **Database**: PostgreSQL
- **Authentication**: JWT + Email/Password
- **Payment**: Stripe (Test Mode)
- **File Storage**: Local storage with upload support

## Features

- **User Management**: Registration, login, password reset with email verification
- **Role-based Access**: Buyer, Seller, Admin roles with appropriate permissions
- **Vehicle Listings**: CRUD operations with multiple image uploads
- **Advanced Search**: Filter by make, model, year, price range, location, condition with sorting and pagination
- **Offer System**: Create, accept/reject offers with transaction management
- **Payment Processing**: Stripe integration with escrow simulation for secure transactions
- **Reviews & Ratings**: User feedback system tied to completed transactions
- **Admin Dashboard**: Comprehensive management of users, listings, and transactions
- **Security**: bcrypt password hashing, input validation, CORS, rate limiting

## Project Structure

```
Vehicle/
├── backend/                 # FastAPI backend application
│   ├── app/
│   │   ├── api/            # API routes
│   │   ├── core/           # Core configuration and security
│   │   ├── crud/           # Database operations
│   │   ├── db/             # Database configuration
│   │   ├── models/         # SQLAlchemy models
│   │   ├── schemas/        # Pydantic schemas
│   │   └── utils/          # Utility functions
│   ├── requirements.txt
│   └── main.py
├── frontend/               # React frontend application
│   ├── src/
│   │   ├── components/     # Reusable components
│   │   ├── pages/          # Page components
│   │   ├── hooks/          # Custom hooks
│   │   ├── services/       # API services
│   │   ├── store/          # State management
│   │   └── utils/          # Utility functions
│   ├── package.json
│   └── index.html
├── uploads/                # Local file storage for images
└── README.md
```

## Prerequisites

- Node.js 18+ and npm/yarn
- Python 3.8+
- PostgreSQL 12+
- Stripe account (for payment processing)

## Quick Start

### 1. Clone and Setup

```bash
cd /path/to/Vehicle
```

### 2. Database Setup

```bash
# Create PostgreSQL database
createdb vehicle_marketplace

# Or using psql
psql -U postgres
CREATE DATABASE vehicle_marketplace;
\q
```

### 3. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Set environment variables
cp .env.example .env
# Edit .env with your database URL, JWT secret, and Stripe keys

# Run database migrations
python -c "from app.db.init_db import init_db; init_db()"

# Start the backend server
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

### 4. Frontend Setup

```bash
cd ../frontend

# Install dependencies
npm install

# Start the development server
npm run dev
```

### 5. Access the Application

- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## Environment Configuration

### Backend (.env)

```env
DATABASE_URL=postgresql://username:password@localhost/vehicle_marketplace
JWT_SECRET_KEY=your-super-secret-jwt-key
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Stripe Configuration
STRIPE_SECRET_KEY=sk_test_your_stripe_secret_key
STRIPE_PUBLISHABLE_KEY=pk_test_your_stripe_publishable_key
STRIPE_WEBHOOK_SECRET=whsec_your_webhook_secret

# Email Configuration (Optional)
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USERNAME=your-email@gmail.com
EMAIL_PASSWORD=your-app-password

# File Upload
UPLOAD_DIR=../uploads
MAX_FILE_SIZE=10485760  # 10MB
```

### Frontend (.env)

```env
VITE_API_BASE_URL=http://localhost:8000
VITE_STRIPE_PUBLISHABLE_KEY=pk_test_your_stripe_publishable_key
```

## API Endpoints

### Authentication
- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - User login
- `POST /api/auth/refresh` - Refresh token
- `POST /api/auth/forgot-password` - Request password reset
- `POST /api/auth/reset-password` - Reset password

### Vehicles
- `GET /api/vehicles` - List vehicles with filters
- `POST /api/vehicles` - Create vehicle listing
- `GET /api/vehicles/{id}` - Get vehicle details
- `PUT /api/vehicles/{id}` - Update vehicle listing
- `DELETE /api/vehicles/{id}` - Delete vehicle listing

### Offers
- `POST /api/offers` - Create offer
- `GET /api/offers` - Get user offers
- `PUT /api/offers/{id}/accept` - Accept offer
- `PUT /api/offers/{id}/reject` - Reject offer

### Transactions
- `GET /api/transactions` - Get user transactions
- `POST /api/transactions/{id}/complete` - Complete transaction

### Reviews
- `POST /api/reviews` - Create review
- `GET /api/reviews/{vehicle_id}` - Get vehicle reviews

### Admin
- `GET /api/admin/users` - Manage users
- `GET /api/admin/vehicles` - Manage vehicles
- `GET /api/admin/transactions` - Manage transactions

## Testing

### Backend Tests
```bash
cd backend
pytest
```

### Frontend Tests
```bash
cd frontend
npm test
```

## Deployment

### Production Considerations
1. Use PostgreSQL production instance
2. Set up proper environment variables
3. Configure CORS for production domains
4. Set up SSL/HTTPS
5. Use production Stripe keys
6. Configure email service
7. Set up proper file storage (AWS S3, etc.)

### Docker Deployment
```bash
docker-compose up -d
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## License

MIT License - see LICENSE file for details

## Support

For issues and questions, please create a GitHub issue or contact the development team.
