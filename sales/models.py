from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal


class Sale(models.Model):
    """Sales transactions at POS"""
    
    class PaymentMethod(models.TextChoices):
        CASH = 'CASH', 'Cash'
        CARD = 'CARD', 'Card'
        MOBILE_MONEY = 'MOBILE_MONEY', 'Mobile Money'
        BANK_TRANSFER = 'BANK_TRANSFER', 'Bank Transfer'

    receipt_number = models.CharField(max_length=50, unique=True, db_index=True)
    branch = models.ForeignKey('inventory.Branch', on_delete=models.PROTECT, related_name='sales')
    cashier = models.ForeignKey('users.User', on_delete=models.PROTECT, related_name='sales')
    customer_name = models.CharField(max_length=200, blank=True)
    customer_phone = models.CharField(max_length=15, blank=True)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    tax_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    discount_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    amount_paid = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    change_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    payment_method = models.CharField(max_length=20, choices=PaymentMethod.choices)
    payment_reference = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    is_voided = models.BooleanField(default=False)
    voided_by = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='voided_sales'
    )
    voided_reason = models.TextField(blank=True)
    voided_at = models.DateTimeField(null=True, blank=True)
    sale_date = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        db_table = 'sales'
        ordering = ['-sale_date']
        indexes = [
            models.Index(fields=['-sale_date']),
            models.Index(fields=['receipt_number']),
            models.Index(fields=['branch', '-sale_date']),
        ]

    def __str__(self):
        return f"{self.receipt_number} - GHS {self.total_amount}"

    def calculate_totals(self):
        """Calculate sale totals from items"""
        items = self.items.all()
        self.subtotal = sum(item.line_total for item in items)
        self.total_amount = self.subtotal + self.tax_amount - self.discount_amount
        self.change_amount = self.amount_paid - self.total_amount if self.amount_paid >= self.total_amount else 0


class SaleItem(models.Model):
    """Line items in a sale"""
    sale = models.ForeignKey(Sale, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey('inventory.Product', on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    discount_percent = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(Decimal('0')), MinValueValidator(Decimal('100'))]
    )
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    line_total = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        db_table = 'sale_items'
        ordering = ['id']

    def __str__(self):
        return f"{self.product.name} x {self.quantity}"

    def save(self, *args, **kwargs):
        # Calculate line total
        subtotal = self.quantity * self.unit_price
        self.discount_amount = (subtotal * self.discount_percent) / 100
        self.line_total = subtotal - self.discount_amount
        super().save(*args, **kwargs)


class SaleReturn(models.Model):
    """Customer returns"""
    
    return_number = models.CharField(max_length=50, unique=True)
    original_sale = models.ForeignKey(Sale, on_delete=models.PROTECT, related_name='returns')
    branch = models.ForeignKey('inventory.Branch', on_delete=models.PROTECT)
    processed_by = models.ForeignKey('users.User', on_delete=models.PROTECT)
    reason = models.TextField()
    refund_amount = models.DecimalField(max_digits=12, decimal_places=2)
    refund_method = models.CharField(max_length=20, choices=Sale.PaymentMethod.choices)
    return_date = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'sale_returns'
        ordering = ['-return_date']

    def __str__(self):
        return f"{self.return_number} - Return for {self.original_sale.receipt_number}"


class SaleReturnItem(models.Model):
    """Items being returned"""
    sale_return = models.ForeignKey(SaleReturn, on_delete=models.CASCADE, related_name='items')
    sale_item = models.ForeignKey(SaleItem, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField()
    refund_amount = models.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        db_table = 'sale_return_items'

    def __str__(self):
        return f"Return: {self.sale_item.product.name} x {self.quantity}"
