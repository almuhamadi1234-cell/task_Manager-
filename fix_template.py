import codecs

# Read the file
with codecs.open('templates/dashboard.html', 'r', 'utf-8') as f:
    content = f.read()

# Replace all instances
content = content.replace("request.GET.status=='all'", "request.GET.status == 'all'")
content = content.replace("request.GET.status=='pending'", "request.GET.status == 'pending'")
content = content.replace("request.GET.status=='in_progress'", "request.GET.status == 'in_progress'")
content = content.replace("request.GET.status=='done'", "request.GET.status == 'done'")

# Write back
with codecs.open('templates/dashboard.html', 'w', 'utf-8') as f:
    f.write(content)

print("Template fixed successfully!")
