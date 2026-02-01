from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from django.db.models import Sum, Count, Q
from datetime import datetime, timedelta
from .models import Sale, SaleReturn
from .serializers import (
    SaleSerializer, SaleCreateSerializer, 
    SaleReturnSerializer, SaleReturnCreateSerializer
)
from users.permissions import IsCashier, IsAdminOrBranchManager


class SaleViewSet(viewsets.ModelViewSet):
    queryset = Sale.objects.select_related('branch', 'cashier').prefetch_related('items__product').all()
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['branch', 'cashier', 'payment_method', 'is_voided']

    def get_permissions(self):
        if self.action in ['create']:
            return [IsCashier()]
        elif self.action in ['void']:
            return [IsAdminOrBranchManager()]
        return [permissions.IsAuthenticated()]

    def get_serializer_class(self):
        if self.action == 'create':
            return SaleCreateSerializer
        return SaleSerializer

    def get_queryset(self):
        queryset = super().get_queryset()
        
        # Filter by date range
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')
        
        if start_date:
            queryset = queryset.filter(sale_date__gte=start_date)
        if end_date:
            queryset = queryset.filter(sale_date__lte=end_date)
        
        return queryset

    @action(detail=True, methods=['post'])
    def void(self, request, pk=None):
        """Void a sale transaction"""
        sale = self.get_object()
        
        if sale.is_voided:
            return Response({'error': 'Sale is already voided'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        reason = request.data.get('reason', '')
        if not reason:
            return Response({'error': 'Void reason is required'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        # Restore inventory
        for item in sale.items.all():
            from inventory.models import Inventory
            inventory = Inventory.objects.get(
                product=item.product,
                branch=sale.branch
            )
            inventory.quantity_on_hand += item.quantity
            inventory.save()
        
        # Mark as voided
        sale.is_voided = True
        sale.voided_by = request.user
        sale.voided_reason = reason
        sale.voided_at = timezone.now()
        sale.save()
        
        return Response({'status': 'Sale voided successfully'})

    @action(detail=False, methods=['get'])
    def daily_summary(self, request):
        """Get daily sales summary"""
        branch_id = request.query_params.get('branch')
        date_str = request.query_params.get('date', timezone.now().date().isoformat())
        
        try:
            target_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            return Response({'error': 'Invalid date format. Use YYYY-MM-DD'}, 
                          status=status.HTTP_400_BAD_REQUEST)
        
        queryset = Sale.objects.filter(
            sale_date__date=target_date,
            is_voided=False
        )
        
        if branch_id:
            queryset = queryset.filter(branch_id=branch_id)
        
        summary = queryset.aggregate(
            total_sales=Sum('total_amount'),
            total_transactions=Count('id'),
            cash_sales=Sum('total_amount', filter=models.Q(payment_method='CASH')),
            card_sales=Sum('total_amount', filter=models.Q(payment_method='CARD')),
            mobile_money_sales=Sum('total_amount', filter=models.Q(payment_method='MOBILE_MONEY'))
        )
        
        return Response({
            'date': date_str,
            'branch_id': branch_id,
            'summary': summary
        })

    @action(detail=False, methods=['get'])
    def cashier_summary(self, request):
        """Get sales summary by cashier"""
        cashier_id = request.query_params.get('cashier')
        start_date = request.query_params.get('start_date', timezone.now().date().isoformat())
        
        queryset = Sale.objects.filter(
            sale_date__date=start_date,
            is_voided=False
        )
        
        if cashier_id:
            queryset = queryset.filter(cashier_id=cashier_id)
        
        summary = queryset.aggregate(
            total_sales=Sum('total_amount'),
            total_transactions=Count('id')
        )
        
        return Response(summary)


class SaleReturnViewSet(viewsets.ModelViewSet):
    queryset = SaleReturn.objects.all()
    permission_classes = [IsCashier]
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['branch', 'original_sale']

    def get_serializer_class(self):
        if self.action == 'create':
            return SaleReturnCreateSerializer
        return SaleReturnSerializer
