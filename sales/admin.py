from django.contrib import admin
from .models import Sale, SaleItem, SaleReturn, SaleReturnItem


class SaleItemInline(admin.TabularInline):
    model = SaleItem
    extra = 0
    readonly_fields = ['line_total']


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ('receipt_number', 'branch', 'cashier', 'total_amount', 'payment_method', 'is_voided', 'sale_date')
    list_filter = ('branch', 'payment_method', 'is_voided', 'sale_date')
    search_fields = ('receipt_number', 'customer_name', 'customer_phone')
    readonly_fields = ['subtotal', 'total_amount', 'change_amount']
    inlines = [SaleItemInline]


class SaleReturnItemInline(admin.TabularInline):
    model = SaleReturnItem
    extra = 0


@admin.register(SaleReturn)
class SaleReturnAdmin(admin.ModelAdmin):
    list_display = ('return_number', 'original_sale', 'branch', 'refund_amount', 'return_date')
    list_filter = ('branch', 'return_date')
    search_fields = ('return_number', 'original_sale__receipt_number')
    inlines = [SaleReturnItemInline]
