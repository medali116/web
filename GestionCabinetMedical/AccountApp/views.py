from django.http import HttpResponse
from django.shortcuts import render

from .models import Doctor

# Create your views here.
#CRUD

#function based view
#/home
def home(request):
    return HttpResponse("<h1>Bonjour 3A13 dans notre application de gestion de cabinet medical !!!</h1>")


#/doctors
def getDoctorList(request):
    #doctorlist
    doctorList = Doctor.objects.all()
    return render(request, 'Account/doctor_list.html', {'doctorList': doctorList})


#/doctors/:id

#/patients
