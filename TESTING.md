# Testing Guide - Melcom SIMS

## Overview
This guide covers testing strategies, test execution, and quality assurance for the Melcom Sales and Inventory Management System.

## Testing Strategy

### Test Pyramid
```
        /\
       /  \
      /E2E \      ← End-to-End Tests (Few)
     /______\
    /        \
   / Integration\   ← Integration Tests (Some)
  /____________\
 /              \
/   Unit Tests   \  ← Unit Tests (Many)
/__________________\
```

## Test Types

### 1. Unit Tests
Test individual components in isolation.

**Coverage Areas**:
- Model methods
- Serializer validation
- Utility functions
- Permission classes

**Example**:
```python
# tests/test_models.py
import pytest
from inventory.models import Product, Inventory
from decimal import Decimal

@pytest.mark.django_db
class TestInventoryModel:
    def test_available_quantity_calculation(self):
        """Test that available_quantity property works correctly"""
        inventory = Inventory.objects.create(
            product=product,
            branch=branch,
            quantity_on_hand=100,
            quantity_reserved=20
        )
        assert inventory.available_quantity == 80
    
    def test_is_below_reorder_level(self):
        """Test low stock detection"""
        product = Product.objects.create(
            sku='TEST001',
            barcode='123456',
            name='Test Product',
            category=category,
            unit_price=Decimal('10.00'),
            cost_price=Decimal('5.00'),
            reorder_level=50
        )
        inventory = Inventory.objects.create(
            product=product,
            branch=branch,
            quantity_on_hand=30
        )
        assert inventory.is_below_reorder_level is True
```

### 2. Integration Tests
Test interaction between components.

**Example**:
```python
# tests/test_sales_integration.py
import pytest
from rest_framework.test import APIClient
from django.contrib.auth import get_user_model

User = get_user_model()

@pytest.mark.django_db
class TestSalesIntegration:
    def setup_method(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='cashier',
            password='test123',
            role='CASHIER',
            branch=branch
        )
        self.client.force_authenticate(user=self.user)
    
    def test_complete_sale_updates_inventory(self):
        """Test that completing a sale decreases inventory"""
        # Create inventory
        inventory = Inventory.objects.create(
            product=product,
            branch=branch,
            quantity_on_hand=100
        )
        
        # Create sale
        sale_data = {
            'receipt_number': 'TEST001',
            'branch': branch.id,
            'cashier': self.user.id,
            'payment_method': 'CASH',
            'amount_paid': 100.00,
            'items': [
                {
                    'product': product.id,
                    'quantity': 5,
                    'unit_price': 20.00
                }
            ]
        }
        
        response = self.client.post('/api/sales/transactions/', sale_data, format='json')
        assert response.status_code == 201
        
        # Check inventory decreased
        inventory.refresh_from_db()
        assert inventory.quantity_on_hand == 95
```

### 3. API Tests
Test REST API endpoints.

**Example**:
```python
# tests/test_api.py
import pytest
from rest_framework.test import APIClient

@pytest.mark.django_db
class TestProductAPI:
    def setup_method(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='test',
            password='test123',
            role='CASHIER'
        )
        # Get JWT token
        response = self.client.post('/api/token/', {
            'username': 'test',
            'password': 'test123'
        })
        self.token = response.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {self.token}')
    
    def test_search_product_by_barcode(self):
        """Test barcode search endpoint"""
        response = self.client.get(
            '/api/inventory/products/search_by_barcode/',
            {'barcode': '123456'}
        )
        assert response.status_code == 200
        assert response.data['barcode'] == '123456'
    
    def test_unauthorized_access(self):
        """Test that unauthenticated requests are rejected"""
        client = APIClient()  # No authentication
        response = client.get('/api/inventory/products/')
        assert response.status_code == 401
```

### 4. Permission Tests
Test role-based access control.

**Example**:
```python
# tests/test_permissions.py
import pytest

@pytest.mark.django_db
class TestPermissions:
    def test_cashier_can_create_sale(self):
        """Cashiers should be able to create sales"""
        client = APIClient()
        cashier = User.objects.create_user(
            username='cashier',
            password='test123',
            role='CASHIER',
            branch=branch
        )
        client.force_authenticate(user=cashier)
        
        response = client.post('/api/sales/transactions/', sale_data, format='json')
        assert response.status_code in [200, 201]
    
    def test_cashier_cannot_manage_users(self):
        """Cashiers should not be able to manage users"""
        client = APIClient()
        cashier = User.objects.create_user(
            username='cashier',
            password='test123',
            role='CASHIER'
        )
        client.force_authenticate(user=cashier)
        
        response = client.post('/api/users/', user_data, format='json')
        assert response.status_code == 403
```

## Running Tests

### Setup Test Environment
```bash
# Create test database
createdb melcom_sims_test

# Install test dependencies
pip install pytest pytest-django pytest-cov factory-boy
```

### Run All Tests
```bash
pytest
```

### Run Specific Test File
```bash
pytest tests/test_sales.py
```

