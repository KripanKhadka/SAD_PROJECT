from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from django.db.models import Q, Count, Avg
from django.utils import timezone
from datetime import timedelta

from .models import (
    ServiceRequest, UserProfile, TechnicianProfile,
    ServiceCategory, StatusHistory, TechnicianNotes, Feedback
)
from .forms import (
    CustomUserCreationForm, UserProfileForm, ServiceRequestForm,
    TechnicianNotesForm, FeedbackForm, ServiceRequestUpdateForm,
    TechnicianProfileForm
)


# ============================================================================
# AUTHENTICATION & REGISTRATION
# ============================================================================

def register(request):
    """User registration for customers and technicians"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            user.username = user.email
            user.save()
            
            role = form.cleaned_data.get('role')
            phone = form.cleaned_data.get('phone')
            address = form.cleaned_data.get('address')
            
            # Create user profile
            profile = UserProfile.objects.create(
                user=user,
                role=role,
                phone=phone,
                address=address
            )
            
            # If technician, create technician profile
            if role == 'technician':
                TechnicianProfile.objects.create(user=user, phone=phone)
            
            messages.success(request, 'Registration successful! Please login.')
            return redirect('login')
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'core/register.html', {'form': form})


def login_view(request):
    """User login view with certificate verification for technicians"""
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        certificate = request.FILES.get('certificate')

        try:
            user = User.objects.get(email=email)
            user = authenticate(request, username=user.username, password=password)
            if user is not None:
                # Check if user is a technician
                if hasattr(user, 'profile') and user.profile.role == 'technician':
                    try:
                        tech_profile = user.technician_profile
                        # If technician is not certified, require certificate upload
                        if not tech_profile.is_certified:
                            if not certificate:
                                messages.error(request, 'As a technician, you must upload your professional certificate for verification.')
                                return render(request, 'core/login.html', {'require_certificate': True, 'email': email})
                            else:
                                # Save the certificate
                                tech_profile.certificate = certificate
                                tech_profile.save()
                                messages.info(request, 'Certificate uploaded successfully. Your account is pending admin verification.')
                                return render(request, 'core/login.html', {'certificate_uploaded': True})
                        else:
                            # Certified technician, proceed with login
                            login(request, user)
                            messages.success(request, f'Welcome back, {user.first_name}!')
                            return redirect('dashboard')
                    except TechnicianProfile.DoesNotExist:
                        messages.error(request, 'Technician profile not found. Please contact admin.')
                        return render(request, 'core/login.html')
                else:
                    # Regular user login
                    login(request, user)
                    messages.success(request, f'Welcome back, {user.first_name}!')
                    return redirect('dashboard')
            else:
                messages.error(request, 'Invalid password')
        except User.DoesNotExist:
            messages.error(request, 'Email not found')

    return render(request, 'core/login.html')


def logout_view(request):
    """User logout view"""
    logout(request)
    messages.success(request, 'Logged out successfully')
    return redirect('login')


# ============================================================================
# DASHBOARD (Role-based)
# ============================================================================

@login_required(login_url='login')
def dashboard(request):
    """Role-based dashboard"""
    try:
        profile = request.user.profile
    except UserProfile.DoesNotExist:
        return redirect('complete-profile')
    
    role = profile.role
    
    if role == 'customer':
        return customer_dashboard(request)
    elif role == 'technician':
        return technician_dashboard(request)
    elif role == 'admin':
        return admin_dashboard(request)
    else:
        return redirect('profile')


def customer_dashboard(request):
    """Customer dashboard"""
    user = request.user
    recent_requests = ServiceRequest.objects.filter(customer=user).order_by('-created_at')[:5]
    
    stats = {
        'total_requests': ServiceRequest.objects.filter(customer=user).count(),
        'pending': ServiceRequest.objects.filter(customer=user, status='pending').count(),
        'in_progress': ServiceRequest.objects.filter(customer=user, status='in_progress').count(),
        'completed': ServiceRequest.objects.filter(customer=user, status='completed').count(),
    }
    
    context = {
        'recent_requests': recent_requests,
        'stats': stats,
        'role': 'customer',
    }
    return render(request, 'core/dashboard/customer_dashboard.html', context)


def technician_dashboard(request):
    """Technician dashboard"""
    user = request.user
    assigned_requests = ServiceRequest.objects.filter(
        assigned_technician=user
    ).exclude(status__in=['completed', 'cancelled'])
    
    stats = {
        'total_assigned': ServiceRequest.objects.filter(assigned_technician=user).count(),
        'pending': assigned_requests.filter(status='assigned').count(),
        'in_progress': assigned_requests.filter(status='in_progress').count(),
        'completed': ServiceRequest.objects.filter(assigned_technician=user, status='completed').count(),
    }
    
    context = {
        'assigned_requests': assigned_requests,
        'stats': stats,
        'role': 'technician',
    }
    return render(request, 'core/dashboard/technician_dashboard.html', context)


def admin_dashboard(request):
    """Admin dashboard with analytics"""
    total_requests = ServiceRequest.objects.count()
    pending_requests = ServiceRequest.objects.filter(status='pending').count()
    total_users = User.objects.count()
    total_technicians = UserProfile.objects.filter(role='technician').count()
    
    # Status distribution
    status_dist = ServiceRequest.objects.values('status').annotate(count=Count('id'))
    
    # Recent requests
    recent_requests = ServiceRequest.objects.order_by('-created_at')[:10]
    
    # Average rating
    avg_rating = Feedback.objects.aggregate(avg=Avg('rating'))['avg'] or 0
    
    context = {
        'total_requests': total_requests,
        'pending_requests': pending_requests,
        'total_users': total_users,
        'total_technicians': total_technicians,
        'status_dist': status_dist,
        'recent_requests': recent_requests,
        'avg_rating': avg_rating,
        'role': 'admin',
    }
    return render(request, 'core/dashboard/admin_dashboard.html', context)


# ============================================================================
# SERVICE REQUEST MANAGEMENT
# ============================================================================

@login_required(login_url='login')
@require_http_methods(["GET", "POST"])
def create_request(request):
    """Create a new service request"""
    if request.method == 'POST':
        form = ServiceRequestForm(request.POST, request.FILES)
        if form.is_valid():
            service_request = form.save(commit=False)
            service_request.customer = request.user
            service_request.save()
            
            # Create initial status history
            StatusHistory.objects.create(
                service_request=service_request,
                new_status='pending',
                changed_by=request.user,
                notes='Service request created'
            )
            
            messages.success(request, 'Service request created successfully!')
            return redirect('request-detail', pk=service_request.id)
    else:
        form = ServiceRequestForm()
    
    return render(request, 'core/request/create_request.html', {'form': form})


@login_required(login_url='login')
def request_detail(request, pk):
    """View service request details"""
    service_request = get_object_or_404(ServiceRequest, pk=pk)
    
    # Check permissions
    user_profile = request.user.profile
    is_customer = service_request.customer == request.user and user_profile.role == 'customer'
    is_technician = service_request.assigned_technician == request.user and user_profile.role == 'technician'
    is_admin = user_profile.role == 'admin'
    
    if not (is_customer or is_technician or is_admin):
        messages.error(request, 'Permission denied')
        return redirect('dashboard')
    
    technician_notes = service_request.technician_notes.all()
    status_history = service_request.status_history.all()
    feedback = getattr(service_request, 'feedback', None)
    
    context = {
        'service_request': service_request,
        'technician_notes': technician_notes,
        'status_history': status_history,
        'feedback': feedback,
        'is_customer': is_customer,
        'is_technician': is_technician,
        'is_admin': is_admin,
    }
    return render(request, 'core/request/request_detail.html', context)


@login_required(login_url='login')
def my_requests(request):
    """List all service requests for customer"""
    user_profile = request.user.profile
    
    if user_profile.role == 'customer':
        requests = ServiceRequest.objects.filter(customer=request.user)
    elif user_profile.role == 'technician':
        requests = ServiceRequest.objects.filter(assigned_technician=request.user)
    else:
        requests = ServiceRequest.objects.all()
    
    # Filters
    status_filter = request.GET.get('status')
    category_filter = request.GET.get('category')
    search = request.GET.get('search')
    
    if status_filter:
        requests = requests.filter(status=status_filter)
    if category_filter:
        requests = requests.filter(category__id=category_filter)
    if search:
        requests = requests.filter(
            Q(description__icontains=search) | 
            Q(address__icontains=search) |
            Q(id__icontains=search)
        )
    
    requests = requests.order_by('-created_at')
    
    categories = ServiceCategory.objects.all()
    
    context = {
        'requests': requests,
        'categories': categories,
        'statuses': ServiceRequest.STATUS_CHOICES,
    }
    return render(request, 'core/request/my_requests.html', context)


@login_required(login_url='login')
@require_http_methods(["POST"])
def update_request_status(request, pk):
    """Update service request status"""
    service_request = get_object_or_404(ServiceRequest, pk=pk)
    user_profile = request.user.profile
    
    # Check permissions
    is_technician = service_request.assigned_technician == request.user
    is_admin = user_profile.role == 'admin'
    
    if not (is_technician or is_admin):
        messages.error(request, 'Permission denied')
        return redirect('request-detail', pk=pk)
    
    new_status = request.POST.get('status')
    notes = request.POST.get('notes', '')
    
    if new_status in dict(ServiceRequest.STATUS_CHOICES):
        old_status = service_request.status
        service_request.status = new_status
        
        if new_status == 'completed':
            service_request.completed_at = timezone.now()
        
        service_request.save()
        
        # Create status history
        StatusHistory.objects.create(
            service_request=service_request,
            old_status=old_status,
            new_status=new_status,
            changed_by=request.user,
            notes=notes
        )
        
        messages.success(request, f'Status updated to {new_status}')
    
    return redirect('request-detail', pk=pk)


# ============================================================================
# TECHNICIAN FUNCTIONALITY
# ============================================================================

@login_required(login_url='login')
@require_http_methods(["GET", "POST"])
def add_technician_notes(request, pk):
    """Add notes by technician"""
    service_request = get_object_or_404(ServiceRequest, pk=pk)
    user_profile = request.user.profile
    
    # Check if user is assigned technician
    if service_request.assigned_technician != request.user or user_profile.role != 'technician':
        messages.error(request, 'Permission denied')
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = TechnicianNotesForm(request.POST, request.FILES)
        if form.is_valid():
            notes = form.save(commit=False)
            notes.service_request = service_request
            notes.technician = request.user
            notes.save()
            messages.success(request, 'Notes added successfully')
            return redirect('request-detail', pk=pk)
    else:
        form = TechnicianNotesForm()
    
    return render(request, 'core/technician/add_notes.html', {
        'form': form,
        'service_request': service_request
    })


@login_required(login_url='login')
def available_requests(request):
    """View available requests for technician assignment"""
    user_profile = request.user.profile
    
    if user_profile.role != 'technician':
        messages.error(request, 'Only technicians can view this page')
        return redirect('dashboard')
    
    # Get technician's specializations
    try:
        tech_profile = request.user.technician_profile
        specializations = tech_profile.specializations.all()
    except TechnicianProfile.DoesNotExist:
        specializations = []
    
    # Get pending/assigned requests in their specialization
    requests = ServiceRequest.objects.filter(
        category__in=specializations,
        status__in=['pending', 'assigned']
    ).order_by('-priority', '-created_at')
    
    context = {
        'requests': requests,
    }
    return render(request, 'core/technician/available_requests.html', context)


# ============================================================================
# FEEDBACK SYSTEM
# ============================================================================

@login_required(login_url='login')
@require_http_methods(["GET", "POST"])
def add_feedback(request, pk):
    """Add feedback for completed request"""
    service_request = get_object_or_404(ServiceRequest, pk=pk)
    
    # Check if user is customer and request is completed
    if service_request.customer != request.user:
        messages.error(request, 'Permission denied')
        return redirect('dashboard')
    
    if service_request.status != 'completed':
        messages.error(request, 'Can only add feedback for completed requests')
        return redirect('request-detail', pk=pk)
    
    # Check if feedback already exists
    if hasattr(service_request, 'feedback'):
        messages.info(request, 'Feedback already added for this request')
        return redirect('request-detail', pk=pk)
    
    if request.method == 'POST':
        form = FeedbackForm(request.POST)
        if form.is_valid():
            feedback = form.save(commit=False)
            feedback.service_request = service_request
            feedback.save()
            
            # Update technician rating if assigned
            if service_request.assigned_technician:
                update_technician_rating(service_request.assigned_technician)
            
            messages.success(request, 'Thank you for your feedback!')
            return redirect('request-detail', pk=pk)
    else:
        form = FeedbackForm()
    
    return render(request, 'core/feedback/add_feedback.html', {
        'form': form,
        'service_request': service_request
    })


def update_technician_rating(user):
    """Update technician's rating based on feedback"""
    try:
        tech_profile = user.technician_profile
        feedbacks = Feedback.objects.filter(service_request__assigned_technician=user)
        
        if feedbacks.exists():
            avg_rating = feedbacks.aggregate(avg=Avg('rating'))['avg']
            tech_profile.rating = avg_rating
            tech_profile.save()
    except TechnicianProfile.DoesNotExist:
        pass


