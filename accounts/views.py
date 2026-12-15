from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from datetime import datetime, timedelta
from orders.models import Order
from tables.models import Table

@login_required
def dashboard(request):
    # Get today's start and end
    now = timezone.now()
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    today_end = now.replace(hour=23, minute=59, second=59, microsecond=999999)
    
    # Get statistics for all orders (not just today)
    total_orders = Order.objects.all().count()
    active_orders = Order.objects.exclude(status__in=['delivered', 'cancelled']).count()
    available_tables = Table.objects.filter(status='available').count()
    
    # Calculate total revenue from delivered orders
    delivered_orders = Order.objects.filter(status='delivered')
    total_revenue = sum(order.get_total() for order in delivered_orders)
    
    # Recent orders (last 10)
    recent_orders = Order.objects.all().order_by('-created_at')[:10]
    
    context = {
        'total_orders': total_orders,
        'active_orders': active_orders,
        'available_tables': available_tables,
        'total_revenue': total_revenue,
        'recent_orders': recent_orders,
    }
    
    return render(request, 'accounts/dashboard.html', context)

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            messages.success(request, f'Welcome back, {user.username}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password')
    return render(request, 'accounts/login.html')

def logout_view(request):
    logout(request)
    messages.success(request, 'Logged out successfully!')
    return redirect('login')

def register_view(request):
    return render(request, 'accounts/register.html')