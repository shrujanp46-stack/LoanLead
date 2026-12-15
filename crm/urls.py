from django.urls import path
from django.contrib.auth.views import LoginView, LogoutView
from . import views

app_name = 'crm'

urlpatterns = [

    path(
        'login/',
        LoginView.as_view(
            template_name='crm/login.html',
            redirect_authenticated_user=True
        ),
        name='login'
    ),

    path(
        'logout/',
        LogoutView.as_view(),
        name='logout'
    ),

    path(
        'dashboard/',
        views.dashboard,
        name='dashboard'
    ),

    path(
        'leads/',
        views.lead_management,
        name='lead_management'
    ),

    path(
        'leads/create/',
        views.lead_create,
        name='lead_create'
    ),

    path(
    'leads/<int:pk>/',
    views.lead_detail,
    name='lead_detail'
),

path(
    'leads/<int:pk>/edit/',
    views.lead_edit,
    name='lead_edit'
),

]