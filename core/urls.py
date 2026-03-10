from django.urls import path
from . import views

urlpatterns = [
    # Authentication
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Dashboard & Home
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # Service Requests
    path('request/create/', views.create_request, name='create-request'),
    path('request/<int:pk>/', views.request_detail, name='request-detail'),
    path('request/<int:pk>/status/', views.update_request_status, name='update-request-status'),
    path('my-requests/', views.my_requests, name='my-requests'),
    
    # Technician Views
    path('available-requests/', views.available_requests, name='available-requests'),
    path('request/<int:pk>/notes/', views.add_technician_notes, name='add-notes'),
    
    # Feedback
    path('request/<int:pk>/feedback/', views.add_feedback, name='add-feedback'),
    
    # Profile Management
    path('profile/', views.profile, name='profile'),
    path('profile/edit/', views.edit_profile, name='edit-profile'),
    path('profile/complete/', views.complete_profile, name='complete-profile'),
    
    # Admin Views
    path('admin/users/', views.manage_users, name='manage-users'),
    path('admin/categories/', views.manage_categories, name='manage-categories'),
]