### Run Specific Test
```bash
pytest tests/test_sales.py::TestSalesIntegration::test_complete_sale
```

### Run with Coverage
```bash
pytest --cov=. --cov-report=html
```

### Run in Verbose Mode
```bash
pytest -v
```

### Run with Output
```bash
pytest -s
```

## Test Configuration

### pytest.ini
```ini
[pytest]
DJANGO_SETTINGS_MODULE = melcom_sims.settings
python_files = tests.py test_*.py *_tests.py
python_classes = Test*
python_functions = test_*
addopts = 
    --reuse-db
    --nomigrations
    --cov=.
    --cov-report=html
    --cov-report=term
```

### conftest.py
```python
# tests/conftest.py
import pytest
from django.contrib.auth import get_user_model
from inventory.models import Branch, Category, Product

User = get_user_model()

@pytest.fixture
def branch(db):
    return Branch.objects.create(
        code='TEST01',
        name='Test Branch',
        location='Test Location',
        phone='0201234567'
    )

@pytest.fixture
def category(db):
    return Category.objects.create(
        name='Test Category',
        description='Test Description'
    )

@pytest.fixture
def product(db, category):
    return Product.objects.create(
        sku='TEST001',
        barcode='123456789',
        name='Test Product',
        category=category,
        unit_price=100.00,
        cost_price=50.00,
        reorder_level=10
    )

@pytest.fixture
def cashier(db, branch):
    return User.objects.create_user(
        username='cashier',
        password='test123',
        role='CASHIER',
        branch=branch
    )
```

## Manual Testing Checklist

### POS Testing
- [ ] Barcode scanning works
- [ ] Product search returns correct results
- [ ] Cart updates correctly
- [ ] Payment calculation is accurate
- [ ] Change calculation is correct
- [ ] Receipt generation works
- [ ] Inventory updates after sale
- [ ] Multiple payment methods work

### Inventory Testing
- [ ] Stock receiving updates inventory
- [ ] Adjustments modify stock correctly
- [ ] Transfers work between branches
- [ ] Low stock alerts appear
- [ ] Stock search works
- [ ] Reports generate correctly

### User Management
- [ ] Login works for all roles
- [ ] Permissions are enforced
- [ ] Password reset works
- [ ] User creation works
- [ ] Role changes take effect

### Reports Testing
- [ ] Sales reports generate correctly
- [ ] Date filters work
- [ ] Branch filters work
- [ ] Export functions work
- [ ] Data is accurate

## Performance Testing

### Load Testing with Locust
```python
# locustfile.py
from locust import HttpUser, task, between

class MelcomUser(HttpUser):
    wait_time = between(1, 3)
    
    def on_start(self):
        # Login
        response = self.client.post("/api/token/", {
            "username": "test",
            "password": "test123"
        })
        self.token = response.json()['access']
        self.client.headers = {'Authorization': f'Bearer {self.token}'}
    
    @task(3)
    def view_products(self):
        self.client.get("/api/inventory/products/")
    
    @task(1)
    def create_sale(self):
        self.client.post("/api/sales/transactions/", json={
            # Sale data
        })
```

Run load test:
```bash
locust -f locustfile.py
```

## Test Data Management

### Create Test Data
```bash
python manage.py load_sample_data
```

### Reset Test Database
```bash
python manage.py flush --no-input
python manage.py migrate
python manage.py load_sample_data
```

## Continuous Integration

### GitHub Actions Example
```yaml
# .github/workflows/tests.yml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    services:
      postgres:
        image: postgres:15
        env:
          POSTGRES_PASSWORD: postgres
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
    
    steps:
    - uses: actions/checkout@v2
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: 3.11
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
    
    - name: Run tests
      run: |
        pytest --cov=. --cov-report=xml
    
    - name: Upload coverage
      uses: codecov/codecov-action@v2
```

## Quality Metrics

### Target Coverage
- Overall: > 80%
- Models: > 90%
- Views/API: > 85%
- Utilities: > 95%

### Code Quality
- Flake8: No errors
- Black: Formatted
- MyPy: Type checked (optional)

## Best Practices

1. **Write tests first** (TDD when possible)
2. **Keep tests isolated** (no dependencies between tests)
3. **Use fixtures** for common setup
4. **Test edge cases** and error conditions
5. **Mock external dependencies**
6. **Keep tests fast** (< 1 second per test)
7. **Maintain test data** separate from production
8. **Document complex tests**
9. **Run tests before commit**
10. **Monitor test coverage**

## Troubleshooting

### Tests Fail Locally But Pass in CI
- Check Python version
- Check dependencies versions
- Check environment variables
- Check database state

### Slow Tests
- Use `--reuse-db` flag
- Use `--nomigrations` flag
- Mock expensive operations
- Optimize database queries

### Flaky Tests
- Avoid time-dependent tests
- Use freezegun for time mocking
- Ensure proper cleanup
- Check for race conditions

---

**Document Version**: 1.0  
**Last Updated**: January 31, 2026  
**Author**: Melcom SIMS Development Team
