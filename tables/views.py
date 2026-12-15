from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Table
import qrcode
from io import BytesIO
from django.core.files import File

@login_required
def table_list(request):
    tables = Table.objects.all().order_by('number')
    
    context = {
        'tables': tables,
    }
    
    return render(request, 'tables/table_list.html', context)

@login_required
def generate_qr_code(request, pk):
    table = get_object_or_404(Table, pk=pk)
    
    # Generate QR code URL
    qr_data = f"{request.scheme}://{request.get_host()}/menu/customer/?table={table.number}"
    
    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(qr_data)
    qr.make(fit=True)
    
    img = qr.make_image(fill_color="black", back_color="white")
    
    # Save to file
    buffer = BytesIO()
    img.save(buffer, format='PNG')
    file_name = f'table_{table.number}_qr.png'
    table.qr_code.save(file_name, File(buffer), save=True)
    
    messages.success(request, f'QR Code generated for Table {table.number}!')
    return redirect('table_list')

@login_required
def update_table_status(request, pk):
    table = get_object_or_404(Table, pk=pk)
    
    if request.method == 'POST':
        new_status = request.POST.get('status')
        table.status = new_status
        table.save()
        messages.success(request, f'Table {table.number} status updated to {table.get_status_display()}!')
    
    return redirect('table_list')