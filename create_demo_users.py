"""
Management script to create demo users for testing the role-based access control system
Run with: python manage.py shell < create_demo_users.py
"""

from django.contrib.auth import get_user_model
from accounts.permissions import UserPermission, Team

User = get_user_model()

# Create System Admin
admin, created = User.objects.get_or_create(
    email='admin@example.com',
    defaults={
        'username': 'admin',
        'first_name': 'مدير',
        'last_name': 'النظام',
        'role': 'SYSTEM_ADMIN',
        'is_staff': True,
        'is_superuser': True,
        'is_approved': True,
    }
)
if created:
    admin.set_password('admin123')
    admin.save()
    print('✓ Created System Admin: admin@example.com / admin123')
else:
    # ensure existing admin is approved
    if not admin.is_approved:
        admin.is_approved = True
        admin.save()
    print('✓ System Admin already exists: admin@example.com (ensured approved)')

# Create Team Managers
team_manager1, created = User.objects.get_or_create(
    email='manager1@example.com',
    defaults={
        'username': 'manager1',
        'first_name': 'أحمد',
        'last_name': 'المدير',
        'role': 'TEAM_MANAGER',
        'is_approved': True,
    }
)
if created:
    team_manager1.set_password('manager123')
    team_manager1.save()
    print('✓ Created Team Manager 1: manager1@example.com / manager123')
else:
    if not team_manager1.is_approved:
        team_manager1.is_approved = True
        team_manager1.save()
    print('✓ Team Manager 1 already exists: manager1@example.com (ensured approved)')

team_manager2, created = User.objects.get_or_create(
    email='manager2@example.com',
    defaults={
        'username': 'manager2',
        'first_name': 'فاطمة',
        'last_name': 'المديرة',
        'role': 'TEAM_MANAGER',
        'is_approved': True,
    }
)
if created:
    team_manager2.set_password('manager123')
    team_manager2.save()
    print('✓ Created Team Manager 2: manager2@example.com / manager123')
else:
    if not team_manager2.is_approved:
        team_manager2.is_approved = True
        team_manager2.save()
    print('✓ Team Manager 2 already exists: manager2@example.com (ensured approved)')

# Create Teams
team1, created = Team.objects.get_or_create(
    name='فريق التطوير',
    defaults={
        'manager': team_manager1,
        'description': 'فريق تطوير التطبيقات'
    }
)
if created:
    print('✓ Created Team: فريق التطوير')
else:
    print('✓ Team already exists: فريق التطوير')

team2, created = Team.objects.get_or_create(
    name='فريق الدعم الفني',
    defaults={
        'manager': team_manager2,
        'description': 'فريق الدعم الفني والصيانة'
    }
)
if created:
    print('✓ Created Team: فريق الدعم الفني')
else:
    print('✓ Team already exists: فريق الدعم الفني')

# Create Regular Users with different permissions
print('\n--- Creating Regular Users ---')

# User 1: Can Add and View only
user1, created = User.objects.get_or_create(
    email='user1@example.com',
    defaults={
        'username': 'user1',
        'first_name': 'محمد',
        'last_name': 'علي',
        'role': 'REGULAR_USER',
        'team_manager': team_manager1,
        'is_approved': True,
    }
)
if created:
    user1.set_password('user123')
    user1.save()
    team1.members.add(user1)
    print('✓ Created User 1: user1@example.com / user123')
    
    # Set permissions: Can Add and View only
    perm, _ = UserPermission.objects.get_or_create(user=user1)
    perm.can_add = True
    perm.can_view = True
    perm.can_edit = False
    perm.can_delete = False
    perm.save()
    print('  Permissions: Add ✓, View ✓, Edit ✗, Delete ✗')
else:
    if not user1.is_approved:
        user1.is_approved = True
        user1.save()
    print('✓ User 1 already exists: user1@example.com (ensured approved)')

# User 2: Can Add, View, and Edit (no Delete)
user2, created = User.objects.get_or_create(
    email='user2@example.com',
    defaults={
        'username': 'user2',
        'first_name': 'سارة',
        'last_name': 'أحمد',
        'role': 'REGULAR_USER',
        'team_manager': team_manager1,
        'is_approved': True,
    }
)
if created:
    user2.set_password('user123')
    user2.save()
    team1.members.add(user2)
    print('✓ Created User 2: user2@example.com / user123')
    
    # Set permissions: Can Add, View, and Edit
    perm, _ = UserPermission.objects.get_or_create(user=user2)
    perm.can_add = True
    perm.can_view = True
    perm.can_edit = True
    perm.can_delete = False
    perm.save()
    print('  Permissions: Add ✓, View ✓, Edit ✓, Delete ✗')
else:
    if not user2.is_approved:
        user2.is_approved = True
        user2.save()
    print('✓ User 2 already exists: user2@example.com (ensured approved)')

# User 3: View only
user3, created = User.objects.get_or_create(
    email='user3@example.com',
    defaults={
        'username': 'user3',
        'first_name': 'خالد',
        'last_name': 'عبدالله',
        'role': 'REGULAR_USER',
        'team_manager': team_manager2,
        'is_approved': True,
    }
)
if created:
    user3.set_password('user123')
    user3.save()
    team2.members.add(user3)
    print('✓ Created User 3: user3@example.com / user123')
    
    # Set permissions: View only
    perm, _ = UserPermission.objects.get_or_create(user=user3)
    perm.can_add = False
    perm.can_view = True
    perm.can_edit = False
    perm.can_delete = False
    perm.save()
    print('  Permissions: Add ✗, View ✓, Edit ✗, Delete ✗')
else:
    if not user3.is_approved:
        user3.is_approved = True
        user3.save()
    print('✓ User 3 already exists: user3@example.com (ensured approved)')

print('\n✅ Demo users created successfully!')
print('\n📝 Login Credentials:')
print('   System Admin: admin@example.com / admin123')
print('   Team Manager 1: manager1@example.com / manager123')
print('   Team Manager 2: manager2@example.com / manager123')
print('   Regular User 1: user1@example.com / user123 (Add + View only)')
print('   Regular User 2: user2@example.com / user123 (Add + View + Edit)')
print('   Regular User 3: user3@example.com / user123 (View only)')
