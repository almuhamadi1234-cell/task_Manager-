import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

# Create or update Zaid user
email = 'Zaid123@gmail.com'
try:
    user = User.objects.get(email=email)
    user.role = 'SYSTEM_ADMIN'
    user.is_staff = True
    user.is_superuser = True
    user.is_approved = True
    user.set_password('Zaid123')
    user.save()
    print(f'✓ Updated user {email} to System Admin')
except User.DoesNotExist:
    user = User.objects.create_user(
        email=email,
        password='Zaid123',
        username='zaid',
        first_name='Zaid',
        last_name='Admin',
        role='SYSTEM_ADMIN',
        is_staff=True,
        is_superuser=True,
        is_approved=True,
    )
    print(f'✓ Created System Admin: {email}')

print(f'Email: {email}')
print(f'Password: Zaid123')
print(f'Role: {user.role}')
print(f'Is Staff: {user.is_staff}')
print(f'Is Superuser: {user.is_superuser}')
