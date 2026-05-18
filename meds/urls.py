from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    # ROOT → LOGIN PAGE
    path('', auth_views.LoginView.as_view(
        template_name='meds/login.html'
    ), name='home'),
    path('', auth_views.LoginView.as_view(
        template_name='meds/login.html'
    ), name='login'),
    

    path('register/', views.register, name='register'),
    path('logout/', auth_views.LogoutView.as_view(next_page='home'), name='logout'),

    # PROTECTED DASHBOARD
    path('dashboard/', views.dashboard, name='dashboard'),

    path('add/', views.add_medication, name='add_medication'),
    path('delete/<int:med_id>/', views.delete_medication, name='delete_medication'),
    path('toggle/<int:med_id>/', views.toggle_medication, name='toggle_medication'),
    path('taken/<int:med_id>/', views.mark_taken, name='mark_taken'),

    path('test-sms/', views.test_sms, name='test_sms'),
    path('demo-reminder/', views.demo_reminder, name='demo_reminder'),
    path('sms-demo/', views.sms_demo, name='sms_demo'),
]
