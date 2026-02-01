from django.urls import path
from . import views_frontend

urlpatterns = [
    path('', views_frontend.dashboard_home, name='dashboard-home'),
    path('pos/', views_frontend.pos_view, name='pos'),
    path('inventory/', views_frontend.inventory_view, name='inventory'),
    path('products/', views_frontend.products_view, name='products'),
    path('reports/', views_frontend.reports_view, name='reports'),
    path('users/', views_frontend.users_view, name='users'),
    path('profile/', views_frontend.profile_view, name='profile'),
    path('settings/', views_frontend.settings_view, name='settings'),
]
