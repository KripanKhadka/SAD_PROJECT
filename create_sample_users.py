#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'service_request_tracking_system.settings')
django.setup()

from django.contrib.auth.models import User
from core.models import UserProfile, TechnicianProfile, ServiceCategory

# Create sample users
users_data = [
    {
        'email': 'john.customer@example.com',
        'first_name': 'John',
        'last_name': 'Customer',
        'role': 'customer',
        'phone': '555-1001',
        'address': '123 Main Street'
    },
    {
        'email': 'jane.customer@example.com',
        'first_name': 'Jane',
        'last_name': 'Customer',
        'role': 'customer',
        'phone': '555-1002',
        'address': '456 Oak Avenue'
    },
    {
        'email': 'mike.plumber@example.com',
        'first_name': 'Mike',
        'last_name': 'Plumber',
        'role': 'technician',
        'phone': '555-2001',
        'address': '789 Tech Road'
    },
    {
        'email': 'sarah.electrician@example.com',
        'first_name': 'Sarah',
        'last_name': 'Electrician',
        'role': 'technician',
        'phone': '555-2002',
        'address': '321 Power Lane'
    },
    {
        'email': 'bob.hvac@example.com',
        'first_name': 'Bob',
        'last_name': 'HVAC',
        'role': 'technician',
        'phone': '555-2003',
        'address': '654 Cool Street'
    },
]

created_count = 0
for user_data in users_data:
    email = user_data['email']
    try:
        user = User.objects.get(email=email)
        print(f"ℹ️  Already exists: {email}")
    except User.DoesNotExist:
        user = User.objects.create_user(
            username=email,
            email=email,
            first_name=user_data['first_name'],
            last_name=user_data['last_name'],
            password='password123'
        )
        
        # Create user profile
        profile = UserProfile.objects.create(
            user=user,
            role=user_data['role'],
            phone=user_data['phone'],
            address=user_data['address']
        )
        
        # If technician, create technician profile
        if user_data['role'] == 'technician':
            tech_profile = TechnicianProfile.objects.create(
                user=user,
                phone=user_data['phone']
            )
            # Assign some specializations
            if 'plumber' in email.lower():
                tech_profile.specializations.add(ServiceCategory.objects.get(name='Plumbing'))
            elif 'electrician' in email.lower():
                tech_profile.specializations.add(ServiceCategory.objects.get(name='Electrical'))
            elif 'hvac' in email.lower():
                tech_profile.specializations.add(ServiceCategory.objects.get(name='HVAC'))
        
        created_count += 1
        print(f"✅ Created: {user_data['first_name']} {user_data['last_name']} ({user_data['role']})")

print(f"\n📊 Total users in database: {User.objects.count()}")
print("\n🔑 Sample Login Credentials:")
print("   Customer: john.customer@example.com / password123")
print("   Technician: mike.plumber@example.com / password123")
print("   Admin: admin@localhost.local / admin123")
