from django.shortcuts import render
from django.contrib.auth.decorators import login_required


@login_required
def dashboard_home(request):
    """Main dashboard view"""
    return render(request, 'dashboard/home.html', {
        'user': request.user
    })


@login_required
def pos_view(request):
    """POS interface"""
    if not request.user.can_process_sales:
        return render(request, 'dashboard/no_permission.html')
    
    return render(request, 'dashboard/pos.html', {
        'user': request.user
    })


@login_required
def inventory_view(request):
    """Inventory management interface"""
    if not request.user.can_manage_inventory:
        return render(request, 'dashboard/no_permission.html')
    
    return render(request, 'dashboard/inventory.html', {
        'user': request.user
    })


@login_required
def products_view(request):
    """Product catalog view"""
    return render(request, 'dashboard/products.html', {
        'user': request.user
    })


@login_required
def reports_view(request):
    """Reports interface"""
    if not request.user.can_view_reports:
        return render(request, 'dashboard/no_permission.html')
    
    return render(request, 'dashboard/reports.html', {
        'user': request.user
    })


@login_required
def users_view(request):
    """Users management interface"""
    if not request.user.can_manage_users:
        return render(request, 'dashboard/no_permission.html')
    
    return render(request, 'dashboard/users.html', {
        'user': request.user
    })


@login_required
def profile_view(request):
    """User profile view"""
    return render(request, 'dashboard/profile.html', {
        'user': request.user
    })


@login_required
def settings_view(request):
    """User settings view"""
    return render(request, 'dashboard/settings.html', {
        'user': request.user
    })
