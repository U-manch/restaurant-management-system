from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Order, OrderItem
from menu.models import MenuItem
from tables.models import Table
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

def send_order_notification(message):
    """Send real-time notification to all connected clients"""
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        'orders',
        {
            'type': 'order_update',
            'message': message
        }
    )

@login_required
def order_list(request):
    # Get all orders, newest first
    orders = Order.objects.all().order_by('-created_at')
    
    # Filter by status if requested
    status_filter = request.GET.get('status')
    if status_filter:
        orders = orders.filter(status=status_filter)
    
    context = {
        'orders': orders,
        'status_filter': status_filter,
    }
    
    return render(request, 'orders/order_list.html', context)

@login_required
def order_detail(request, pk):
    order = get_object_or_404(Order, pk=pk)
    order_items = order.orderitem_set.all()
    
    context = {
        'order': order,
        'order_items': order_items,
    }
    
    return render(request, 'orders/order_detail.html', context)

@login_required
def create_order(request):
    if request.method == 'POST':
        table_id = request.POST.get('table')
        customer_name = request.POST.get('customer_name', '')
        notes = request.POST.get('notes', '')
        
        table = get_object_or_404(Table, id=table_id)
        
        # Create order
        order = Order.objects.create(
            table=table,
            customer_name=customer_name,
            notes=notes,
            status='pending'
        )
        
        # Add items to order
        menu_items = request.POST.getlist('menu_items')
        quantities = request.POST.getlist('quantities')
        
        for item_id, quantity in zip(menu_items, quantities):
            if quantity and int(quantity) > 0:
                menu_item = MenuItem.objects.get(id=item_id)
                OrderItem.objects.create(
                    order=order,
                    menu_item=menu_item,
                    quantity=int(quantity),
                    price=menu_item.price
                )
        
        # Update table status
        table.status = 'occupied'
        table.save()
        
        messages.success(request, f'Order #{order.id} created successfully!')
        send_order_notification(f'New order #{order.id} for Table {table.number}')
        return redirect('order_detail', pk=order.pk)
    
    
    # GET request - show form
    tables = Table.objects.filter(status='available')
    menu_items = MenuItem.objects.filter(is_available=True)
    
    context = {
        'tables': tables,
        'menu_items': menu_items,
    }
    
    return render(request, 'orders/create_order.html', context)

@login_required
def update_order_status(request, pk):
    order = get_object_or_404(Order, pk=pk)
    
    if request.method == 'POST':
        new_status = request.POST.get('status')
        order.status = new_status
        order.save()
        
        # If delivered, mark table as available
        if new_status == 'delivered':
            order.table.status = 'available'
            order.table.save()
        
        messages.success(request, f'Order #{order.id} status updated to {order.get_status_display()}!')
        
        send_order_notification(f'Order #{order.id} status changed to {order.get_status_display()}')
    
    return redirect('order_detail', pk=pk)