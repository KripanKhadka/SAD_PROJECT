from django.contrib import admin
from django.utils.html import format_html
from .models import (
    ServiceCategory, UserProfile, TechnicianProfile, 
    ServiceRequest, StatusHistory, TechnicianNotes, Feedback
)


@admin.register(ServiceCategory)
class ServiceCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'assigned_authority', 'updated_at']
    search_fields = ['name', 'assigned_authority']
    list_filter = ['created_at']
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'description', 'icon', 'assigned_authority')
        }),
    )


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['get_full_name', 'role', 'phone', 'is_verified', 'verification_date', 'created_at']
    list_filter = ['role', 'is_verified', 'created_at']
    search_fields = ['user__first_name', 'user__last_name', 'user__email']
    actions = ['verify_users', 'unverify_users']
    fieldsets = (
        ('User Information', {
            'fields': ('user', 'role')
        }),
        ('Contact Information', {
            'fields': ('phone', 'address')
        }),
        ('Verification', {
            'fields': ('is_verified', 'verification_date')
        }),
        ('Media', {
            'fields': ('photo',)
        }),
    )
    readonly_fields = ['created_at', 'updated_at']

    def get_full_name(self, obj):
        return obj.user.get_full_name() or obj.user.username
    get_full_name.short_description = 'Name'

    def verify_users(self, request, queryset):
        from django.utils import timezone
        updated = queryset.update(is_verified=True, verification_date=timezone.now())
        self.message_user(request, f'{updated} user(s) have been verified.')
    verify_users.short_description = 'Mark selected users as verified'

    def unverify_users(self, request, queryset):
        updated = queryset.update(is_verified=False, verification_date=None)
        self.message_user(request, f'{updated} user(s) have been unverified.')
    unverify_users.short_description = 'Remove verification from selected users'


@admin.register(TechnicianProfile)
class TechnicianProfileAdmin(admin.ModelAdmin):
    list_display = ['get_full_name', 'get_rating_display', 'total_requests_completed', 'is_available', 'is_certified', 'certification_date', 'certificate_status']
    list_filter = ['is_available', 'is_certified', 'rating', 'created_at']
    search_fields = ['user__first_name', 'user__last_name', 'phone', 'certification_number', 'license_number']
    filter_horizontal = ['specializations']
    actions = ['certify_technicians', 'uncertify_technicians']
    fieldsets = (
        ('Basic Information', {
            'fields': ('user', 'phone')
        }),
        ('Certification', {
            'fields': ('is_certified', 'certification_date', 'certification_number', 'license_number', 'years_experience', 'certificate')
        }),
        ('Performance', {
            'fields': ('rating', 'total_requests_completed', 'is_available')
        }),
        ('Specializations', {
            'fields': ('specializations',)
        }),
    )
    readonly_fields = ['created_at']

    def get_full_name(self, obj):
        return obj.user.get_full_name() or obj.user.username
    get_full_name.short_description = 'Name'

    def get_rating_display(self, obj):
        color = 'green' if obj.rating >= 4 else 'orange' if obj.rating >= 3 else 'red'
        rating_text = f'★ {obj.rating:.1f}'
        return format_html(
            '<span style="color: {}; font-weight: bold;">{}</span>',
            color, rating_text
        )
    get_rating_display.short_description = 'Rating'

    def certificate_status(self, obj):
        if obj.certificate:
            return format_html(
                '<a href="{}" target="_blank" class="btn btn-sm btn-outline-primary"><i class="fas fa-download"></i> View Certificate</a>',
                obj.certificate.url
            )
        return format_html('<span class="text-muted">No certificate</span>')
    certificate_status.short_description = 'Certificate'

    def certify_technicians(self, request, queryset):
        from django.utils import timezone
        updated = queryset.update(is_certified=True, certification_date=timezone.now())
        self.message_user(request, f'{updated} technician(s) have been certified.')
    certify_technicians.short_description = 'Mark selected technicians as certified'

    def uncertify_technicians(self, request, queryset):
        updated = queryset.update(is_certified=False, certification_date=None)
        self.message_user(request, f'{updated} technician(s) have been uncertified.')
    uncertify_technicians.short_description = 'Remove certification from selected technicians'


