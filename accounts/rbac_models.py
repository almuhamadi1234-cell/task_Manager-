from django.db import models

class Permission(models.Model):
    """Specific unit of authority in the system"""
    name = models.CharField(max_length=100, verbose_name='اسم الصلاحية')
    codename = models.CharField(max_length=100, unique=True, verbose_name='كود الصلاحية')
    description = models.TextField(blank=True, verbose_name='الوصف')
    category = models.CharField(max_length=50, default='General', verbose_name='التصنيف')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'صلاحية'
        verbose_name_plural = 'الصلاحيات'
        ordering = ['category', 'name']

    # def __str__(self):
    #     return f"{self.name} ({self.codename})"

class Role(models.Model):
    """Collection of permissions that can be assigned to users"""
    name = models.CharField(max_length=100, unique=True, verbose_name='اسم الدور')
    description = models.TextField(blank=True, verbose_name='الوصف')
    permissions = models.ManyToManyField(Permission, related_name='roles', verbose_name='الصلاحيات')
    is_system_role = models.BooleanField(default=False, verbose_name='دور أساسي للنظام')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'دور'
        verbose_name_plural = 'الأدوار'

    def __str__(self):
        return self.name
