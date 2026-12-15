from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Category, MenuItem
from tables.models import Table
from orders.models import Order, OrderItem
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

def send_order_notification(message):
    channel_layer = get_channel_layer()
    async_to_sync(channel_layer.group_send)(
        'orders',
        {
            'type': 'order_update',
            'message': message
        }
    )

@login_required
def menu_list(request):
    categories = Category.objects.filter(is_active=True)
    menu_items = MenuItem.objects.filter(is_available=True).select_related('category')
    
    context = {
        'categories': categories,
        'menu_items': menu_items,
    }
    
    return render(request, 'menu/menu_list.html', context)

def customer_menu(request):
    table_number = request.GET.get('table')
    table = None
    
    if table_number:
        try:
            table = Table.objects.get(number=table_number)
        except Table.DoesNotExist:
            messages.error(request, 'Invalid table number')
    
    categories = Category.objects.filter(is_active=True)
    menu_items = MenuItem.objects.filter(is_available=True).select_related('category')
    
    context = {
        'categories': categories,
        'menu_items': menu_items,
        'table': table,
    }
    
    return render(request, 'menu/customer_menu.html', context)

# NEW: Customer Place Order
def customer_place_order(request):
    if request.method == 'POST':
        table_number = request.POST.get('table_number')
        customer_name = request.POST.get('customer_name', 'Customer')
        notes = request.POST.get('notes', '')
        
        try:
            table = Table.objects.get(number=table_number)
        except Table.DoesNotExist:
            messages.error(request, 'Invalid table number')
            return redirect('customer_menu')
        
        # Create order
        order = Order.objects.create(
            table=table,
            customer_name=customer_name,
            notes=notes,
            status='pending'
        )
        
        # Add items
        item_ids = request.POST.getlist('item_ids[]')
        quantities = request.POST.getlist('quantities[]')
        
        for item_id, quantity in zip(item_ids, quantities):
            if int(quantity) > 0:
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
        
        send_order_notification(f'🔔 New customer order #{order.id} from Table {table.number}')
        return redirect('customer_order_confirmation', order_id=order.id)
    
    return redirect('customer_menu')

# NEW: Order Confirmation
def customer_order_confirmation(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    order_items = order.orderitem_set.all()
    
    context = {
        'order': order,
        'order_items': order_items,
    }
    
    return render(request, 'menu/order_confirmation.html', context)