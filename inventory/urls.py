from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    BranchViewSet, CategoryViewSet, ProductViewSet, InventoryViewSet,
    StockAdjustmentViewSet, StockTransferViewSet, StockReceiptViewSet
)

router = DefaultRouter()
router.register(r'branches', BranchViewSet, basename='branch')
router.register(r'categories', CategoryViewSet, basename='category')
router.register(r'products', ProductViewSet, basename='product')
router.register(r'inventory', InventoryViewSet, basename='inventory')
router.register(r'adjustments', StockAdjustmentViewSet, basename='adjustment')
router.register(r'transfers', StockTransferViewSet, basename='transfer')
router.register(r'receipts', StockReceiptViewSet, basename='receipt')

urlpatterns = [
    path('', include(router.urls)),
]
