from django.urls import path

from . import views

#Account app urls
urlpatterns = [
    # route:chemin, nom de la méthode à invoquer dans la view, name de la route
    path('home/', views.home, name='accountapp_home'),
    path('doctors/', views.getDoctorList, name='accountapp_doctors'),
]
