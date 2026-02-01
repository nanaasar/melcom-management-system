# System Architecture Documentation

## Overview
Melcom SIMS follows a modern, scalable hub-and-spoke architecture with centralized data management and distributed point-of-sale terminals.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────┐
│                         PRESENTATION LAYER                           │
├─────────────────────────────────────────────────────────────────────┤
│  Web Interface (HTML/CSS/JS + Bootstrap)                            │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐             │
│  │  Dashboard   │  │     POS      │  │  Inventory   │             │
│  │   Interface  │  │  Interface   │  │  Management  │             │
│  └──────────────┘  └──────────────┘  └──────────────┘             │
└─────────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────────┐
│                        APPLICATION LAYER                             │
├─────────────────────────────────────────────────────────────────────┤
│                  Django REST Framework API                           │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐          │
│  │  Sales   │  │Inventory │  │  Users   │  │ Reports  │          │
│  │   API    │  │   API    │  │   API    │  │   API    │          │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘          │
│                                                                      │
│  Authentication: JWT | Permissions: Role-Based Access Control       │
└─────────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────────┐
│                         BUSINESS LOGIC LAYER                         │
├─────────────────────────────────────────────────────────────────────┤
│                     Django Application Layer                         │
│  ┌─────────────────────────────────────────────────────────────┐  │
│  │  Business Logic & Validation                                  │  │
│  │  • Inventory synchronization                                  │  │
│  │  • Stock adjustment workflows                                 │  │
│  │  │  • Sale processing & validation                             │  │
│  │  • Reporting & analytics                                      │  │
│  └─────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────────┐
│                          DATA ACCESS LAYER                           │
├─────────────────────────────────────────────────────────────────────┤
│                      Django ORM (Models)                             │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐          │
│  │ Products │  │  Sales   │  │ Branches │  │  Users   │          │
│  │Inventory │  │   Items  │  │ Transfers│  │  Roles   │          │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘          │
└─────────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────────┐
│                         PERSISTENCE LAYER                            │
├─────────────────────────────────────────────────────────────────────┤
│  ┌────────────────────┐              ┌────────────────────┐        │
│  │   PostgreSQL DB    │              │    Redis Cache     │        │
│  │  (Primary Storage) │              │  (Session/Cache)   │        │
│  └────────────────────┘              └────────────────────┘        │
└─────────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────────┐
│                       INFRASTRUCTURE LAYER                           │
├─────────────────────────────────────────────────────────────────────┤
│  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────┐  │
│  │   Docker   │  │   Nginx    │  │ Gunicorn   │  │   Linux    │  │
│  │ Containers │  │   Proxy    │  │   WSGI     │  │   Server   │  │
│  └────────────┘  └────────────┘  └────────────┘  └────────────┘  │
└─────────────────────────────────────────────────────────────────────┘
```

## Component Details

### 1. Presentation Layer
**Technology**: HTML5, CSS3, JavaScript, Bootstrap 5, Chart.js

**Components**:
- **Dashboard**: Real-time metrics, charts, and KPIs
- **POS Interface**: Barcode scanning, cart management, payment processing
- **Inventory Management**: Stock levels, adjustments, transfers, receiving

**Features**:
- Responsive design for different screen sizes
- Real-time updates via AJAX
- Intuitive user interface
- Accessibility compliant

### 2. Application Layer (REST API)
**Technology**: Django REST Framework

**Modules**:
- **Sales API**: Transaction processing, returns, voids
- **Inventory API**: Stock management, transfers, adjustments
- **Users API**: Authentication, authorization, user management
- **Reports API**: Analytics and reporting endpoints
- **Dashboard API**: Aggregated metrics and statistics

**Security**:
- JWT token authentication
- Role-based permissions
- CORS protection
- Rate limiting
- Input validation

### 3. Business Logic Layer
**Technology**: Django Application Layer

**Core Functions**:
- **Inventory Synchronization**: Real-time stock updates across branches
- **Transaction Processing**: Atomic sale operations with inventory updates
- **Validation**: Business rule enforcement
- **Audit Trail**: Complete transaction history
- **Notifications**: Low stock alerts, transfer approvals

### 4. Data Access Layer
**Technology**: Django ORM

**Models**:
- User, Branch, Category, Product
- Inventory, StockAdjustment, StockTransfer, StockReceipt
- Sale, SaleItem, SaleReturn

**Features**:
- Query optimization with select_related and prefetch_related
- Database indexing for performance
- Transaction management
- Concurrency control

### 5. Persistence Layer
**Primary Database**: PostgreSQL 15
- ACID compliance
- Advanced querying
- Full-text search
- JSON field support

**Cache**: Redis
- Session management
- Query result caching
- Real-time data caching
- Pub/Sub for notifications

### 6. Infrastructure Layer
**Containerization**: Docker + Docker Compose
- Isolated environments
- Easy deployment
- Scalability
- Reproducibility

**Web Server**: Nginx
- Reverse proxy
- Load balancing
- Static file serving
- SSL/TLS termination

**Application Server**: Gunicorn
- WSGI HTTP server
- Worker process management
- Request handling

## Data Flow

### Sale Transaction Flow
```
1. Cashier scans barcode
2. Frontend sends request to /api/inventory/products/search_by_barcode/
3. Product details returned
4. Product added to cart (client-side)
5. Cashier completes sale
6. POST /api/sales/transactions/ with cart items
7. Backend validates:
   - Stock availability
   - User permissions
   - Payment amount
