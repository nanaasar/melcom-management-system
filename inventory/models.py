from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal


class Branch(models.Model):
    """Melcom retail branches"""
    code = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=100)
    location = models.CharField(max_length=200)
    phone = models.CharField(max_length=15)
    email = models.EmailField(blank=True)
    manager = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='managed_branch'
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'branches'
        ordering = ['name']
        verbose_name_plural = 'Branches'

    def __str__(self):
        return f"{self.code} - {self.name}"


class Category(models.Model):
    """Product categories"""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    parent = models.ForeignKey(
        'self',
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='subcategories'
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'categories'
        ordering = ['name']
        verbose_name_plural = 'Categories'

    def __str__(self):
        return self.name


class Product(models.Model):
    """Products sold in Melcom stores"""
    sku = models.CharField(max_length=50, unique=True, verbose_name='SKU')
    barcode = models.CharField(max_length=100, unique=True, db_index=True)
    name = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='products')
    unit_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    cost_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    reorder_level = models.PositiveIntegerField(default=10)
    unit_of_measure = models.CharField(max_length=20, default='PCS')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'products'
        ordering = ['name']
        indexes = [
            models.Index(fields=['barcode']),
            models.Index(fields=['sku']),
        ]

    def __str__(self):
        return f"{self.sku} - {self.name}"


class Inventory(models.Model):
    """Stock levels per branch"""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='inventory')
    branch = models.ForeignKey(Branch, on_delete=models.CASCADE, related_name='inventory')
    quantity_on_hand = models.IntegerField(default=0)
    quantity_reserved = models.IntegerField(default=0)  # For pending orders
    last_restock_date = models.DateTimeField(null=True, blank=True)
    last_sale_date = models.DateTimeField(null=True, blank=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'inventory'
        unique_together = [['product', 'branch']]
        ordering = ['branch', 'product']
        verbose_name_plural = 'Inventory'

    def __str__(self):
        return f"{self.product.name} @ {self.branch.name}: {self.quantity_on_hand}"

    @property
    def available_quantity(self):
        return self.quantity_on_hand - self.quantity_reserved

    @property
    def is_below_reorder_level(self):
        return self.quantity_on_hand < self.product.reorder_level


class StockAdjustment(models.Model):
    """Stock adjustments and corrections"""
    
    class AdjustmentType(models.TextChoices):
        DAMAGE = 'DAMAGE', 'Damaged Goods'
        THEFT = 'THEFT', 'Theft/Loss'
        RECOUNT = 'RECOUNT', 'Physical Recount'
        RETURN = 'RETURN', 'Customer Return'
        EXPIRED = 'EXPIRED', 'Expired Stock'
        OTHER = 'OTHER', 'Other'

    inventory = models.ForeignKey(Inventory, on_delete=models.CASCADE, related_name='adjustments')
    adjustment_type = models.CharField(max_length=20, choices=AdjustmentType.choices)
    quantity_change = models.IntegerField()  # Can be positive or negative
    reason = models.TextField()
    reference_number = models.CharField(max_length=50, unique=True)
    adjusted_by = models.ForeignKey('users.User', on_delete=models.PROTECT)
    approved_by = models.ForeignKey(
        'users.User',
        on_delete=models.PROTECT,
        related_name='approved_adjustments',
        null=True,
        blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'stock_adjustments'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.reference_number} - {self.inventory.product.name}"


class StockTransfer(models.Model):
    """Stock transfers between branches"""
    
    class TransferStatus(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        IN_TRANSIT = 'IN_TRANSIT', 'In Transit'
        COMPLETED = 'COMPLETED', 'Completed'
        CANCELLED = 'CANCELLED', 'Cancelled'

    transfer_number = models.CharField(max_length=50, unique=True)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    from_branch = models.ForeignKey(Branch, on_delete=models.PROTECT, related_name='transfers_out')
    to_branch = models.ForeignKey(Branch, on_delete=models.PROTECT, related_name='transfers_in')
    quantity = models.PositiveIntegerField()
    status = models.CharField(max_length=20, choices=TransferStatus.choices, default=TransferStatus.PENDING)
    requested_by = models.ForeignKey('users.User', on_delete=models.PROTECT, related_name='transfers_requested')
    approved_by = models.ForeignKey(
        'users.User',
        on_delete=models.PROTECT,
        related_name='transfers_approved',
        null=True,
        blank=True
    )
    received_by = models.ForeignKey(
        'users.User',
        on_delete=models.PROTECT,
        related_name='transfers_received',
        null=True,
        blank=True
    )
    notes = models.TextField(blank=True)
    requested_date = models.DateTimeField(auto_now_add=True)
    approved_date = models.DateTimeField(null=True, blank=True)
    completed_date = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'stock_transfers'
        ordering = ['-requested_date']

    def __str__(self):
        return f"{self.transfer_number}: {self.from_branch.code} → {self.to_branch.code}"


class StockReceipt(models.Model):
    """Stock received from suppliers"""
    
    receipt_number = models.CharField(max_length=50, unique=True)
    branch = models.ForeignKey(Branch, on_delete=models.PROTECT)
    supplier_name = models.CharField(max_length=200)
    supplier_invoice = models.CharField(max_length=50)
    received_by = models.ForeignKey('users.User', on_delete=models.PROTECT)
    notes = models.TextField(blank=True)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    received_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'stock_receipts'
        ordering = ['-received_date']

    def __str__(self):
        return f"{self.receipt_number} - {self.supplier_name}"


class StockReceiptItem(models.Model):
    """Items in a stock receipt"""
    receipt = models.ForeignKey(StockReceipt, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField()
    unit_cost = models.DecimalField(max_digits=10, decimal_places=2)
    total_cost = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        db_table = 'stock_receipt_items'

    def __str__(self):
        return f"{self.product.name} x {self.quantity}"

    def save(self, *args, **kwargs):
        self.total_cost = self.quantity * self.unit_cost
        super().save(*args, **kwargs)
