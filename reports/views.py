from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Sum, Count, Avg, F, Q
from django.utils import timezone
from datetime import datetime, timedelta
from sales.models import Sale, SaleItem
from inventory.models import Inventory, Product, StockAdjustment
from users.models import User


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def sales_report(request):
    """Comprehensive sales report"""
    start_date = request.query_params.get('start_date')
    end_date = request.query_params.get('end_date')
    branch_id = request.query_params.get('branch')
    cashier_id = request.query_params.get('cashier')
    
    if not start_date or not end_date:
        return Response({'error': 'start_date and end_date are required'}, status=400)
    
    sales_qs = Sale.objects.filter(
        sale_date__date__range=[start_date, end_date],
        is_voided=False
    )
    
    if branch_id:
        sales_qs = sales_qs.filter(branch_id=branch_id)
    if cashier_id:
        sales_qs = sales_qs.filter(cashier_id=cashier_id)
    
    # Summary statistics
    summary = sales_qs.aggregate(
        total_sales=Sum('total_amount'),
        total_transactions=Count('id'),
        average_transaction=Avg('total_amount'),
        total_discount=Sum('discount_amount'),
        total_tax=Sum('tax_amount')
    )
    
    # Sales by payment method
    payment_breakdown = []
    for method in ['CASH', 'CARD', 'MOBILE_MONEY', 'BANK_TRANSFER']:
        method_sales = sales_qs.filter(payment_method=method).aggregate(
            total=Sum('total_amount'),
            count=Count('id')
        )
        payment_breakdown.append({
            'method': method,
            'total': float(method_sales['total'] or 0),
            'count': method_sales['count'] or 0
        })
    
    # Daily breakdown
    daily_sales = []
    start = datetime.strptime(start_date, '%Y-%m-%d').date()
    end = datetime.strptime(end_date, '%Y-%m-%d').date()
    current_date = start
    
    while current_date <= end:
        day_sales = sales_qs.filter(sale_date__date=current_date).aggregate(
            total=Sum('total_amount'),
            count=Count('id')
        )
        daily_sales.append({
            'date': current_date.isoformat(),
            'total': float(day_sales['total'] or 0),
            'transactions': day_sales['count'] or 0
        })
        current_date += timedelta(days=1)
    
    return Response({
        'period': {'start': start_date, 'end': end_date},
        'summary': summary,
        'payment_breakdown': payment_breakdown,
        'daily_breakdown': daily_sales
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def inventory_report(request):
    """Inventory status report"""
    branch_id = request.query_params.get('branch')
    category_id = request.query_params.get('category')
    low_stock_only = request.query_params.get('low_stock_only', 'false').lower() == 'true'
    
    inventory_qs = Inventory.objects.select_related('product', 'branch', 'product__category').all()
    
    if branch_id:
        inventory_qs = inventory_qs.filter(branch_id=branch_id)
    if category_id:
        inventory_qs = inventory_qs.filter(product__category_id=category_id)
    
    items = []
    total_value = 0
    low_stock_count = 0
    
    for inv in inventory_qs:
        if low_stock_only and not inv.is_below_reorder_level:
            continue
        
        item_value = inv.quantity_on_hand * inv.product.cost_price
        total_value += item_value
        
        if inv.is_below_reorder_level:
            low_stock_count += 1
        
        items.append({
            'product_sku': inv.product.sku,
            'product_name': inv.product.name,
            'category': inv.product.category.name,
            'branch': inv.branch.name,
            'quantity_on_hand': inv.quantity_on_hand,
            'quantity_reserved': inv.quantity_reserved,
            'available_quantity': inv.available_quantity,
            'reorder_level': inv.product.reorder_level,
            'is_low_stock': inv.is_below_reorder_level,
            'unit_cost': float(inv.product.cost_price),
            'unit_price': float(inv.product.unit_price),
            'total_value': float(item_value)
        })
    
    return Response({
        'summary': {
            'total_items': len(items),
            'low_stock_items': low_stock_count,
            'total_inventory_value': float(total_value)
        },
        'items': items
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def product_performance(request):
    """Product sales performance report"""
    start_date = request.query_params.get('start_date')
    end_date = request.query_params.get('end_date')
    branch_id = request.query_params.get('branch')
    limit = int(request.query_params.get('limit', 20))
    
    if not start_date or not end_date:
        return Response({'error': 'start_date and end_date are required'}, status=400)
    
    sale_items_qs = SaleItem.objects.filter(
        sale__sale_date__date__range=[start_date, end_date],
        sale__is_voided=False
    )
    
    if branch_id:
        sale_items_qs = sale_items_qs.filter(sale__branch_id=branch_id)
    
    # Top selling products
    top_products = sale_items_qs.values(
        'product__sku',
        'product__name',
        'product__category__name'
    ).annotate(
        total_quantity=Sum('quantity'),
        total_revenue=Sum('line_total'),
        transaction_count=Count('sale', distinct=True)
    ).order_by('-total_quantity')[:limit]
    
    products_data = []
    for p in top_products:
        products_data.append({
            'sku': p['product__sku'],
            'name': p['product__name'],
            'category': p['product__category__name'],
            'quantity_sold': p['total_quantity'],
            'revenue': float(p['total_revenue']),
            'transactions': p['transaction_count']
        })
    
    return Response({
        'period': {'start': start_date, 'end': end_date},
        'top_products': products_data
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def stock_movement_report(request):
    """Stock movement and adjustments report"""
    start_date = request.query_params.get('start_date')
    end_date = request.query_params.get('end_date')
    branch_id = request.query_params.get('branch')
    
    if not start_date or not end_date:
        return Response({'error': 'start_date and end_date are required'}, status=400)
    
    adjustments_qs = StockAdjustment.objects.filter(
        created_at__date__range=[start_date, end_date]
    )
    
    if branch_id:
        adjustments_qs = adjustments_qs.filter(inventory__branch_id=branch_id)
    
    movements = []
    for adj in adjustments_qs:
        movements.append({
            'date': adj.created_at.isoformat(),
            'reference': adj.reference_number,
            'product': adj.inventory.product.name,
            'branch': adj.inventory.branch.name,
            'type': adj.get_adjustment_type_display(),
            'quantity_change': adj.quantity_change,
            'reason': adj.reason,
            'adjusted_by': adj.adjusted_by.get_full_name()
        })
    
    # Summary by adjustment type
    summary = {}
    for adj_type in ['DAMAGE', 'THEFT', 'RECOUNT', 'RETURN', 'EXPIRED', 'OTHER']:
        type_adjustments = adjustments_qs.filter(adjustment_type=adj_type)
        summary[adj_type] = {
            'count': type_adjustments.count(),
            'total_quantity': type_adjustments.aggregate(total=Sum('quantity_change'))['total'] or 0
        }
    
    return Response({
        'period': {'start': start_date, 'end': end_date},
        'summary': summary,
        'movements': movements
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def cashier_performance(request):
    """Cashier performance report"""
    start_date = request.query_params.get('start_date')
    end_date = request.query_params.get('end_date')
    branch_id = request.query_params.get('branch')
    
    if not start_date or not end_date:
        return Response({'error': 'start_date and end_date are required'}, status=400)
    
    sales_qs = Sale.objects.filter(
        sale_date__date__range=[start_date, end_date],
        is_voided=False
    )
    
    if branch_id:
        sales_qs = sales_qs.filter(branch_id=branch_id)
    
    # Performance by cashier
    cashier_stats = sales_qs.values(
        'cashier__id',
        'cashier__username',
        'cashier__first_name',
        'cashier__last_name',
        'branch__name'
    ).annotate(
        total_sales=Sum('total_amount'),
        transaction_count=Count('id'),
        average_transaction=Avg('total_amount')
    ).order_by('-total_sales')
    
    performance_data = []
    for stat in cashier_stats:
        performance_data.append({
            'cashier_id': stat['cashier__id'],
            'cashier_name': f"{stat['cashier__first_name']} {stat['cashier__last_name']}",
            'username': stat['cashier__username'],
            'branch': stat['branch__name'],
            'total_sales': float(stat['total_sales']),
            'transactions': stat['transaction_count'],
            'average_transaction': float(stat['average_transaction'])
        })
    
    return Response({
        'period': {'start': start_date, 'end': end_date},
        'cashiers': performance_data
    })
