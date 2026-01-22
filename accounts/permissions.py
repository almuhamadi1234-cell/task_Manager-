from django.db import models
from django.conf import settings


class UserPermission(models.Model):
    """Granular permissions for regular users"""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='user_permissions_set',
        verbose_name='المستخدم'
    )
    can_add = models.BooleanField(default=True, verbose_name='يمكنه الإضافة')
    can_view = models.BooleanField(default=True, verbose_name='يمكنه العرض')
    can_edit = models.BooleanField(default=False, verbose_name='يمكنه التعديل')
    can_delete = models.BooleanField(default=False, verbose_name='يمكنه الحذف')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاريخ الإنشاء')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاريخ التحديث')

    class Meta:
        verbose_name = 'صلاحية المستخدم'
        verbose_name_plural = 'صلاحيات المستخدمين'

    def __str__(self):
        perms = []
        if self.can_add:
            perms.append('إضافة')
        if self.can_view:
            perms.append('عرض')
        if self.can_edit:
            perms.append('تعديل')
        if self.can_delete:
            perms.append('حذف')
        return f"{self.user.email} - {', '.join(perms)}"


class Team(models.Model):
    """Team model for grouping users under a team manager"""
    name = models.CharField(max_length=50, verbose_name='اسم الفريق')
    manager = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='managed_teams',
        limit_choices_to={'role': 'TEAM_MANAGER'},
        verbose_name='مدير الفريق'
    )
    members = models.ManyToManyField(
        settings.AUTH_USER_MODEL, 
        related_name='teams',
        blank=True,
        limit_choices_to={'role': 'REGULAR_USER'},
        verbose_name='الأعضاء'
    )
    description = models.TextField(blank=True, verbose_name='الوصف')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='تاريخ الإنشاء')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='تاريخ التحديث')

    class Meta:
        verbose_name = 'فريق'
        verbose_name_plural = 'الفرق'

    def __str__(self):
        return f"{self.name} - {self.manager.get_full_name()}"
