from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from accounts.permissions import UserPermission, Team

User = get_user_model()


class Command(BaseCommand):
    help = 'Create demo users for testing RBAC system'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.WARNING('\n=== Creating Demo Users ===\n'))

        # Create System Admin
        admin, created = User.objects.get_or_create(
            email='admin@example.com',
            defaults={
                'username': 'admin',
                'first_name': 'System',
                'last_name': 'Admin',
                'role': 'SYSTEM_ADMIN',
                'is_staff': True,
                'is_superuser': True,
            }
        )
        if created:
            admin.set_password('admin123')
            admin.save()
            self.stdout.write(self.style.SUCCESS('✓ Created System Admin: admin@example.com / admin123'))
        else:
            self.stdout.write('✓ System Admin already exists: admin@example.com')

        # Create Team Managers
        team_manager1, created = User.objects.get_or_create(
            email='manager1@example.com',
            defaults={
                'username': 'manager1',
                'first_name': 'Team',
                'last_name': 'Manager 1',
                'role': 'TEAM_MANAGER',
            }
        )
        if created:
            team_manager1.set_password('manager123')
            team_manager1.save()
            self.stdout.write(self.style.SUCCESS('✓ Created Team Manager 1: manager1@example.com / manager123'))
        else:
            self.stdout.write('✓ Team Manager 1 already exists')

        team_manager2, created = User.objects.get_or_create(
            email='manager2@example.com',
            defaults={
                'username': 'manager2',
                'first_name': 'Team',
                'last_name': 'Manager 2',
                'role': 'TEAM_MANAGER',
            }
        )
        if created:
            team_manager2.set_password('manager123')
            team_manager2.save()
            self.stdout.write(self.style.SUCCESS('✓ Created Team Manager 2: manager2@example.com / manager123'))
        else:
            self.stdout.write('✓ Team Manager 2 already exists')

        # Create Teams
        team1, created = Team.objects.get_or_create(
            name='Development Team',
            defaults={
                'manager': team_manager1,
                'description': 'Application Development Team'
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS('✓ Created Team: Development Team'))

        team2, created = Team.objects.get_or_create(
            name='Support Team',
            defaults={
                'manager': team_manager2,
                'description': 'Technical Support Team'
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS('✓ Created Team: Support Team'))

        # Create Regular Users
        self.stdout.write(self.style.WARNING('\n--- Creating Regular Users ---'))

        # User 1: Can Add and View only
        user1, created = User.objects.get_or_create(
            email='user1@example.com',
            defaults={
                'username': 'user1',
                'first_name': 'Regular',
                'last_name': 'User 1',
                'role': 'REGULAR_USER',
                'team_manager': team_manager1,
            }
        )
        if created:
            user1.set_password('user123')
            user1.save()
            team1.members.add(user1)
            perm, _ = UserPermission.objects.get_or_create(user=user1)
            perm.can_add = True
            perm.can_view = True
            perm.can_edit = False
            perm.can_delete = False
            perm.save()
            self.stdout.write(self.style.SUCCESS('✓ User 1: user1@example.com / user123 (Add + View)'))

        # User 2: Can Add, View, and Edit
        user2, created = User.objects.get_or_create(
            email='user2@example.com',
            defaults={
                'username': 'user2',
                'first_name': 'Regular',
                'last_name': 'User 2',
                'role': 'REGULAR_USER',
                'team_manager': team_manager1,
            }
        )
        if created:
            user2.set_password('user123')
            user2.save()
            team1.members.add(user2)
            perm, _ = UserPermission.objects.get_or_create(user=user2)
            perm.can_add = True
            perm.can_view = True
            perm.can_edit = True
            perm.can_delete = False
            perm.save()
            self.stdout.write(self.style.SUCCESS('✓ User 2: user2@example.com / user123 (Add + View + Edit)'))

        # User 3: View only
        user3, created = User.objects.get_or_create(
            email='user3@example.com',
            defaults={
                'username': 'user3',
                'first_name': 'Regular',
                'last_name': 'User 3',
                'role': 'REGULAR_USER',
                'team_manager': team_manager2,
            }
        )
        if created:
            user3.set_password('user123')
            user3.save()
            team2.members.add(user3)
            perm, _ = UserPermission.objects.get_or_create(user=user3)
            perm.can_add = False
            perm.can_view = True
            perm.can_edit = False
            perm.can_delete = False
            perm.save()
            self.stdout.write(self.style.SUCCESS('✓ User 3: user3@example.com / user123 (View only)'))

        self.stdout.write(self.style.SUCCESS('\n✅ Demo users created successfully!\n'))
        self.stdout.write(self.style.HTTP_INFO('\n📝 Login Credentials:'))
        self.stdout.write('   System Admin: admin@example.com / admin123')
        self.stdout.write('   Team Manager 1: manager1@example.com / manager123')
        self.stdout.write('   Team Manager 2: manager2@example.com / manager123')
        self.stdout.write('   Regular User 1: user1@example.com / user123 (Add + View)')
        self.stdout.write('   Regular User 2: user2@example.com / user123 (Add + View + Edit)')
        self.stdout.write('   Regular User 3: user3@example.com / user123 (View only)\n')