# ============================================================================
# USER PROFILE MANAGEMENT
# ============================================================================

@login_required(login_url='login')
def profile(request):
    """View user profile"""
    try:
        profile = request.user.profile
    except UserProfile.DoesNotExist:
        return redirect('complete-profile')
    
    context = {
        'profile': profile,
    }
    return render(request, 'core/profile/profile.html', context)


@login_required(login_url='login')
@require_http_methods(["GET", "POST"])
def edit_profile(request):
    """Edit user profile"""
    try:
        profile = request.user.profile
    except UserProfile.DoesNotExist:
        return redirect('complete-profile')
    
    if request.method == 'POST':
        user_form = CustomUserCreationForm(request.POST, instance=request.user)
        profile_form = UserProfileForm(request.POST, request.FILES, instance=profile)
        
        if profile_form.is_valid():
            profile_form.save()
            messages.success(request, 'Profile updated successfully')
            return redirect('profile')
    else:
        profile_form = UserProfileForm(instance=profile)
    
    return render(request, 'core/profile/edit_profile.html', {
        'profile_form': profile_form,
    })


@login_required(login_url='login')
@require_http_methods(["GET", "POST"])
def complete_profile(request):
    """Complete user profile after registration"""
    try:
        profile = request.user.profile
        return redirect('dashboard')
    except UserProfile.DoesNotExist:
        pass
    
    if request.method == 'POST':
        role = request.POST.get('role', 'customer')
        phone = request.POST.get('phone', '')
        address = request.POST.get('address', '')
        
        profile = UserProfile.objects.create(
            user=request.user,
            role=role,
            phone=phone,
            address=address
        )
        
        if role == 'technician':
            TechnicianProfile.objects.create(user=request.user, phone=phone)
        
        messages.success(request, 'Profile completed successfully')
        return redirect('dashboard')
    
    return render(request, 'core/profile/complete_profile.html')


