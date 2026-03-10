from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils import timezone
from core.models import UserProfile, TechnicianProfile, ServiceCategory


class Command(BaseCommand):
    help = 'Create sample verified users and certified technicians for testing'

    def handle(self, *args, **options):
        # Create sample verified customers
        customers_data = [
            {
                'username': 'john_verified',
                'first_name': 'John',
                'last_name': 'Smith',
                'email': 'john.verified@example.com',
                'phone': '+1-555-0101',
                'address': '123 Main St, New York, NY 10001'
            },
            {
                'username': 'sarah_verified',
                'first_name': 'Sarah',
                'last_name': 'Johnson',
                'email': 'sarah.verified@example.com',
                'phone': '+1-555-0102',
                'address': '456 Oak Ave, Los Angeles, CA 90210'
            }
        ]

        for customer_data in customers_data:
            user, created = User.objects.get_or_create(
                username=customer_data['username'],
                defaults={
                    'first_name': customer_data['first_name'],
                    'last_name': customer_data['last_name'],
                    'email': customer_data['email']
                }
            )

            if created:
                user.set_password('password123')
                user.save()

            profile, profile_created = UserProfile.objects.get_or_create(
                user=user,
                defaults={
                    'role': 'customer',
                    'phone': customer_data['phone'],
                    'address': customer_data['address'],
                    'is_verified': True,
                    'verification_date': timezone.now()
                }
            )

            if profile_created:
                self.stdout.write(
                    self.style.SUCCESS(f'Created verified customer: {user.get_full_name()}')
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f'Customer already exists: {user.get_full_name()}')
                )

        # Create sample certified technicians
        technicians_data = [
            {
                'username': 'mike_certified',
                'first_name': 'Mike',
                'last_name': 'Wilson',
                'email': 'mike.certified@example.com',
                'phone': '+1-555-0201',
                'certification_number': 'CERT-2024-001',
                'license_number': 'LIC-TECH-45678',
                'years_experience': 8
            },
            {
                'username': 'lisa_certified',
                'first_name': 'Lisa',
                'last_name': 'Brown',
                'email': 'lisa.certified@example.com',
                'phone': '+1-555-0202',
                'certification_number': 'CERT-2024-002',
                'license_number': 'LIC-TECH-45679',
                'years_experience': 6
            }
        ]

        # Get some categories for specializations
        categories = list(ServiceCategory.objects.all()[:3])  # Get first 3 categories

        for tech_data in technicians_data:
            user, created = User.objects.get_or_create(
                username=tech_data['username'],
                defaults={
                    'first_name': tech_data['first_name'],
                    'last_name': tech_data['last_name'],
                    'email': tech_data['email']
                }
            )

            if created:
                user.set_password('password123')
                user.save()

            # Create user profile
            profile, profile_created = UserProfile.objects.get_or_create(
                user=user,
                defaults={
                    'role': 'technician',
                    'phone': tech_data['phone'],
                    'is_verified': True,
                    'verification_date': timezone.now()
                }
            )

            # Create technician profile
            tech_profile, tech_created = TechnicianProfile.objects.get_or_create(
                user=user,
                defaults={
                    'phone': tech_data['phone'],
                    'is_certified': True,
                    'certification_date': timezone.now(),
                    'certification_number': tech_data['certification_number'],
                    'license_number': tech_data['license_number'],
                    'years_experience': tech_data['years_experience'],
                    'rating': 4.5,
                    'total_requests_completed': 25
                }
            )

            if tech_created and categories:
                tech_profile.specializations.set(categories[:2])  # Assign first 2 categories

            if tech_created:
                self.stdout.write(
                    self.style.SUCCESS(f'Created certified technician: {user.get_full_name()}')
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f'Technician already exists: {user.get_full_name()}')
                )

        # Create sample uncertified technician for testing certificate upload
        uncertified_tech_data = {
            'username': 'new_technician',
            'first_name': 'Alex',
            'last_name': 'Johnson',
            'email': 'alex.technician@example.com',
            'phone': '+1-555-0301',
        }

        user, created = User.objects.get_or_create(
            username=uncertified_tech_data['username'],
            defaults={
                'first_name': uncertified_tech_data['first_name'],
                'last_name': uncertified_tech_data['last_name'],
                'email': uncertified_tech_data['email']
            }
        )

        if created:
            user.set_password('password123')
            user.save()

        # Create user profile
        profile, profile_created = UserProfile.objects.get_or_create(
            user=user,
            defaults={
                'role': 'technician',
                'phone': uncertified_tech_data['phone'],
                'is_verified': True,
                'verification_date': timezone.now()
            }
        )

        # Create technician profile (uncertified)
        tech_profile, tech_created = TechnicianProfile.objects.get_or_create(
            user=user,
            defaults={
                'phone': uncertified_tech_data['phone'],
                'is_certified': False,  # Not certified yet
                'rating': 0,
                'total_requests_completed': 0
            }
        )

        if tech_created:
            self.stdout.write(
                self.style.WARNING(f'Created uncertified technician: {user.get_full_name()} (needs certificate upload)')
            )
        else:
            self.stdout.write(
                self.style.WARNING(f'Uncertified technician already exists: {user.get_full_name()}')
            )