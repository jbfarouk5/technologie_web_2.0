from django.urls import path

from django.contrib.auth.views import LoginView, LogoutView

from .views import (
    AddSpecialtyView,
    DetailsSpecialty,
    DeleteSpecialtyView,
    Home,
    ListSpecialties,
    ListSpecialtyView,
    UpdateSpecialtyView,
)

urlpatterns = [
    path('home/', Home, name='home'),
    path('home/<str:name>/', Home, name='homeWithName'),
    path('specialties/', ListSpecialtyView.as_view(), name='listSpecialties'),
    path('specialties/fbv/', ListSpecialties, name='listSpecialtiesFBV'),
    path('specialties/create/', AddSpecialtyView.as_view(), name='createSpecialty'),
    path('specialties/<int:pk>/update/', UpdateSpecialtyView.as_view(), name='updateSpecialty'),
    path('specialties/<int:pk>/delete/', DeleteSpecialtyView.as_view(), name='deleteSpecialty'),
    path('specialties/<int:id>/', DetailsSpecialty, name='detailsSpecialty'),
    path('login/', LoginView.as_view(template_name='accounts/login_form.html'), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
]
