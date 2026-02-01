# Melcom SIMS - Quick Start Guide

## 🚀 Quick Setup (5 Minutes)

### Prerequisites
Ensure you have installed:
- Python 3.11+
- PostgreSQL 15+
- Redis

### Step-by-Step Setup

#### 1. Clone & Setup Environment
```bash
cd c:\xampp\htdocs\mel
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

#### 2. Configure Database
```bash
# Create .env file
copy .env.example .env

# Edit .env and set:
# DB_NAME=melcom_sims
# DB_USER=postgres
# DB_PASSWORD=your_password
# DB_HOST=localhost
# DB_PORT=5432
```

#### 3. Create Database
```bash
# Open PostgreSQL command prompt
psql -U postgres
CREATE DATABASE melcom_sims;
\q
```

#### 4. Initialize Django
```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py collectstatic --noinput
```

#### 5. Load Sample Data (Optional)
```bash
# Create sample data script if needed
python manage.py shell
```

```python
from inventory.models import Branch, Category, Product
from users.models import User

# Create a branch
branch = Branch.objects.create(
    code='HO001',
    name='Head Office',
    location='Accra Central',
    phone='0201234567',
    is_active=True
)

# Create a category
category = Category.objects.create(
    name='Electronics',
    description='Electronic items'
)

# Create a sample product
product = Product.objects.create(
    sku='PROD001',
    barcode='1234567890123',
    name='Sample Product',
    description='Test product',
    category=category,
    unit_price=50.00,
    cost_price=30.00,
    reorder_level=10
)

print("Sample data created successfully!")
exit()
```

#### 6. Run Server
```bash
python manage.py runserver
```

#### 7. Access the System
- **Application**: http://127.0.0.1:8000/
- **Admin Panel**: http://127.0.0.1:8000/admin/
- **API Root**: http://127.0.0.1:8000/api/

### First Time Login

1. Go to http://127.0.0.1:8000/admin/
2. Login with superuser credentials
3. Create:
   - Branches
   - Categories
   - Products
   - Users with roles

### Test the POS

1. Navigate to POS interface
2. Use barcode: `1234567890123`
3. Add to cart
4. Complete sale

## 🐳 Docker Quick Start

Even faster with Docker!

```bash
cd c:\xampp\htdocs\mel

# Copy env file
copy .env.example .env

# Start all services
docker-compose up -d

# Run migrations
docker-compose exec web python manage.py migrate

# Create superuser
docker-compose exec web python manage.py createsuperuser

# Access at http://localhost
```

## 🔍 Common Issues

### Issue: Database connection error
**Solution**: Ensure PostgreSQL is running and credentials in .env are correct

### Issue: Static files not loading
**Solution**: Run `python manage.py collectstatic`

### Issue: Redis connection error
**Solution**: Install and start Redis service

### Issue: Port 8000 already in use
**Solution**: Use `python manage.py runserver 8080` for different port

## 📞 Need Help?

Check [README.md](README.md) for detailed documentation or open an issue on GitHub.

## ✅ Verify Installation

Run these commands to verify everything works:

```bash
# Check database
python manage.py check

# Run tests
pytest

# Check migrations
python manage.py showmigrations
```

All done! 🎉 You're ready to use Melcom SIMS.
