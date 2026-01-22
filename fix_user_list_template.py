import re

# Read the file
with open(r'e:\Taskmanger_pro\backend\custom_admin\templates\custom_admin\roles\user_list.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Replace all instances of == without spaces
replacements = [
    ("request.GET.role=='SYSTEM_ADMIN'", "request.GET.role == 'SYSTEM_ADMIN'"),
    ("request.GET.role=='TEAM_MANAGER'", "request.GET.role == 'TEAM_MANAGER'"),
    ("request.GET.role=='REGULAR_USER'", "request.GET.role == 'REGULAR_USER'"),
    ("request.GET.status=='active'", "request.GET.status == 'active'"),
    ("request.GET.status=='inactive'", "request.GET.status == 'inactive'"),
    ("request.GET.sort=='name'", "request.GET.sort == 'name'"),
    ("request.GET.sort=='-name'", "request.GET.sort == '-name'"),
    ("request.GET.sort=='date_joined'", "request.GET.sort == 'date_joined'"),
    ("request.GET.sort=='-date_joined'", "request.GET.sort == '-date_joined'"),
]

for old, new in replacements:
    content = content.replace(old, new)

# Write back
with open(r'e:\Taskmanger_pro\backend\custom_admin\templates\custom_admin\roles\user_list.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("Fixed all template syntax errors!")
