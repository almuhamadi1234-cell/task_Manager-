import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()
from accounts.models import CustomUser
for u in CustomUser.objects.all():
    print(f"Email: {u.email}, Active: {u.is_active}, Approved: {u.is_approved}, Role: {u.role}")
