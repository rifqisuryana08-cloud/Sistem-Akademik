import os, django
os.environ.setdefault('DJANGO_SETTINGS_MODULE','akademik.settings')
django.setup()
from django.test import Client
c=Client()
r=c.get('/')
print('status', r.status_code)
html=r.content.decode()
print('has topnav:', 'class="topnav"' in html)
print('has mobile-drawer:', 'id="mobile-drawer"' in html)
print('has hamburger:', 'id="hamburger"' in html)
print(html[:400])
