import codecs
import os

# Fix all template files with == syntax errors
template_files = [
    'custom_admin/templates/custom_admin/roles/edit_user_role.html',
]

for template_file in template_files:
    file_path = os.path.join('e:\\Taskmanger_pro\\backend', template_file)
    
    if os.path.exists(file_path):
        # Read the file
        with codecs.open(file_path, 'r', 'utf-8') as f:
            content = f.read()
        
        # Replace all instances
        content = content.replace("user.role=='SYSTEM_ADMIN'", "user.role == 'SYSTEM_ADMIN'")
        content = content.replace("user.role=='TEAM_MANAGER'", "user.role == 'TEAM_MANAGER'")
        content = content.replace("user.role=='REGULAR_USER'", "user.role == 'REGULAR_USER'")
        content = content.replace("user.team_manager.pk==", "user.team_manager.pk ==")
        
        # Write back
        with codecs.open(file_path, 'w', 'utf-8') as f:
            f.write(content)
        
        print(f'Fixed: {template_file}')
    else:
        print(f'Not found: {template_file}')

print('\nAll templates fixed!')
