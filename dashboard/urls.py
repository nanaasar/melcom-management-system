from django.urls import path
from . import views

urlpatterns = [
    path('overview/', views.dashboard_overview, name='dashboard-overview'),
    path('sales-chart/', views.sales_chart_data, name='sales-chart'),
    path('alerts/', views.inventory_alerts, name='inventory-alerts'),
    path('branch-performance/', views.branch_performance, name='branch-performance'),
]
