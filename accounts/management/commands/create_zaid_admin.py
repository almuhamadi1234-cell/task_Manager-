from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model

User = get_user_model()


class Command(BaseCommand):
    help = 'Create Zaid as System Admin'

    def handle(self, *args, **kwargs):
        email = 'Zaid123@gmail.com'
        
        # Check if user exists
        try:
            user = User.objects.get(email=email)
            # Update existing user to be System Admin
            user.role = 'SYSTEM_ADMIN'
            user.is_staff = True
            user.is_superuser = True
            user.save()
            self.stdout.write(self.style.SUCCESS(f'✓ Updated {email} to System Admin'))
        except User.DoesNotExist:
            # Create new user
            user = User.objects.create_user(
                email=email,
                password='Zaid123',  # Default password
                username='zaid',
                first_name='Zaid',
                last_name='Admin',
                role='SYSTEM_ADMIN',
                is_staff=True,
                is_superuser=True
            )
            self.stdout.write(self.style.SUCCESS(f'✓ Created System Admin: {email}'))
            self.stdout.write(self.style.WARNING(f'   Password: Zaid123'))
            self.stdout.write(self.style.WARNING(f'   Please change the password after first login'))
