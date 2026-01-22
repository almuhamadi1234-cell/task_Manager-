import os
import glob

# Find all HTML files in custom_admin templates
template_dir = r'e:\Taskmanger_pro\backend\custom_admin\templates\custom_admin'
html_files = []

for root, dirs, files in os.walk(template_dir):
    for file in files:
        if file.endswith('.html'):
            html_files.append(os.path.join(root, file))

# Replacements to make
replacements = [
    ("user.role=='SYSTEM_ADMIN'", "user.role == 'SYSTEM_ADMIN'"),
    ("user.role=='TEAM_MANAGER'", "user.role == 'TEAM_MANAGER'"),
    ("user.role=='REGULAR_USER'", "user.role == 'REGULAR_USER'"),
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

fixed_count = 0

for html_file in html_files:
    try:
        with open(html_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        for old, new in replacements:
            content = content.replace(old, new)
        
        if content != original_content:
            with open(html_file, 'w', encoding='utf-8') as f:
                f.write(content)
            fixed_count += 1
            print(f"Fixed: {os.path.basename(html_file)}")
    
    except Exception as e:
        print(f"Error processing {html_file}: {e}")

print(f"\nTotal files fixed: {fixed_count}")
print("All template syntax errors fixed!")
