"""
URL configuration for core project.
"""
from django.contrib import admin
from django.urls import path, include
from core.views import health_check

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/health/', health_check, name='health-check'),
    path('api/', include('apps.exams.urls')),
    path('api/', include('apps.questions.urls')),
    path('api/tests/', include('apps.tests.urls')),
]
