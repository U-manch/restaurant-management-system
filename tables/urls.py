from django.urls import path
from . import views

urlpatterns = [
    path('', views.table_list, name='table_list'),
    path('<int:pk>/generate-qr/', views.generate_qr_code, name='generate_qr_code'),
    path('<int:pk>/update-status/', views.update_table_status, name='update_table_status'),
]