8. Transaction created in database
9. Inventory decremented (atomic operation)
10. Receipt generated
11. Response sent to frontend
12. Receipt displayed/printed
```

### Inventory Update Flow
```
1. Stock received from supplier
2. Inventory officer enters receipt details
3. POST /api/inventory/receipts/
4. Backend creates StockReceipt record
5. For each item:
   - Create StockReceiptItem
   - Update Inventory quantity
   - Set last_restock_date
6. Transaction committed
7. Confirmation returned
8. Dashboard updated with new stock levels
```

## Security Architecture

### Authentication
- JWT token-based authentication
- Token expiration (8 hours)
- Refresh token rotation
- Secure password hashing (PBKDF2)

### Authorization
- Role-based access control (RBAC)
- Permission checks at view level
- Object-level permissions
- Branch-specific access

### Data Protection
- SQL injection prevention (ORM)
- XSS protection
- CSRF protection
- Secure cookies (production)
- HTTPS enforcement (production)

## Scalability Considerations

### Horizontal Scaling
- Stateless application design
- Load balancer ready
- Session storage in Redis
- Database connection pooling

### Vertical Scaling
- Database optimization
- Query caching
- Index optimization
- Lazy loading

### Performance Optimization
- Redis caching layer
- Static file CDN
- Database query optimization
- Async task processing (Celery ready)

## High Availability

### Database
- PostgreSQL replication
- Automated backups
- Point-in-time recovery

### Application
- Multiple web server instances
- Load balancing
- Health checks
- Graceful restarts

### Monitoring
- Application logging
- Error tracking
- Performance metrics
- Alert system

## Deployment Architecture

### Development
```
Local Machine
├── Django Dev Server
├── PostgreSQL (local)
└── Redis (local)
```

### Production
```
Cloud Infrastructure
├── Load Balancer
├── Nginx (Static Files + Reverse Proxy)
├── Django App Servers (2-3 instances)
├── PostgreSQL (Master + Replicas)
├── Redis (Master + Replica)
└── Backup Storage
```

## Technology Justification

### Why Django?
- Mature and stable framework
- Built-in admin interface
- Excellent ORM
- Strong security features
- Large ecosystem

### Why PostgreSQL?
- ACID compliance for financial data
- Advanced features (JSON, full-text search)
- Excellent performance
- Reliable and stable

### Why Redis?
- Fast in-memory caching
- Session management
- Real-time capabilities
- Pub/Sub support

### Why Docker?
- Consistent environments
- Easy deployment
- Isolation
- Scalability

## Future Enhancements

### Phase 2 Features
- Mobile app (iOS/Android)
- Offline mode with sync
- Advanced analytics with ML
- Barcode label printing
- Customer loyalty program

### Technical Improvements
- GraphQL API
- WebSocket for real-time updates
- Microservices architecture
- Kubernetes orchestration
- Message queue (RabbitMQ)

---

**Document Version**: 1.0  
**Last Updated**: January 31, 2026  
**Author**: Melcom SIMS Development Team
