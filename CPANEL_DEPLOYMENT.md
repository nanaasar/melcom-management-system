# cPanel Deployment Guide for Melcom SIMS

## Prerequisites
- cPanel hosting with Python App support (check "Setup Python App" in cPanel)
- Python 3.8+ support
- MySQL database access
- SSH access (optional but recommended)
- Domain or subdomain configured

## Step-by-Step Deployment

### 1. Database Setup
1. Log into cPanel
2. Go to **MySQL Databases**
3. Create a new database: `melcom_sims`
4. Create a MySQL user with a strong password
5. Add user to database with ALL PRIVILEGES
6. Note down:
   - Database name: `username_melcom_sims` (usually prefixed with your cPanel username)
   - Database user: `username_dbuser`
   - Database password
   - Database host: `localhost` (usually)

### 2. Upload Project Files
Option A - Using File Manager:
1. Go to **File Manager** in cPanel
2. Navigate to `public_html` or your domain folder
3. Upload the entire project as a ZIP file
4. Extract the ZIP file
5. Delete the ZIP after extraction

Option B - Using Git (if available):
```bash
cd public_html
git clone <your-repo-url> melcom_sims
cd melcom_sims
```

### 3. Setup Python Application
1. In cPanel, go to **Setup Python App**
2. Click **Create Application**
3. Configure:
   - **Python version**: 3.8 or higher
   - **Application root**: `/home/username/public_html/melcom_sims`
   - **Application URL**: Your domain or subdomain
   - **Application startup file**: `melcom_sims/wsgi.py`
   - **Application Entry point**: `application`

4. Click **Create**
5. Copy the command to enter the virtual environment (shown after creation)

### 4. Install Dependencies
1. Open **Terminal** in cPanel (or use SSH)
2. Navigate to your project:
   ```bash
   cd ~/public_html/melcom_sims
   ```

3. Enter the virtual environment (use command from Python App setup):
   ```bash
   source /home/username/virtualenv/public_html/melcom_sims/3.x/bin/activate
   ```

4. Install requirements:
   ```bash
   pip install -r requirements.txt
   ```

5. Install MySQL connector (if not in requirements):
   ```bash
   pip install mysqlclient
   ```

### 5. Configure Environment Variables
1. Create a `.env` file in project root:
   ```bash
   nano .env
   ```

2. Add the following configuration:
   ```env
   # Django Settings
   SECRET_KEY=your-very-secret-key-here-generate-new-one
   DEBUG=False
   ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

   # Database Configuration
   DB_ENGINE=django.db.backends.mysql
   DB_NAME=username_melcom_sims
   DB_USER=username_dbuser
   DB_PASSWORD=your-database-password
   DB_HOST=localhost
   DB_PORT=3306

   # Optional: Redis (if available)
   # REDIS_URL=redis://localhost:6379/0
   ```

3. Generate a new SECRET_KEY:
   ```bash
   python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
   ```

### 6. Update Settings for MySQL
Add to `melcom_sims/settings.py` if not present:
```python
# MySQL Configuration
if DB_ENGINE == 'django.db.backends.mysql':
    DATABASES['default']['OPTIONS'] = {
        'init_command': "SET sql_mode='STRICT_TRANS_TABLES'",
        'charset': 'utf8mb4',
    }
```

### 7. Run Django Migrations
```bash
python manage.py migrate
python manage.py collectstatic --noinput
python manage.py createsuperuser
```

### 8. Load Sample Data (Optional)
```bash
python manage.py load_sample_data
```

### 9. Configure Static Files
1. Update your `.htaccess` file in application root:
   ```apache
   RewriteEngine On
   RewriteCond %{REQUEST_URI} !^/static/
   RewriteCond %{REQUEST_URI} !^/media/
   RewriteRule ^(.*)$ /passenger_wsgi.py [L]
   ```

2. Create `passenger_wsgi.py` in application root (if not exists):
   ```python
   import os
   import sys

   # Add project directory to path
   sys.path.insert(0, os.path.dirname(__file__))

   # Set environment variables
   os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'melcom_sims.settings')

   # Import Django application
   from django.core.wsgi import get_wsgi_application
   application = get_wsgi_application()
   ```

