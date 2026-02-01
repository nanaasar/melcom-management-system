# Melcom Ghana Sales and Inventory Management System (SIMS)

A comprehensive Django-based Sales and Inventory Management System developed for Melcom Ghana retail operations. This system provides real-time POS integration, centralized inventory control, role-based access, and comprehensive reporting capabilities.

![Python](https://img.shields.io/badge/Python-3.11-blue)
![Django](https://img.shields.io/badge/Django-4.2-green)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-blue)
![License](https://img.shields.io/badge/License-MIT-yellow)

## 📋 Table of Contents

- [Features](#features)
- [System Architecture](#system-architecture)
- [Technology Stack](#technology-stack)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Running the Application](#running-the-application)
- [API Documentation](#api-documentation)
- [User Roles & Permissions](#user-roles--permissions)
- [Testing](#testing)
- [Deployment](#deployment)
- [Contributing](#contributing)
- [License](#license)

## ✨ Features

### Core Functionalities

#### 1. **Point of Sale (POS)**
- Real-time barcode scanning
- Quick product search
- Shopping cart management
- Multiple payment methods (Cash, Card, Mobile Money, Bank Transfer)
- Automatic receipt generation
- Real-time inventory synchronization
- Sale voiding with approval workflow

#### 2. **Inventory Management**
- Centralized stock control across branches
- Real-time stock level monitoring
- Low stock alerts and reorder notifications
- Stock receiving from suppliers
- Stock adjustments (damage, theft, recount, returns, expired)
- Inter-branch stock transfers
- Inventory valuation reports

#### 3. **User Management**
- Role-based access control (Admin, Branch Manager, Inventory Officer, Cashier)
- Branch-specific user assignments
- Permission-based feature access
- User activity tracking
- Secure JWT authentication

#### 4. **Dashboard & Analytics**
- Real-time sales metrics
- Daily, weekly, and monthly performance tracking
- Low stock alerts
- Branch performance comparison
- Top-selling products analysis
- Interactive sales charts
- Inventory value tracking

#### 5. **Comprehensive Reporting**
- Sales reports (by date, branch, cashier, payment method)
- Inventory status reports
- Product performance analysis
- Stock movement reports
- Cashier performance metrics
- Exportable reports (PDF, Excel)

## 🏗️ System Architecture

The system follows a **hub-and-spoke architecture** where:

```
┌─────────────────────────────────────────────────────────────┐
│                     Central Database                         │
│                   (PostgreSQL + Redis)                       │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       │
           ┌───────────┴───────────┐
           │     API Layer         │
           │  (Django REST API)    │
           └───────────┬───────────┘
                       │
         ┌─────────────┼─────────────┐
         │             │             │
    ┌────▼────┐   ┌───▼────┐   ┌───▼────┐
    │Branch 1 │   │Branch 2│   │Branch N│
    │  POS    │   │  POS   │   │  POS   │
    └─────────┘   └────────┘   └────────┘
```

### Key Components:
- **Frontend**: HTML/CSS/JavaScript with Bootstrap
- **Backend**: Django + Django REST Framework
- **Database**: PostgreSQL (primary), Redis (caching)
- **Web Server**: Nginx (reverse proxy), Gunicorn (WSGI)
- **Containerization**: Docker + Docker Compose

## 🛠️ Technology Stack

### Backend
- **Python 3.11**
- **Django 4.2** - Web framework
- **Django REST Framework** - API development
- **PostgreSQL 15** - Primary database
- **Redis** - Caching and session management

### Frontend
- **HTML5/CSS3**
- **JavaScript (ES6+)**
- **Bootstrap 5.3** - UI framework
- **Font Awesome 6** - Icons
- **Chart.js** - Data visualization
- **Axios** - HTTP client

### DevOps
- **Docker** - Containerization
- **Docker Compose** - Multi-container orchestration
- **Nginx** - Web server and reverse proxy
- **Gunicorn** - WSGI HTTP server

### Development Tools
- **Git** - Version control
- **PyTest** - Testing framework
- **Black** - Code formatting
- **Flake8** - Code linting

## 📦 Prerequisites

Before installation, ensure you have:

- **Python 3.11+** installed
- **PostgreSQL 15+** installed and running
- **Redis** installed and running
- **Git** for version control
- **Docker & Docker Compose** (for containerized deployment)
- **Virtual environment** tool (venv or virtualenv)

## 🚀 Installation

### Option 1: Local Development Setup

#### 1. Clone the Repository
```bash
git clone https://github.com/your-org/melcom-sims.git
cd melcom-sims
```

#### 2. Create Virtual Environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

#### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

#### 4. Setup Environment Variables
```bash
# Copy the example env file
cp .env.example .env

# Edit .env with your configuration
# Update database credentials, secret key, etc.
```

#### 5. Setup Database
```bash
# Create PostgreSQL database
psql -U postgres
CREATE DATABASE melcom_sims;
\q

# Run migrations
python manage.py makemigrations
python manage.py migrate
```

#### 6. Create Superuser
```bash
python manage.py createsuperuser
```

#### 7. Collect Static Files
```bash
python manage.py collectstatic
```

#### 8. Run Development Server
```bash
python manage.py runserver
```

The application will be available at `http://127.0.0.1:8000`

### Option 2: Docker Deployment

#### 1. Clone the Repository
```bash
git clone https://github.com/your-org/melcom-sims.git
cd melcom-sims
```

#### 2. Configure Environment
```bash
cp .env.example .env
# Edit .env with production settings
```

#### 3. Build and Start Services
```bash
# Build images
docker-compose build

# Start all services
docker-compose up -d

# Check service status
docker-compose ps
```

#### 4. Run Migrations
```bash
docker-compose exec web python manage.py migrate
```

#### 5. Create Superuser
```bash
docker-compose exec web python manage.py createsuperuser
```

#### 6. Access Application
- Application: `http://localhost`
- Admin Panel: `http://localhost/admin`

## ⚙️ Configuration

### Database Configuration

Edit your `.env` file:

```env
DB_NAME=melcom_sims
DB_USER=postgres
DB_PASSWORD=your_secure_password
DB_HOST=localhost  # or 'db' for Docker
DB_PORT=5432
```

### Redis Configuration

```env
REDIS_URL=redis://127.0.0.1:6379/1  # or redis://redis:6379/1 for Docker
```

### Security Settings

For production, ensure these are properly configured:

```env
SECRET_KEY=your-very-secret-key-here
DEBUG=False
ALLOWED_HOSTS=your-domain.com,www.your-domain.com
SECURE_SSL_REDIRECT=True
SESSION_COOKIE_SECURE=True
CSRF_COOKIE_SECURE=True
```

## 🔌 API Documentation

### Authentication

All API endpoints require JWT authentication (except login).

#### Obtain Token
```http
POST /api/token/
Content-Type: application/json

{
  "username": "your_username",
  "password": "your_password"
}
```

#### Use Token
```http
Authorization: Bearer <your_access_token>
```

### Key Endpoints

#### Sales
- `POST /api/sales/transactions/` - Create new sale
- `GET /api/sales/transactions/` - List sales
- `GET /api/sales/transactions/{id}/` - Get sale details
- `POST /api/sales/transactions/{id}/void/` - Void a sale
- `GET /api/sales/transactions/daily_summary/` - Daily sales summary

#### Inventory
- `GET /api/inventory/inventory/` - List inventory
- `GET /api/inventory/inventory/low_stock/` - Low stock items
- `GET /api/inventory/products/` - List products
- `GET /api/inventory/products/search_by_barcode/` - Search by barcode
- `POST /api/inventory/receipts/` - Receive stock
- `POST /api/inventory/adjustments/` - Adjust stock
- `POST /api/inventory/transfers/` - Transfer stock between branches

#### Reports
- `GET /api/reports/sales/` - Sales report
- `GET /api/reports/inventory/` - Inventory report
- `GET /api/reports/product-performance/` - Product performance
- `GET /api/reports/stock-movement/` - Stock movement report
- `GET /api/reports/cashier-performance/` - Cashier performance

#### Dashboard
- `GET /api/dashboard/overview/` - Dashboard metrics
- `GET /api/dashboard/sales-chart/` - Sales chart data
- `GET /api/dashboard/alerts/` - Inventory alerts
- `GET /api/dashboard/branch-performance/` - Branch comparison

For complete API documentation, visit `/api/schema/swagger-ui/` when the server is running.

## 👥 User Roles & Permissions

### 1. Administrator
- Full system access
- User management
- System configuration
- All reports
- All operations

### 2. Branch Manager
- Branch-level full access
- User management (branch only)
- All sales operations
- All inventory operations
- Branch reports

### 3. Inventory Officer
- Stock receiving
- Stock adjustments
- Stock transfers
- Inventory reports
- Product management

### 4. Cashier
- Process sales
- Process returns
- View stock levels
- Basic sales reports

## 🧪 Testing

### Run Tests
```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=.

# Run specific test file
pytest tests/test_sales.py

# Run specific test
pytest tests/test_sales.py::test_create_sale
```

### Test Coverage
```bash
# Generate coverage report
pytest --cov=. --cov-report=html

# View report
# Open htmlcov/index.html in browser
```

## 🚢 Deployment

### Production Checklist

- [ ] Set `DEBUG=False` in .env
- [ ] Configure proper `SECRET_KEY`
- [ ] Update `ALLOWED_HOSTS`
- [ ] Enable HTTPS/SSL
- [ ] Configure secure cookies
- [ ] Setup proper database backups
- [ ] Configure logging
- [ ] Setup monitoring
- [ ] Configure email settings
- [ ] Setup static file serving
- [ ] Configure firewall rules

### Docker Production Deployment

```bash
# Build production images
docker-compose -f docker-compose.prod.yml build

# Start services
docker-compose -f docker-compose.prod.yml up -d

# Run migrations
docker-compose -f docker-compose.prod.yml exec web python manage.py migrate

# Collect static files
docker-compose -f docker-compose.prod.yml exec web python manage.py collectstatic --noinput
```

### Backup Strategy

#### Database Backup
```bash
# Manual backup
docker-compose exec db pg_dump -U postgres melcom_sims > backup_$(date +%Y%m%d).sql

# Restore from backup
docker-compose exec -T db psql -U postgres melcom_sims < backup_20260131.sql
```

#### Automated Backups
Setup a cron job for daily backups:
```bash
0 2 * * * /path/to/backup_script.sh
```

## 📝 Usage Guide

### Initial Setup

1. **Create Branches**
   - Go to Admin Panel → Branches
   - Add all retail branch locations

2. **Create Categories**
   - Add product categories
   - Organize hierarchically if needed

3. **Add Products**
   - Import or manually add products
   - Include SKU, barcode, pricing

4. **Create Users**
   - Add users with appropriate roles
   - Assign to branches

5. **Initial Stock**
   - Receive initial inventory
   - Set reorder levels

### Daily Operations

#### Morning Procedures
1. Login to system
2. Check dashboard for alerts
3. Review low stock items
4. Process any pending transfers

#### POS Operations
1. Navigate to POS
2. Scan or search products
3. Build cart
4. Process payment
5. Generate receipt

#### End of Day
1. Review daily sales summary
2. Check inventory levels
3. Process returns if any
4. Generate daily reports

## 🤝 Contributing

We welcome contributions! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

### Coding Standards
- Follow PEP 8 for Python code
- Use Black for code formatting
- Write unit tests for new features
- Update documentation as needed

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👨‍💻 Authors & Acknowledgments

**Developed by**: Computer Science Student (Cyber Security)  
**Institution**: [Your University Name]  
**Academic Year**: 2025/2026  

**Special Thanks to**:
- Melcom Ghana for providing the field trip opportunity
- Academic supervisors for guidance
- Django and Python communities

## 📞 Support & Contact

For support, email support@melcom-sims.com or open an issue on GitHub.

## 📚 Additional Resources

- [Django Documentation](https://docs.djangoproject.com/)
- [Django REST Framework](https://www.django-rest-framework.org/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [Docker Documentation](https://docs.docker.com/)

---

**Note**: This system was developed as part of an academic field study project for Melcom Ghana retail operations.

**Version**: 1.0.0  
**Last Updated**: January 31, 2026
