import os
SECRET_KEY=os.getenv('DJANGO_SECRET_KEY','local-demo-only')
DEBUG=False
ALLOWED_HOSTS=['localhost','127.0.0.1','api']
ROOT_URLCONF='views'
INSTALLED_APPS=[]
MIDDLEWARE=['django.middleware.security.SecurityMiddleware']
