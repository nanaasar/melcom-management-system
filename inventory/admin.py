from django.contrib import admin
from .models import (
    Branch, Category, Product, Inventory,
    StockAdjustment, StockTransfer, StockReceipt, StockReceiptItem
)


@admin.register(Branch)
class BranchAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'location', 'manager', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('code', 'name', 'location')


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'parent', 'is_active')
    list_filter = ('is_active', 'parent')
    search_fields = ('name',)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('sku', 'name', 'category', 'unit_price', 'reorder_level', 'is_active')
    list_filter = ('category', 'is_active')
    search_fields = ('sku', 'barcode', 'name')


@admin.register(Inventory)
class InventoryAdmin(admin.ModelAdmin):
    list_display = ('product', 'branch', 'quantity_on_hand', 'quantity_reserved', 'available_quantity')
    list_filter = ('branch',)
    search_fields = ('product__name', 'product__sku')


@admin.register(StockAdjustment)
class StockAdjustmentAdmin(admin.ModelAdmin):
    list_display = ('reference_number', 'inventory', 'adjustment_type', 'quantity_change', 'adjusted_by', 'created_at')
    list_filter = ('adjustment_type', 'created_at')
    search_fields = ('reference_number',)


@admin.register(StockTransfer)
class StockTransferAdmin(admin.ModelAdmin):
    list_display = ('transfer_number', 'product', 'from_branch', 'to_branch', 'quantity', 'status', 'requested_date')
    list_filter = ('status', 'requested_date')
    search_fields = ('transfer_number',)


class StockReceiptItemInline(admin.TabularInline):
    model = StockReceiptItem
    extra = 1


@admin.register(StockReceipt)
class StockReceiptAdmin(admin.ModelAdmin):
    list_display = ('receipt_number', 'branch', 'supplier_name', 'total_amount', 'received_date')
    list_filter = ('branch', 'received_date')
    search_fields = ('receipt_number', 'supplier_name')
    inlines = [StockReceiptItemInline]
