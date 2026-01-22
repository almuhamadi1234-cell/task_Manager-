from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser
from .permissions import UserPermission, Team


class CustomUserAdmin(UserAdmin):
    model = CustomUser
    list_display = ['email', 'username', 'first_name', 'last_name', 'role', 'is_staff']
    fieldsets = UserAdmin.fieldsets + (
        ('Additional Info', {'fields': ('profile_picture', 'phone_number', 'role', 'team_manager')}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Additional Info', {'fields': ('profile_picture', 'phone_number', 'role', 'team_manager')}),
    )


admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(UserPermission)
admin.site.register(Team)