### 10. Restart Application
1. Go back to **Setup Python App** in cPanel
2. Click on your application
3. Click **Restart** button
4. Wait for the restart to complete

### 11. Test Deployment
1. Visit your domain: `https://yourdomain.com`
2. Check if the login page loads
3. Test login with superuser credentials
4. Verify all features work

## Important Security Notes

### For Production:
1. **Always set DEBUG=False**
2. **Use strong SECRET_KEY**
3. **Limit ALLOWED_HOSTS** to your domain only
4. **Enable HTTPS** (use cPanel SSL/TLS)
5. **Regular backups** of database and media files

### Update settings.py for production:
```python
# Security Settings (add these)
SECURE_SSL_REDIRECT = True  # Force HTTPS
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = 'DENY'
```

## Troubleshooting

### Virtual Environment Already Exists Error

**Error:** "Virtual environment already exists (/home/username/virtualenv/melcom.wizkobena.com/3.8). Probably it is used by another application."

**Solution:**

Option A - Remove and Start Fresh:
```bash
# SSH into your cPanel account
rm -rf /home/amorklbo/virtualenv/melcom.wizkobena.com
```

Then go back to cPanel and create a new Python App.

Option B - Use Existing Virtual Environment:
```bash
# SSH into your cPanel account
source /home/amorklbo/virtualenv/melcom.wizkobena.com/3.8/bin/activate
cd /home/amorklbo/public_html/melcom_sims
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
```

Then in cPanel → Setup Python App → find the existing app and click "Restart".

### Common Issues:

1. **500 Internal Server Error**
   - Check error logs in cPanel (Error Log section)
   - Verify DATABASE credentials in .env
   - Check if all dependencies installed
   - Ensure migrations ran successfully

2. **Static files not loading**
   - Run `python manage.py collectstatic`
   - Check STATIC_ROOT in settings.py
   - Verify .htaccess rules

3. **Database connection errors**
   - Verify database exists in MySQL Databases
   - Check username has proper privileges
   - Test connection using phpMyAdmin

4. **Application won't restart**
   - Check Python version compatibility
   - Review application logs in cPanel
   - Verify wsgi.py path is correct

## Performance Optimization

1. **Enable caching** (if Redis available):
   ```python
   CACHES = {
       'default': {
           'BACKEND': 'django_redis.cache.RedisCache',
           'LOCATION': 'redis://127.0.0.1:6379/1',
       }
   }
   ```

2. **Database optimization**:
   - Add indexes to frequently queried fields
   - Use connection pooling
   - Regular database maintenance

3. **Static file compression**:
   - Enable gzip compression in .htaccess
   - Use CDN for static files (optional)

## Maintenance

### Regular Updates:
```bash
# Update dependencies
pip install -r requirements.txt --upgrade

# Run migrations
python manage.py migrate

# Collect static files
python manage.py collectstatic --noinput

# Restart application
# (Use cPanel Python App restart button)
```

### Backup Strategy:
1. **Database**: Use cPanel backup or mysqldump
2. **Media files**: Regular FTP/SFTP backup
3. **Code**: Use Git for version control

## Alternative: Using Passenger WSGI

If Python App not available, use Passenger:

1. Create `passenger_wsgi.py` in public_html:
```python
import sys
import os

INTERP = "/home/username/virtualenv/melcom_sims/3.x/bin/python"
if sys.executable != INTERP:
    os.execl(INTERP, INTERP, *sys.argv)

sys.path.insert(0, os.path.join(os.getcwd(), 'melcom_sims'))

os.environ['DJANGO_SETTINGS_MODULE'] = 'melcom_sims.settings'
from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```

2. Update `.htaccess`:
```apache
PassengerEnabled On
PassengerAppRoot /home/username/public_html/melcom_sims
```

## Support
For cPanel-specific issues, contact your hosting provider.
For application issues, check Django logs: `logs/django.log`
