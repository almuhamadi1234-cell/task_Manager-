from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.utils.translation import gettext_lazy as _
from .rbac_models import Role, Permission

class CustomUserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError(_('The Email field must be set'))
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_approved', True)

        if extra_fields.get('is_staff') is not True:
            raise ValueError(_('Superuser must have is_staff=True.'))
        if extra_fields.get('is_superuser') is not True:
            raise ValueError(_('Superuser must have is_superuser=True.'))

        return self.create_user(email, password, **extra_fields)

class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('SYSTEM_ADMIN', 'مدير النظام'),
        ('TEAM_MANAGER', 'مدير الفريق'),
        ('REGULAR_USER', 'مستخدم عادي'),
    )
    
    email = models.EmailField(verbose_name='البريد الإلكتروني', unique=True)
    profile_picture = models.ImageField(upload_to='profiles/', blank=True, null=True, verbose_name='الصورة الشخصية')
    phone_number = models.CharField(max_length=20, blank=True, null=True, verbose_name='رقم الهاتف')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='REGULAR_USER', verbose_name='الدور')
    team_manager = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, 
                                     related_name='team_members', verbose_name='مدير الفريق',
                                     limit_choices_to={'role': 'TEAM_MANAGER'})
    
    is_approved = models.BooleanField(default=False, verbose_name='تمت المصادقة')
    must_change_password = models.BooleanField(default=False, verbose_name='يجب تغيير كلمة المرور')

    # New RBAC fields
    roles = models.ManyToManyField(Role, related_name='users', blank=True, verbose_name='الأدوار')
    user_permissions = models.ManyToManyField(Permission, related_name='users', blank=True, verbose_name='صلاحيات إضافية')

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'first_name', 'last_name']

    objects = CustomUserManager()

    def __str__(self):
        return self.email
    
    def is_system_admin(self):
        """Check if user is a system administrator"""
        return self.role == 'SYSTEM_ADMIN'
    
    def is_team_manager(self):
        """Check if user is a team manager"""
        return self.role == 'TEAM_MANAGER'
    
    def is_regular_user(self):
        """Check if user is a regular user"""
        return self.role == 'REGULAR_USER'
    
    def get_permissions(self):
        """Get user's permission object"""
        try:
            return self.user_permissions_set.first()
        except:
            return None
    
    def has_permission(self, codename):
        """Check if user has a specific permission by its codename"""
        if self.is_superuser or self.role == 'SYSTEM_ADMIN':
            return True
        
        # 1. Check direct permissions (overrides)
        if self.user_permissions.filter(codename=codename).exists():
            return True
            
        # 2. Check permissions from roles
        if self.roles.filter(permissions__codename=codename).exists():
            return True
            
        # 3. Fallback to old permission system for backward compatibility during migration
        # Map codename to old system types
        legacy_map = {
            'add_task': 'add',
            'view_task': 'view',
            'edit_task': 'edit',
            'delete_task': 'delete',
        }
        if codename in legacy_map:
            return self._legacy_has_permission(legacy_map[codename])
            
        return False

    def _legacy_has_permission(self, permission_type):
        """Old permission check logic"""
        if self.is_team_manager():
            return True
        
        perm = self.get_permissions()
        if not perm:
            return False
        
        permission_map = {
            'add': perm.can_add,
            'view': perm.can_view,
            'edit': perm.can_edit,
            'delete': perm.can_delete,
        }
        return permission_map.get(permission_type, False)
