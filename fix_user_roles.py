
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth import get_user_model
from accounts.permissions import Team

User = get_user_model()

def fix_roles():
    print("Starting role fix...")
    
    # 1. Fix Managers (should be TEAM_MANAGER)
    managers = User.objects.filter(email__startswith='manager')
    for user in managers:
        if user.role != 'TEAM_MANAGER':
            print(f"Updating {user.email} (was {user.role}) -> TEAM_MANAGER")
            user.role = 'TEAM_MANAGER'
            user.save()
            # Remove from any team membership (managers shouldn't be members)
            user.teams.clear()
            
    # 2. Fix Regular Users (should be REGULAR_USER)
    users = User.objects.filter(email__startswith='user')
    for user in users:
        # Assuming user1 is meant to be a regular user based on name "Regular User 1"
        if user.email == 'user1@example.com' and user.role != 'REGULAR_USER':
             print(f"Updating {user.email} (was {user.role}) -> REGULAR_USER")
             user.role = 'REGULAR_USER'
             user.save()
             # They might need to be assigned to a team now? We'll leave that to the admin.
        
        # General check for other 'userX' accounts
        elif user.role != 'REGULAR_USER' and not user.is_staff:
            print(f"Updating {user.email} (was {user.role}) -> REGULAR_USER")
            user.role = 'REGULAR_USER'
            user.save()

    print("Role fix complete. Data is now consistent.")

if __name__ == '__main__':
    fix_roles()