class StatusHistoryInline(admin.TabularInline):
    model = StatusHistory
    extra = 0
    readonly_fields = ['old_status', 'new_status', 'changed_by', 'created_at']
    fields = ['old_status', 'new_status', 'changed_by', 'notes', 'created_at']


class TechnicianNotesInline(admin.TabularInline):
    model = TechnicianNotes
    extra = 0
    readonly_fields = ['technician', 'created_at']


@admin.register(ServiceRequest)
class ServiceRequestAdmin(admin.ModelAdmin):
    list_display = ['id_display', 'customer_name', 'category', 'status_badge', 'priority', 'assigned_technician_name', 'created_at']
    list_filter = ['status', 'priority', 'category', 'created_at']
    search_fields = ['customer__first_name', 'customer__last_name', 'description', 'address']
    readonly_fields = ['created_at', 'updated_at', 'completed_at']
    inlines = [StatusHistoryInline, TechnicianNotesInline]
    date_hierarchy = 'created_at'
    
    fieldsets = (
        ('Customer Information', {
            'fields': ('customer', 'address')
        }),
        ('Service Details', {
            'fields': ('category', 'description', 'image')
        }),
        ('Scheduling', {
            'fields': ('preferred_date', 'preferred_time')
        }),
        ('Status & Assignment', {
            'fields': ('status', 'priority', 'assigned_technician')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'completed_at'),
            'classes': ('collapse',)
        }),
    )

    def id_display(self, obj):
        return f"SR-{obj.id}"
    id_display.short_description = 'ID'

    def customer_name(self, obj):
        return obj.customer.get_full_name() or obj.customer.username
    customer_name.short_description = 'Customer'

    def assigned_technician_name(self, obj):
        return obj.assigned_technician.get_full_name() if obj.assigned_technician else '—'
    assigned_technician_name.short_description = 'Technician'

    def status_badge(self, obj):
        colors = {
            'pending': '#FF9800',
            'assigned': '#2196F3',
            'in_progress': '#03A9F4',
            'completed': '#4CAF50',
            'cancelled': '#F44336',
        }
        color = colors.get(obj.status, '#9E9E9E')
        return format_html(
            '<span style="background-color: {}; color: white; padding: 3px 8px; border-radius: 3px; font-weight: bold;">{}</span>',
            color, obj.get_status_display()
        )
    status_badge.short_description = 'Status'


@admin.register(StatusHistory)
class StatusHistoryAdmin(admin.ModelAdmin):
    list_display = ['service_request', 'old_status', 'new_status', 'changed_by', 'created_at']
    list_filter = ['new_status', 'created_at']
    search_fields = ['service_request__id', 'changed_by__first_name']
    readonly_fields = ['created_at']
    date_hierarchy = 'created_at'


@admin.register(TechnicianNotes)
class TechnicianNotesAdmin(admin.ModelAdmin):
    list_display = ['service_request', 'technician_name', 'created_at']
    list_filter = ['created_at']
    search_fields = ['service_request__id', 'technician__first_name']
    readonly_fields = ['created_at']

    def technician_name(self, obj):
        return obj.technician.get_full_name()
    technician_name.short_description = 'Technician'


@admin.register(Feedback)
class FeedbackAdmin(admin.ModelAdmin):
    list_display = ['service_request', 'rating_display', 'would_recommend', 'created_at']
    list_filter = ['rating', 'would_recommend', 'created_at']
    search_fields = ['service_request__id', 'comments']
    readonly_fields = ['created_at', 'service_request']

    def rating_display(self, obj):
        return '★' * obj.rating + '☆' * (5 - obj.rating)
    rating_display.short_description = 'Rating'