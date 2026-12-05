from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.home, name='home'),
    path('talents/', views.talents, name='talents'),
    path('contact/', views.contact, name='contact'),
    path('delete-talent/<int:id>/', views.delete_talent,name='delete_talent'),
    path('signup/', views.signup, name='signup'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('password-reset/', auth_views.PasswordResetView.as_view(template_name='djangoapp/password_reset.html'),
    name='password_reset'),
    path('password-reset/done/',auth_views.PasswordResetDoneView.as_view(template_name='djangoapp/password_reset_done.html'),
    name='password_reset_done'),
    path('reset/<uidb64>/<token>/',auth_views.PasswordResetConfirmView.as_view(template_name='djangoapp/password_reset_confirm.html'),
    name='password_reset_confirm'),
    path('reset/done/',auth_views.PasswordResetCompleteView.as_view(template_name='djangoapp/password_reset_complete.html'),
    name='password_reset_complete'),
    path('upload-document/', views.upload_document, name='upload_document'),
    path('delete-document/<int:document_id>/', views.delete_document, name='delete_document'),
]