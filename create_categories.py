#!/usr/bin/env python
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'service_request_tracking_system.settings')
django.setup()

from core.models import ServiceCategory

categories = [
    {
        'name': 'Plumbing',
        'description': 'Repair and maintenance of pipes, fixtures, and water systems',
        'icon': '🚰',
        'assigned_authority': 'Maintenance Department'
    },
    {
        'name': 'Electrical',
        'description': 'Electrical repairs, wiring, and installations',
        'icon': '⚡',
        'assigned_authority': 'Electrical Department'
    },
    {
        'name': 'HVAC',
        'description': 'Heating, ventilation, and air conditioning services',
        'icon': '❄️',
        'assigned_authority': 'Climate Control Department'
    },
    {
        'name': 'Carpentry',
        'description': 'Wood repair, furniture, doors, and fixtures',
        'icon': '🔨',
        'assigned_authority': 'Carpentry Department'
    },
    {
        'name': 'Cleaning',
        'description': 'Building and office cleaning services',
        'icon': '🧹',
        'assigned_authority': 'Cleaning Department'
    },
    {
        'name': 'Pest Control',
        'description': 'Pest control and fumigation services',
        'icon': '🐛',
        'assigned_authority': 'Environmental Health'
    },
    {
        'name': 'Painting',
        'description': 'Interior and exterior painting services',
        'icon': '🎨',
        'assigned_authority': 'Maintenance Department'
    },
    {
        'name': 'IT Support',
        'description': 'Computer and network technical support',
        'icon': '💻',
        'assigned_authority': 'IT Department'
    },
]

created_count = 0
for cat in categories:
    obj, created = ServiceCategory.objects.get_or_create(
        name=cat['name'],
        defaults={
            'description': cat['description'],
            'icon': cat['icon'],
            'assigned_authority': cat['assigned_authority']
        }
    )
    if created:
        created_count += 1
        print(f"✅ Created: {cat['name']}")
    else:
        print(f"ℹ️  Already exists: {cat['name']}")

print(f"\n📊 Total service categories in database: {ServiceCategory.objects.count()}")
