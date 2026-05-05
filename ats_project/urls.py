from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.shortcuts import redirect
from django.contrib.auth import views as auth_views
from . import frontend_views

urlpatterns = [
    path('admin/', admin.site.urls),

    # REST API
    path('api/', include('jobs.urls')),
    path('api/', include('applications.urls')),
    path('api/', include('notifications.urls')),

    # Auth
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(next_page='/login/'), name='logout'),

    # Frontend pages
    path('', lambda req: redirect('/dashboard/' if req.user.is_authenticated else '/login/')),
    path('dashboard/', frontend_views.dashboard_page, name='dashboard'),
    path('jobs-ui/', frontend_views.jobs_page, name='jobs_ui'),
    path('candidates-ui/', frontend_views.candidates_page, name='candidates_ui'),
    path('notifications-ui/', frontend_views.notifications_page, name='notifications_ui'),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
