from django.core.management.base import BaseCommand
from accounts.models import CustomUser
from accounts.rbac_models import Role, Permission

class Command(BaseCommand):
    help = 'Seeds initial permissions and roles, and migrates existing users'

    def handle(self, *args, **options):
        self.stdout.write('Seeding permissions...')
        
        perms_data = [
            # Task Permissions
            {'name': 'عرض المهام', 'codename': 'view_task', 'category': 'Tasks'},
            {'name': 'إضافة مهام', 'codename': 'add_task', 'category': 'Tasks'},
            {'name': 'تعديل مهام', 'codename': 'edit_task', 'category': 'Tasks'},
            {'name': 'حذف مهام', 'codename': 'delete_task', 'category': 'Tasks'},
            {'name': 'الموافقة على تغيير حالة المهمة', 'codename': 'approve_task_status', 'category': 'Tasks'},
            
            # User Permissions
            {'name': 'عرض المستخدمين', 'codename': 'view_user', 'category': 'Users'},
            {'name': 'إضافة مستخدمين', 'codename': 'add_user', 'category': 'Users'},
            {'name': 'تعديل مستخدمين', 'codename': 'edit_user', 'category': 'Users'},
            {'name': 'تفعيل/تعطيل مستخدمين', 'codename': 'toggle_user_status', 'category': 'Users'},
            {'name': 'الموافقة على تسجيل الحسابات', 'codename': 'approve_user_registration', 'category': 'Users'},
            
            # Team Permissions
            {'name': 'عرض الفرق', 'codename': 'view_team', 'category': 'Teams'},
            {'name': 'إدارة الفرق', 'codename': 'manage_team', 'category': 'Teams'},
            
            # Role/Permission Management
            {'name': 'إدارة الأدوار والصلاحيات', 'codename': 'manage_roles', 'category': 'System'},
        ]

        created_perms = {}
        for p in perms_data:
            perm, created = Permission.objects.get_or_create(
                codename=p['codename'],
                defaults={'name': p['name'], 'category': p['category']}
            )
            created_perms[p['codename']] = perm
            if created:
                self.stdout.write(f"Created permission: {p['codename']}")

        self.stdout.write('Seeding roles...')
        
        roles_data = [
            {
                'name': 'مدير النظام',
                'codename': 'SYSTEM_ADMIN',
                'perms': list(created_perms.keys()) # All permissions
            },
            {
                'name': 'مدير فريق',
                'codename': 'TEAM_MANAGER',
                'perms': [
                    'view_task', 'add_task', 'edit_task', 'approve_task_status',
                    'view_user', 'view_team', 'manage_team'
                ]
            },
            {
                'name': 'مستخدم عادي',
                'codename': 'REGULAR_USER',
                'perms': ['view_task', 'add_task']
            }
        ]

        role_objects = {}
        for r in roles_data:
            role, created = Role.objects.get_or_create(
                name=r['name'],
                defaults={'is_system_role': True}
            )
            role_objects[r['codename']] = role
            # Sync permissions
            role.permissions.set([created_perms[cp] for cp in r['perms']])
            if created:
                self.stdout.write(f"Created role: {r['name']}")

        self.stdout.write('Migrating existing users...')
        users = CustomUser.objects.all()
        for user in users:
            if user.role in role_objects:
                user.roles.add(role_objects[user.role])
                self.stdout.write(f"Assigned role {user.role} to user {user.email}")
            
            # Migrate individual permissions if they exist
            legacy_perm = user.get_permissions()
            if legacy_perm:
                if legacy_perm.can_edit:
                    user.user_permissions.add(created_perms['edit_task'])
                if legacy_perm.can_delete:
                    user.user_permissions.add(created_perms['delete_task'])
                self.stdout.write(f"Migrated granular permissions for {user.email}")

        self.stdout.write(self.style.SUCCESS('Successfully seeded RBAC data!'))
