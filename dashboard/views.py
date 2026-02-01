from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Sum, Count, Avg, F
from django.utils import timezone
from datetime import timedelta
from sales.models import Sale, SaleItem
from inventory.models import Inventory, Product
from users.models import User


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def dashboard_overview(request):
    """Main dashboard with key metrics"""
    branch_id = request.query_params.get('branch')
    
    # Today's date
    today = timezone.now().date()
    yesterday = today - timedelta(days=1)
    week_ago = today - timedelta(days=7)
    month_ago = today - timedelta(days=30)
    
    # Base querysets
    sales_qs = Sale.objects.filter(is_voided=False)
    inventory_qs = Inventory.objects.all()
    
    if branch_id:
        sales_qs = sales_qs.filter(branch_id=branch_id)
        inventory_qs = inventory_qs.filter(branch_id=branch_id)
    
    # Today's sales
    today_sales = sales_qs.filter(sale_date__date=today).aggregate(
        total=Sum('total_amount'),
        count=Count('id')
    )
    
    # Yesterday's sales
    yesterday_sales = sales_qs.filter(sale_date__date=yesterday).aggregate(
        total=Sum('total_amount')
    )
    
    # Week sales
    week_sales = sales_qs.filter(sale_date__date__gte=week_ago).aggregate(
        total=Sum('total_amount'),
        count=Count('id')
    )
    
    # Month sales
    month_sales = sales_qs.filter(sale_date__date__gte=month_ago).aggregate(
        total=Sum('total_amount'),
        count=Count('id'),
        avg=Avg('total_amount')
    )
    
    # Low stock items
    low_stock_count = sum(1 for inv in inventory_qs if inv.is_below_reorder_level)
    
    # Top selling products (this month)
    top_products = SaleItem.objects.filter(
        sale__sale_date__date__gte=month_ago,
        sale__is_voided=False
    )
    if branch_id:
        top_products = top_products.filter(sale__branch_id=branch_id)
    
    top_products = top_products.values('product__name').annotate(
        total_quantity=Sum('quantity'),
        total_revenue=Sum('line_total')
    ).order_by('-total_quantity')[:5]
    
    # Total inventory value
    total_inventory_value = inventory_qs.aggregate(
        value=Sum(F('quantity_on_hand') * F('product__cost_price'))
    )['value'] or 0
    
    return Response({
        'today': {
            'sales': today_sales['total'] or 0,
            'transactions': today_sales['count'] or 0,
            'vs_yesterday': (
                ((today_sales['total'] or 0) - (yesterday_sales['total'] or 0)) / 
                (yesterday_sales['total'] or 1) * 100
            )
        },
        'week': {
            'sales': week_sales['total'] or 0,
            'transactions': week_sales['count'] or 0
        },
        'month': {
            'sales': month_sales['total'] or 0,
            'transactions': month_sales['count'] or 0,
            'average_transaction': month_sales['avg'] or 0
        },
        'inventory': {
            'low_stock_items': low_stock_count,
            'total_value': float(total_inventory_value)
        },
        'top_products': list(top_products)
    })


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def sales_chart_data(request):
    """Data for sales charts"""
    branch_id = request.query_params.get('branch')
    days = int(request.query_params.get('days', 7))
    
    sales_qs = Sale.objects.filter(is_voided=False)
    if branch_id:
        sales_qs = sales_qs.filter(branch_id=branch_id)
    
    # Daily sales for the past N days
    data = []
    for i in range(days):
        date = timezone.now().date() - timedelta(days=days - i - 1)
        day_sales = sales_qs.filter(sale_date__date=date).aggregate(
            total=Sum('total_amount'),
            count=Count('id')
        )
        data.append({
            'date': date.isoformat(),
            'sales': float(day_sales['total'] or 0),
            'transactions': day_sales['count'] or 0
        })
    
    return Response(data)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def inventory_alerts(request):
    """Get inventory alerts"""
    branch_id = request.query_params.get('branch')
    
    inventory_qs = Inventory.objects.select_related('product', 'branch').all()
    if branch_id:
        inventory_qs = inventory_qs.filter(branch_id=branch_id)
    
    alerts = []
    for inv in inventory_qs:
        if inv.is_below_reorder_level:
            alerts.append({
                'id': inv.id,
                'product': inv.product.name,
                'sku': inv.product.sku,
                'branch': inv.branch.name,
                'current_stock': inv.quantity_on_hand,
                'reorder_level': inv.product.reorder_level,
                'severity': 'critical' if inv.quantity_on_hand < inv.product.reorder_level / 2 else 'warning'
            })
    
    return Response(alerts)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def branch_performance(request):
    """Compare performance across branches"""
    period = request.query_params.get('period', 'month')  # day, week, month
    
    if period == 'day':
        start_date = timezone.now().date()
    elif period == 'week':
        start_date = timezone.now().date() - timedelta(days=7)
    else:  # month
        start_date = timezone.now().date() - timedelta(days=30)
    
    from inventory.models import Branch
    branches = Branch.objects.filter(is_active=True)
    
    performance = []
    for branch in branches:
        branch_sales = Sale.objects.filter(
            branch=branch,
            sale_date__date__gte=start_date,
            is_voided=False
        ).aggregate(
            total=Sum('total_amount'),
            count=Count('id')
        )
        
        performance.append({
            'branch_id': branch.id,
            'branch_name': branch.name,
            'branch_code': branch.code,
            'total_sales': float(branch_sales['total'] or 0),
            'transactions': branch_sales['count'] or 0
        })
    
    # Sort by total sales
    performance.sort(key=lambda x: x['total_sales'], reverse=True)
    
    return Response(performance)
