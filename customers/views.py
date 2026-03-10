from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import ServiceRequest
from .forms import ServiceRequestForm

@login_required
def create_service_request(request):
    if request.method == 'POST':
        form = ServiceRequestForm(request.POST)
        if form.is_valid():
            service_request = form.save(commit=False)
            service_request.customer = request.user
            service_request.save()
            return redirect('service_request_list')
    else:
        form = ServiceRequestForm()
    return render(request, 'customers/create_service_request.html', {'form': form})

@login_required
def service_request_list(request):
    service_requests = ServiceRequest.objects.filter(customer=request.user)
    return render(request, 'customers/service_request_list.html', {'service_requests': service_requests})

@login_required
def service_request_detail(request, pk):
    service_request = ServiceRequest.objects.get(pk=pk, customer=request.user)
    return render(request, 'customers/service_request_detail.html', {'service_request': service_request})