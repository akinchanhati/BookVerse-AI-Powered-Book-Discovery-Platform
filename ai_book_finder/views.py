from django.http import HttpRequest
from django.shortcuts import render

# Function based View
def home(request: HttpRequest):
    if request.method == 'GET':
        msg: str = 'Welcome to AI Book Finder'
        return render(request,"home.html", {'message': msg})
        # return render(request,"main_template.html", {'message': msg})

def about(request: HttpRequest):
    if request.method == 'GET':
        return render(request, 'about.html')

def contact(request: HttpRequest):
    if request.method == 'GET':
        return render(request, 'contact.html')


