import os

print("Checking project structure...")
print("=" * 60)

# List all files in templates
if os.path.exists('templates'):
    print("📁 Templates folder exists")
    template_files = os.listdir('templates')
    print(f"Found {len(template_files)} template files:")
    for file in template_files:
        print(f"  ✓ {file}")
else:
    print("❌ Templates folder does not exist!")
    os.makedirs('templates', exist_ok=True)
    print("  Created templates folder")

print("\n" + "=" * 60)

# List all files in static
if os.path.exists('static'):
    print("📁 Static folder exists")
    static_files = os.listdir('static')
    print(f"Found {len(static_files)} static files:")
    for file in static_files:
        print(f"  ✓ {file}")
else:
    print("❌ Static folder does not exist!")
    os.makedirs('static', exist_ok=True)
    print("  Created static folder")

print("\n" + "=" * 60)

# Check database
if os.path.exists('kmtc_cu.db'):
    db_size = os.path.getsize('kmtc_cu.db') / 1024
    print(f"💾 Database exists: kmtc_cu.db ({db_size:.1f} KB)")
else:
    print("❌ Database does not exist!")
    print("  Run: python init_db.py")

print("\n" + "=" * 60)

# Required templates list
required_templates = [
    'index.html',
    'login.html',
    'dashboard.html',
    'members.html',
    'attendance.html',
    'events.html',
    'prayer.html',
    'resources.html',
    'error.html',
    'sidebar_admin.html',
    'sidebar_member.html'
]

print("\nChecking required templates:")
missing_templates = []
for template in required_templates:
    path = os.path.join('templates', template)
    if os.path.exists(path):
        print(f"  ✓ {template}")
    else:
        print(f"  ❌ {template} - MISSING")
        missing_templates.append(template)

print("\n" + "=" * 60)
if missing_templates:
    print(f"⚠️  Missing {len(missing_templates)} templates:")
    for template in missing_templates:
        print(f"  - {template}")
    print("\nYou need to create these files in the templates folder.")
else:
    print("✅ All required templates are present!")

print("\n" + "=" * 60)
print("To run the application: python app.py")
print("Access at: http://localhost:5001")
print("=" * 60)