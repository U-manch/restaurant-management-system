from django.urls import path
from . import views

urlpatterns = [
    path('', views.menu_list, name='menu_list'),
    path('customer/', views.customer_menu, name='customer_menu'),
    path('customer/order/', views.customer_place_order, name='customer_place_order'),
    path('customer/order/<int:order_id>/confirmation/', views.customer_order_confirmation, name='customer_order_confirmation'),
]