from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import TechnicianProfile

admin.site.register(TechnicianProfile, UserAdmin)