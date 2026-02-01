from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from inventory.models import Branch, Category, Product, Inventory
from decimal import Decimal

User = get_user_model()


class Command(BaseCommand):
    help = 'Populate database with sample data for testing'

    def handle(self, *args, **kwargs):
        self.stdout.write('Creating sample data...')
        
        # Create branches
        branches_data = [
            {'code': 'ACC01', 'name': 'Accra Central', 'location': 'Accra Central, High Street', 'phone': '0302123456'},
            {'code': 'KUM01', 'name': 'Kumasi Main', 'location': 'Kumasi Adum', 'phone': '0322123456'},
            {'code': 'TAM01', 'name': 'Takoradi Branch', 'location': 'Takoradi Market Circle', 'phone': '0312123456'},
        ]
        
        branches = []
        for data in branches_data:
            branch, created = Branch.objects.get_or_create(
                code=data['code'],
                defaults=data
            )
            branches.append(branch)
            if created:
                self.stdout.write(self.style.SUCCESS(f'✓ Created branch: {branch.name}'))
        
        # Create categories
        categories_data = [
            {'name': 'Electronics', 'description': 'Electronic devices and gadgets'},
            {'name': 'Home Appliances', 'description': 'Home and kitchen appliances'},
            {'name': 'Furniture', 'description': 'Home and office furniture'},
            {'name': 'Clothing', 'description': 'Clothing and fashion items'},
            {'name': 'Groceries', 'description': 'Food and household items'},
        ]
        
        categories = []
        for data in categories_data:
            category, created = Category.objects.get_or_create(
                name=data['name'],
                defaults=data
            )
            categories.append(category)
            if created:
                self.stdout.write(self.style.SUCCESS(f'✓ Created category: {category.name}'))
        
        # Create products
        products_data = [
            # Electronics
            {'sku': 'TV-SAM-43', 'barcode': '8806090123456', 'name': 'Samsung 43" LED TV', 'category': 0, 'unit_price': 2500.00, 'cost_price': 2000.00, 'reorder_level': 5},
            {'sku': 'TV-LG-55', 'barcode': '8806090123457', 'name': 'LG 55" Smart TV 4K', 'category': 0, 'unit_price': 3800.00, 'cost_price': 3200.00, 'reorder_level': 3},
            {'sku': 'TV-SON-32', 'barcode': '8806090123458', 'name': 'Sony 32" LED TV', 'category': 0, 'unit_price': 1800.00, 'cost_price': 1500.00, 'reorder_level': 8},
            {'sku': 'LAP-HP-15', 'barcode': '8806090123459', 'name': 'HP Laptop 15.6" Core i5', 'category': 0, 'unit_price': 3500.00, 'cost_price': 3000.00, 'reorder_level': 3},
            {'sku': 'LAP-DEL-14', 'barcode': '8806090123460', 'name': 'Dell Laptop 14" Core i7', 'category': 0, 'unit_price': 4200.00, 'cost_price': 3600.00, 'reorder_level': 2},
            {'sku': 'PHN-SAM-A54', 'barcode': '8806090123461', 'name': 'Samsung Galaxy A54', 'category': 0, 'unit_price': 1800.00, 'cost_price': 1500.00, 'reorder_level': 10},
            {'sku': 'PHN-IPH-13', 'barcode': '8806090123462', 'name': 'iPhone 13 128GB', 'category': 0, 'unit_price': 4500.00, 'cost_price': 4000.00, 'reorder_level': 5},
            {'sku': 'PHN-XIA-12', 'barcode': '8806090123463', 'name': 'Xiaomi Redmi Note 12', 'category': 0, 'unit_price': 1200.00, 'cost_price': 900.00, 'reorder_level': 15},
            {'sku': 'TAB-SAM-A8', 'barcode': '8806090123464', 'name': 'Samsung Galaxy Tab A8', 'category': 0, 'unit_price': 1500.00, 'cost_price': 1200.00, 'reorder_level': 6},
            {'sku': 'SPK-JBL-GO3', 'barcode': '8806090123465', 'name': 'JBL GO 3 Bluetooth Speaker', 'category': 0, 'unit_price': 180.00, 'cost_price': 140.00, 'reorder_level': 20},
            {'sku': 'HDP-SON-WH', 'barcode': '8806090123466', 'name': 'Sony WH-1000XM4 Headphones', 'category': 0, 'unit_price': 1400.00, 'cost_price': 1100.00, 'reorder_level': 8},
            
            # Home Appliances
            {'sku': 'FRG-LG-200', 'barcode': '8806090123467', 'name': 'LG Refrigerator 200L', 'category': 1, 'unit_price': 1500.00, 'cost_price': 1200.00, 'reorder_level': 2},
            {'sku': 'FRG-SAM-350', 'barcode': '8806090123468', 'name': 'Samsung Refrigerator 350L Double Door', 'category': 1, 'unit_price': 2800.00, 'cost_price': 2300.00, 'reorder_level': 2},
            {'sku': 'FRZ-HAI-180', 'barcode': '8806090123469', 'name': 'Haisense Chest Freezer 180L', 'category': 1, 'unit_price': 1200.00, 'cost_price': 950.00, 'reorder_level': 3},
            {'sku': 'MIC-PAN-25', 'barcode': '8806090123470', 'name': 'Panasonic Microwave 25L', 'category': 1, 'unit_price': 450.00, 'cost_price': 350.00, 'reorder_level': 5},
            {'sku': 'MIC-SAM-28', 'barcode': '8806090123471', 'name': 'Samsung Microwave 28L Digital', 'category': 1, 'unit_price': 550.00, 'cost_price': 420.00, 'reorder_level': 5},
            {'sku': 'BLN-PHI-600', 'barcode': '8806090123472', 'name': 'Philips Blender 600W', 'category': 1, 'unit_price': 200.00, 'cost_price': 150.00, 'reorder_level': 8},
            {'sku': 'BLN-BIO-800', 'barcode': '8806090123473', 'name': 'Binatone Blender 800W Glass Jar', 'category': 1, 'unit_price': 280.00, 'cost_price': 220.00, 'reorder_level': 10},
            {'sku': 'IRN-PHI-2000', 'barcode': '8806090123474', 'name': 'Philips Steam Iron 2000W', 'category': 1, 'unit_price': 180.00, 'cost_price': 130.00, 'reorder_level': 12},
            {'sku': 'FAN-BIO-16', 'barcode': '8806090123475', 'name': 'Binatone Standing Fan 16"', 'category': 1, 'unit_price': 150.00, 'cost_price': 110.00, 'reorder_level': 10},
            {'sku': 'AC-LG-1HP', 'barcode': '8806090123476', 'name': 'LG Air Conditioner 1.0HP', 'category': 1, 'unit_price': 1800.00, 'cost_price': 1500.00, 'reorder_level': 3},
            {'sku': 'WM-SAM-7KG', 'barcode': '8806090123477', 'name': 'Samsung Washing Machine 7KG', 'category': 1, 'unit_price': 2200.00, 'cost_price': 1800.00, 'reorder_level': 2},
            
            # Furniture
            {'sku': 'SOF-3S-BRN', 'barcode': '8806090123478', 'name': '3-Seater Sofa Brown Leather', 'category': 2, 'unit_price': 1200.00, 'cost_price': 900.00, 'reorder_level': 2},
            {'sku': 'SOF-2S-GRY', 'barcode': '8806090123479', 'name': '2-Seater Sofa Grey Fabric', 'category': 2, 'unit_price': 800.00, 'cost_price': 600.00, 'reorder_level': 3},
            {'sku': 'CHR-OFF-BLK', 'barcode': '8806090123480', 'name': 'Office Chair Black Leather Executive', 'category': 2, 'unit_price': 350.00, 'cost_price': 250.00, 'reorder_level': 8},
            {'sku': 'DSK-OFF-WD', 'barcode': '8806090123481', 'name': 'Office Desk Wooden L-Shape', 'category': 2, 'unit_price': 400.00, 'cost_price': 300.00, 'reorder_level': 5},
            {'sku': 'BED-QN-WD', 'barcode': '8806090123482', 'name': 'Queen Size Bed Frame Wooden', 'category': 2, 'unit_price': 900.00, 'cost_price': 700.00, 'reorder_level': 3},
            {'sku': 'WRD-3DR-WD', 'barcode': '8806090123483', 'name': 'Wardrobe 3 Door Wooden Brown', 'category': 2, 'unit_price': 1100.00, 'cost_price': 850.00, 'reorder_level': 2},
            {'sku': 'TBL-DIN-6S', 'barcode': '8806090123484', 'name': 'Dining Table Set 6 Seater', 'category': 2, 'unit_price': 1500.00, 'cost_price': 1150.00, 'reorder_level': 2},
            {'sku': 'SHF-BK-5T', 'barcode': '8806090123485', 'name': 'Book Shelf 5 Tier Wooden', 'category': 2, 'unit_price': 280.00, 'cost_price': 200.00, 'reorder_level': 6},
            
            # Clothing
            {'sku': 'TSH-MEN-L', 'barcode': '8806090123486', 'name': 'Men T-Shirt Cotton Large', 'category': 3, 'unit_price': 50.00, 'cost_price': 30.00, 'reorder_level': 20},
            {'sku': 'TSH-MEN-XL', 'barcode': '8806090123487', 'name': 'Men T-Shirt Cotton XL', 'category': 3, 'unit_price': 50.00, 'cost_price': 30.00, 'reorder_level': 20},
            {'sku': 'JNS-WMN-M', 'barcode': '8806090123488', 'name': 'Women Jeans Slim Fit Medium', 'category': 3, 'unit_price': 120.00, 'cost_price': 80.00, 'reorder_level': 15},
            {'sku': 'JNS-MEN-L', 'barcode': '8806090123489', 'name': 'Men Jeans Regular Fit Large', 'category': 3, 'unit_price': 130.00, 'cost_price': 90.00, 'reorder_level': 15},
            {'sku': 'DRS-WMN-M', 'barcode': '8806090123490', 'name': 'Women Dress Casual Medium', 'category': 3, 'unit_price': 180.00, 'cost_price': 120.00, 'reorder_level': 12},
            {'sku': 'SHT-MEN-L', 'barcode': '8806090123491', 'name': 'Men Formal Shirt White Large', 'category': 3, 'unit_price': 85.00, 'cost_price': 55.00, 'reorder_level': 18},
            {'sku': 'SKT-WMN-M', 'barcode': '8806090123492', 'name': 'Women Skirt Office Medium', 'category': 3, 'unit_price': 95.00, 'cost_price': 60.00, 'reorder_level': 15},
            {'sku': 'SHO-MEN-42', 'barcode': '8806090123493', 'name': 'Men Formal Shoes Black Size 42', 'category': 3, 'unit_price': 220.00, 'cost_price': 160.00, 'reorder_level': 10},
            {'sku': 'SHO-WMN-38', 'barcode': '8806090123494', 'name': 'Women Heels Black Size 38', 'category': 3, 'unit_price': 180.00, 'cost_price': 130.00, 'reorder_level': 12},
            {'sku': 'BAG-WMN-LD', 'barcode': '8806090123495', 'name': 'Women Handbag Leather', 'category': 3, 'unit_price': 150.00, 'cost_price': 100.00, 'reorder_level': 15},
            
            # Groceries
            {'sku': 'RIC-10KG', 'barcode': '8806090123496', 'name': 'Rice 10kg Bag Perfumed', 'category': 4, 'unit_price': 80.00, 'cost_price': 60.00, 'reorder_level': 50},
            {'sku': 'RIC-5KG', 'barcode': '8806090123497', 'name': 'Rice 5kg Bag Jasmine', 'category': 4, 'unit_price': 42.00, 'cost_price': 32.00, 'reorder_level': 60},
            {'sku': 'OIL-VEG-5L', 'barcode': '8806090123498', 'name': 'Vegetable Oil 5L', 'category': 4, 'unit_price': 45.00, 'cost_price': 35.00, 'reorder_level': 30},
            {'sku': 'OIL-PLM-3L', 'barcode': '8806090123499', 'name': 'Palm Oil 3L', 'category': 4, 'unit_price': 38.00, 'cost_price': 28.00, 'reorder_level': 40},
            {'sku': 'SGR-2KG', 'barcode': '8806090123500', 'name': 'Sugar 2kg Pack', 'category': 4, 'unit_price': 22.00, 'cost_price': 16.00, 'reorder_level': 70},
            {'sku': 'FLR-5KG', 'barcode': '8806090123501', 'name': 'Flour 5kg Bag', 'category': 4, 'unit_price': 35.00, 'cost_price': 26.00, 'reorder_level': 50},
            {'sku': 'MLK-PWD-900G', 'barcode': '8806090123502', 'name': 'Milk Powder 900g', 'category': 4, 'unit_price': 52.00, 'cost_price': 40.00, 'reorder_level': 35},
            {'sku': 'SAP-LIQ-1L', 'barcode': '8806090123503', 'name': 'Liquid Soap 1L', 'category': 4, 'unit_price': 18.00, 'cost_price': 12.00, 'reorder_level': 45},
            {'sku': 'DTG-PWD-1KG', 'barcode': '8806090123504', 'name': 'Detergent Powder 1kg', 'category': 4, 'unit_price': 25.00, 'cost_price': 18.00, 'reorder_level': 55},
            {'sku': 'TSP-ROLL-10', 'barcode': '8806090123505', 'name': 'Toilet Paper 10 Rolls', 'category': 4, 'unit_price': 32.00, 'cost_price': 24.00, 'reorder_level': 40},
        ]
        
        products = []
        for data in products_data:
            cat_idx = data.pop('category')
            product, created = Product.objects.get_or_create(
                sku=data['sku'],
                defaults={
                    **data,
                    'category': categories[cat_idx],
                    'unit_price': Decimal(str(data['unit_price'])),
                    'cost_price': Decimal(str(data['cost_price'])),
                }
            )
            products.append(product)
            if created:
                self.stdout.write(self.style.SUCCESS(f'✓ Created product: {product.name}'))
        
        # Create inventory for each product in each branch
        for product in products:
            for branch in branches:
                # Random initial stock quantity
                import random
                initial_qty = random.randint(10, 100)
                
                inventory, created = Inventory.objects.get_or_create(
                    product=product,
                    branch=branch,
                    defaults={'quantity_on_hand': initial_qty}
                )
                if created:
                    self.stdout.write(f'  ✓ Added {initial_qty} units of {product.sku} to {branch.code}')
        
        # Create users if they don't exist
        users_data = [
            {'username': 'admin', 'email': 'admin@melcom.com', 'role': 'ADMIN', 'first_name': 'System', 'last_name': 'Admin', 'password': 'admin123'},
            {'username': 'manager1', 'email': 'manager1@melcom.com', 'role': 'BRANCH_MANAGER', 'first_name': 'John', 'last_name': 'Mensah', 'password': 'manager123', 'branch': 0},
            {'username': 'cashier1', 'email': 'cashier1@melcom.com', 'role': 'CASHIER', 'first_name': 'Mary', 'last_name': 'Asante', 'password': 'cashier123', 'branch': 0},
            {'username': 'inventory1', 'email': 'inventory1@melcom.com', 'role': 'INVENTORY_OFFICER', 'first_name': 'Kwame', 'last_name': 'Osei', 'password': 'inventory123', 'branch': 0},
        ]
        
        for data in users_data:
            password = data.pop('password')
            branch_idx = data.pop('branch', None)
            
            if not User.objects.filter(username=data['username']).exists():
                user = User.objects.create_user(
                    **data,
                    branch=branches[branch_idx] if branch_idx is not None else None
                )
                user.set_password(password)
                user.save()
                self.stdout.write(self.style.SUCCESS(f'✓ Created user: {user.username} ({user.get_role_display()})'))
        
        self.stdout.write(self.style.SUCCESS('\n=== Sample Data Created Successfully! ==='))
        self.stdout.write('\nLogin credentials:')
        self.stdout.write('  Admin: admin / admin123')
        self.stdout.write('  Manager: manager1 / manager123')
        self.stdout.write('  Cashier: cashier1 / cashier123')
        self.stdout.write('  Inventory Officer: inventory1 / inventory123')
        self.stdout.write('\nYou can now test the system with sample data!')
