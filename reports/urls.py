from django.urls import path
from . import views

urlpatterns = [
    path('sales/', views.sales_report, name='sales-report'),
    path('inventory/', views.inventory_report, name='inventory-report'),
    path('product-performance/', views.product_performance, name='product-performance'),
    path('stock-movement/', views.stock_movement_report, name='stock-movement'),
    path('cashier-performance/', views.cashier_performance, name='cashier-performance'),
]
