from django.db import models
from django.contrib.auth.models import User
from menu.models import MenuItem
from tables.models import Table

class Order(models.Model):
    ORDER_STATUS = (
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('preparing', 'Preparing'),
        ('ready', 'Ready'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    )
    
    table = models.ForeignKey(Table, on_delete=models.SET_NULL, null=True)
    customer_name = models.CharField(max_length=100, blank=True)
    status = models.CharField(max_length=20, choices=ORDER_STATUS, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    notes = models.TextField(blank=True)
    
    def get_total(self):
        return sum(item.get_subtotal() for item in self.orderitem_set.all())
    
    def __str__(self):
        return f"Order #{self.id} - Table {self.table.number} - {self.status}"

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    menu_item = models.ForeignKey(MenuItem, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    
    def get_subtotal(self):
        return self.quantity * self.price
    
    def __str__(self):
        return f"{self.quantity}x {self.menu_item.name}"