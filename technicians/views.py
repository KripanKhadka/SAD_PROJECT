from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import StatusHistory
from customers.models import ServiceRequest

@login_required
def assigned_requests(request):
    technician = request.user.technicianprofile
    requests = ServiceRequest.objects.filter(assigned_to=technician)
    return render(request, 'technicians/assigned_requests.html', {'requests': requests})

@login_required
def update_status(request, request_id):
    service_request = ServiceRequest.objects.get(id=request_id)
    if request.method == 'POST':
        new_status = request.POST.get('status')
        service_request.status = new_status
        service_request.save()
        StatusHistory.objects.create(service_request=service_request, status=new_status)
        return redirect('technicians:assigned_requests')
    return render(request, 'technicians/update_status.html', {'service_request': service_request})