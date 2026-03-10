from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import UserCreationForm, UserChangeForm
from .models import (
    ServiceRequest, UserProfile, TechnicianProfile, 
    TechnicianNotes, Feedback, ServiceCategory
)


class CustomUserCreationForm(UserCreationForm):
    """Extended user creation form"""
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)
    role = forms.ChoiceField(choices=[('customer', 'Customer'), ('technician', 'Technician')])
    phone = forms.CharField(max_length=15, required=False)
    address = forms.CharField(widget=forms.Textarea, required=False)

    class Meta:
        model = User
        fields = ('email', 'first_name', 'last_name', 'password1', 'password2')

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['password1'].help_text = 'At least 8 characters'
        self.fields['password2'].help_text = 'Enter the same password'

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('Email already registered')
        return email


class UserProfileForm(forms.ModelForm):
    """User profile update form"""
    class Meta:
        model = UserProfile
        fields = ['phone', 'address', 'photo']
        widgets = {
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'photo': forms.FileInput(attrs={'class': 'form-control'}),
        }


class TechnicianProfileForm(forms.ModelForm):
    """Technician profile form"""
    specializations = forms.ModelMultipleChoiceField(
        queryset=ServiceCategory.objects.all(),
        widget=forms.CheckboxSelectMultiple,
        required=True
    )

    class Meta:
        model = TechnicianProfile
        fields = ['phone', 'specializations']


class ServiceRequestForm(forms.ModelForm):
    """Service request creation/update form"""
    class Meta:
        model = ServiceRequest
        fields = ['category', 'description', 'address', 'preferred_date', 'preferred_time', 'priority', 'image']
        widgets = {
            'category': forms.Select(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 'placeholder': 'Describe the issue in detail'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'preferred_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'preferred_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'priority': forms.Select(attrs={'class': 'form-control'}),
            'image': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
        }


class ServiceRequestUpdateForm(forms.ModelForm):
    """Update service request (admin/customer)"""
    class Meta:
        model = ServiceRequest
        fields = ['status', 'priority', 'assigned_technician', 'preferred_date', 'preferred_time']
        widgets = {
            'status': forms.Select(attrs={'class': 'form-control'}),
            'priority': forms.Select(attrs={'class': 'form-control'}),
            'assigned_technician': forms.Select(attrs={'class': 'form-control'}),
            'preferred_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'preferred_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
        }


class TechnicianNotesForm(forms.ModelForm):
    """Form for technician to add notes"""
    class Meta:
        model = TechnicianNotes
        fields = ['notes', 'image']
        widgets = {
            'notes': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': 'Add your work notes here...'
            }),
            'image': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
        }


class FeedbackForm(forms.ModelForm):
    """Customer feedback form"""
    class Meta:
        model = Feedback
        fields = ['rating', 'comments', 'would_recommend']
        widgets = {
            'rating': forms.RadioSelect(attrs={'class': 'form-check-input'}),
            'comments': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Share your feedback about the service...'
            }),
            'would_recommend': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