# ============================================================================
# ADMIN VIEWS
# ============================================================================

@login_required(login_url='login')
def manage_users(request):
    """Admin: manage users"""
    if request.user.profile.role != 'admin':
        messages.error(request, 'Access denied')
        return redirect('dashboard')
    
    users = UserProfile.objects.all()
    
    role_filter = request.GET.get('role')
    if role_filter:
        users = users.filter(role=role_filter)
    
    context = {
        'users': users,
        'roles': UserProfile.ROLE_CHOICES,
    }
    return render(request, 'core/admin/manage_users.html', context)


@login_required(login_url='login')
def manage_categories(request):
    """Admin: manage service categories"""
    if request.user.profile.role != 'admin':
        messages.error(request, 'Access denied')
        return redirect('dashboard')
    
    categories = ServiceCategory.objects.annotate(request_count=Count('requests'))
    
    context = {
        'categories': categories,
    }
    return render(request, 'core/admin/manage_categories.html', context)


# ============================================================================
# HOME & INDEX PAGES
# ============================================================================

def home(request):
    """Home page"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    total_requests = ServiceRequest.objects.count()
    completed_requests = ServiceRequest.objects.filter(status='completed').count()
    avg_rating = Feedback.objects.aggregate(avg=Avg('rating'))['avg'] or 0
    total_categories = ServiceCategory.objects.count()
    
    context = {
        'total_requests': total_requests,
        'completed_requests': completed_requests,
        'avg_rating': avg_rating,
        'total_categories': total_categories,
    }
    return render(request, 'core/home.html', context)


def about(request):
    """About page"""
    return render(request, 'core/about.html')
