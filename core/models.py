from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from datetime import datetime


class ServiceCategory(models.Model):
    """Service category for maintenance requests"""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField()
    icon = models.CharField(max_length=50, default='wrench', help_text='Font Awesome icon class')
    assigned_authority = models.CharField(max_length=100, help_text='Department or authority responsible')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        verbose_name_plural = 'Service Categories'

    def __str__(self):
        return self.name


class UserProfile(models.Model):
    """Extended user profile for role management"""
    ROLE_CHOICES = [
        ('customer', 'Customer'),
        ('technician', 'Technician'),
        ('admin', 'Admin'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='customer')
    phone = models.CharField(max_length=15, blank=True)
    address = models.TextField(blank=True)
    photo = models.ImageField(upload_to='profiles/', blank=True, null=True)
    is_verified = models.BooleanField(default=False, help_text='Whether this user has been verified by admin')
    verification_date = models.DateTimeField(blank=True, null=True, help_text='When the user was verified')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['user__first_name']

    def __str__(self):
        return f"{self.user.get_full_name()} ({self.get_role_display()})"


class TechnicianProfile(models.Model):
    """Additional details for technician users"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='technician_profile')
    phone = models.CharField(max_length=15)
    specializations = models.ManyToManyField(ServiceCategory, related_name='technicians')
    rating = models.FloatField(default=0, validators=[MinValueValidator(0), MaxValueValidator(5)])
    total_requests_completed = models.IntegerField(default=0)
    is_available = models.BooleanField(default=True)
    is_certified = models.BooleanField(default=False, help_text='Whether this technician has been certified by admin')
    certification_date = models.DateTimeField(blank=True, null=True, help_text='When the technician was certified')
    certification_number = models.CharField(max_length=50, blank=True, help_text='Official certification number')
    license_number = models.CharField(max_length=50, blank=True, help_text='Professional license number')
    years_experience = models.PositiveIntegerField(default=0, help_text='Years of professional experience')
    certificate = models.FileField(upload_to='certificates/', blank=True, null=True, help_text='Professional certificate file')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-rating']

    def __str__(self):
        return f"{self.user.get_full_name()} - Technician"


class ServiceRequest(models.Model):
    """Main service request model"""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('assigned', 'Assigned'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]

    PRIORITY_CHOICES = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('urgent', 'Urgent'),
    ]

    # Basic Information
    customer = models.ForeignKey(User, on_delete=models.CASCADE, related_name='service_requests')
    category = models.ForeignKey(ServiceCategory, on_delete=models.PROTECT, related_name='requests')
    description = models.TextField()
    
    # Location & Time
    address = models.TextField()
    preferred_date = models.DateField()
    preferred_time = models.TimeField(blank=True, null=True)
    
    # Status & Priority
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='medium')
    
    # Assignment
    assigned_technician = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        blank=True, 
        null=True, 
        related_name='assigned_requests',
        limit_choices_to={'profile__role': 'technician'}
    )
    
    # Media
    image = models.ImageField(upload_to='service_requests/', blank=True, null=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    completed_at = models.DateTimeField(blank=True, null=True)

    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['customer', '-created_at']),
            models.Index(fields=['assigned_technician', 'status']),
            models.Index(fields=['status']),
        ]

    def __str__(self):
        return f"SR-{self.id}: {self.category.name} - {self.get_status_display()}"

    def is_overdue(self):
        """Check if request is overdue"""
        if self.status not in ['completed', 'cancelled'] and self.preferred_date:
            return self.preferred_date < datetime.now().date()
        return False


class StatusHistory(models.Model):
    """Track status changes for service requests"""
    service_request = models.ForeignKey(ServiceRequest, on_delete=models.CASCADE, related_name='status_history')
    old_status = models.CharField(max_length=20, blank=True)
    new_status = models.CharField(max_length=20)
    changed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Status Histories'

    def __str__(self):
        return f"{self.service_request} - {self.old_status} -> {self.new_status}"


class TechnicianNotes(models.Model):
    """Notes added by technician during service"""
    service_request = models.ForeignKey(ServiceRequest, on_delete=models.CASCADE, related_name='technician_notes')
    technician = models.ForeignKey(User, on_delete=models.CASCADE)
    notes = models.TextField()
    image = models.ImageField(upload_to='technician_notes/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = 'Technician Notes'

    def __str__(self):
        return f"Notes for {self.service_request} by {self.technician.get_full_name()}"


class Feedback(models.Model):
    """Customer feedback on completed service"""
    RATING_CHOICES = [(i, f"{i} Stars") for i in range(1, 6)]

    service_request = models.OneToOneField(
        ServiceRequest, 
        on_delete=models.CASCADE, 
        related_name='feedback'
    )
    rating = models.IntegerField(choices=RATING_CHOICES)
    comments = models.TextField(blank=True)
    would_recommend = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Feedback for {self.service_request} - {self.rating} stars"