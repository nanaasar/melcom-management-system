from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Custom User model with role and branch assignment"""
    
    class Role(models.TextChoices):
        ADMIN = 'ADMIN', 'Administrator'
        BRANCH_MANAGER = 'BRANCH_MANAGER', 'Branch Manager'
        INVENTORY_OFFICER = 'INVENTORY_OFFICER', 'Inventory Officer'
        CASHIER = 'CASHIER', 'Cashier'
    
    role = models.CharField(
        max_length=20,
        choices=Role.choices,
        default=Role.CASHIER
    )
    phone = models.CharField(max_length=15, blank=True)
    branch = models.ForeignKey(
        'inventory.Branch',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='users'
    )
    is_active_employee = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'users'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.username} - {self.get_role_display()}"

    @property
    def can_process_sales(self):
        return self.role in [self.Role.CASHIER, self.Role.BRANCH_MANAGER, self.Role.ADMIN]

    @property
    def can_manage_inventory(self):
        return self.role in [self.Role.INVENTORY_OFFICER, self.Role.BRANCH_MANAGER, self.Role.ADMIN]

    @property
    def can_adjust_stock(self):
        return self.role in [self.Role.INVENTORY_OFFICER, self.Role.BRANCH_MANAGER, self.Role.ADMIN]

    @property
    def can_view_reports(self):
        return True  # All users can view basic reports

    @property
    def can_manage_users(self):
        return self.role in [self.Role.BRANCH_MANAGER, self.Role.ADMIN]
