from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from django.db import models
from .models import (
    Branch, Category, Product, Inventory,
    StockAdjustment, StockTransfer, StockReceipt
)
from .serializers import (
    BranchSerializer, CategorySerializer, ProductSerializer, InventorySerializer,
    StockAdjustmentSerializer, StockTransferSerializer, 
    StockReceiptSerializer, StockReceiptCreateSerializer
)
from users.permissions import IsAdminOrBranchManager, IsInventoryOfficer


class BranchViewSet(viewsets.ModelViewSet):
    queryset = Branch.objects.all()
    serializer_class = BranchSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['is_active']
    search_fields = ['code', 'name', 'location']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAdminOrBranchManager()]
        return [permissions.IsAuthenticated()]


class CategoryViewSet(viewsets.ModelViewSet):
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['is_active', 'parent']
    search_fields = ['name']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsAdminOrBranchManager()]
        return [permissions.IsAuthenticated()]


class ProductViewSet(viewsets.ModelViewSet):
    queryset = Product.objects.select_related('category').prefetch_related(
        models.Prefetch('inventory', queryset=Inventory.objects.select_related('branch'))
    ).all()
    serializer_class = ProductSerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['category', 'is_active']
    search_fields = ['sku', 'barcode', 'name']

    def get_permissions(self):
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsInventoryOfficer()]
        return [permissions.IsAuthenticated()]
    
    def get_serializer_context(self):
        """Add context to serializer"""
        context = super().get_serializer_context()
        if self.action in ['retrieve', 'list']:
            context['include_inventory'] = True
        return context

    @action(detail=False, methods=['get'])
    def search_by_barcode(self, request):
        """Search product by barcode"""
        barcode = request.query_params.get('barcode', '')
        if not barcode:
            return Response({'error': 'Barcode is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            product = Product.objects.get(barcode=barcode, is_active=True)
            serializer = self.get_serializer(product)
            return Response(serializer.data)
        except Product.DoesNotExist:
            return Response({'error': 'Product not found'}, status=status.HTTP_404_NOT_FOUND)


class InventoryViewSet(viewsets.ModelViewSet):
    queryset = Inventory.objects.select_related('product', 'branch').all()
    serializer_class = InventorySerializer
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['branch', 'product']
    search_fields = ['product__name', 'product__sku']

    @action(detail=False, methods=['get'])
    def low_stock(self, request):
        """Get products below reorder level"""
        branch_id = request.query_params.get('branch')
        queryset = self.get_queryset()
        
        if branch_id:
            queryset = queryset.filter(branch_id=branch_id)
        
        low_stock = []
        for inv in queryset:
            if inv.is_below_reorder_level:
                low_stock.append(inv)
        
        serializer = self.get_serializer(low_stock, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def branch_inventory(self, request):
        """Get all inventory for a specific branch"""
        branch_id = request.query_params.get('branch')
        if not branch_id:
            return Response({'error': 'Branch ID is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        queryset = self.get_queryset().filter(branch_id=branch_id)
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


class StockAdjustmentViewSet(viewsets.ModelViewSet):
    queryset = StockAdjustment.objects.all()
    serializer_class = StockAdjustmentSerializer
    permission_classes = [IsInventoryOfficer]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['adjustment_type', 'inventory__branch']

    def perform_create(self, serializer):
        adjustment = serializer.save(adjusted_by=self.request.user)
        
        # Update inventory
        inventory = adjustment.inventory
        inventory.quantity_on_hand += adjustment.quantity_change
        inventory.save()


class StockTransferViewSet(viewsets.ModelViewSet):
    queryset = StockTransfer.objects.all()
    serializer_class = StockTransferSerializer
    permission_classes = [IsInventoryOfficer]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['status', 'from_branch', 'to_branch']

    def perform_create(self, serializer):
        serializer.save(requested_by=self.request.user)

    @action(detail=True, methods=['post'])
    def approve(self, request, pk=None):
        """Approve a stock transfer"""
        transfer = self.get_object()
        
        if transfer.status != StockTransfer.TransferStatus.PENDING:
            return Response({'error': 'Transfer can only be approved if pending'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        # Check source inventory
        try:
            source_inv = Inventory.objects.get(
                product=transfer.product,
                branch=transfer.from_branch
            )
            if source_inv.available_quantity < transfer.quantity:
                return Response({'error': 'Insufficient stock at source branch'}, 
                              status=status.HTTP_400_BAD_REQUEST)
        except Inventory.DoesNotExist:
            return Response({'error': 'Product not found in source branch'}, 
                          status=status.HTTP_404_NOT_FOUND)
        
        # Deduct from source
        source_inv.quantity_on_hand -= transfer.quantity
        source_inv.save()
        
        # Add to destination
        dest_inv, created = Inventory.objects.get_or_create(
            product=transfer.product,
            branch=transfer.to_branch,
            defaults={'quantity_on_hand': 0}
        )
        dest_inv.quantity_on_hand += transfer.quantity
        dest_inv.save()
        
        transfer.status = StockTransfer.TransferStatus.COMPLETED
        transfer.approved_by = request.user
        transfer.approved_date = timezone.now()
        transfer.completed_date = timezone.now()
        transfer.save()
        
        return Response({'status': 'Transfer approved and completed'})

    @action(detail=True, methods=['post'])
    def cancel(self, request, pk=None):
        """Cancel a stock transfer"""
        transfer = self.get_object()
        
        if transfer.status == StockTransfer.TransferStatus.COMPLETED:
            return Response({'error': 'Cannot cancel completed transfer'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        transfer.status = StockTransfer.TransferStatus.CANCELLED
        transfer.save()
        
        return Response({'status': 'Transfer cancelled'})


class StockReceiptViewSet(viewsets.ModelViewSet):
    queryset = StockReceipt.objects.all()
    permission_classes = [IsInventoryOfficer]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['branch']

    def get_serializer_class(self):
        if self.action == 'create':
            return StockReceiptCreateSerializer
        return StockReceiptSerializer
