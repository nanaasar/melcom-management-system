"""
WSGI config for cPanel/Passenger deployment
"""
import os
import sys

# Update this path to match your cPanel virtual environment
# Example: /home/username/virtualenv/public_html/melcom_sims/3.x/bin/python
INTERP = os.path.expanduser("~/virtualenv/melcom_sims/bin/python")

# Check if we're using the correct Python interpreter
if sys.executable != INTERP:
    os.execl(INTERP, INTERP, *sys.argv)

# Add your project directory to the sys.path
cwd = os.getcwd()
sys.path.insert(0, cwd)

# Set the Django settings module
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'melcom_sims.settings')

# Import Django WSGI application
from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
