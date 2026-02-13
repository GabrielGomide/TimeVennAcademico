from django.shortcuts import render, redirect
from django.http import HttpResponse
from .models import *

# Create your views here.
def auth_main(request):
    context = {}

    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        password = request.POST.get('password')

        if name:
            # Sign Up Here
            if not Account.objects.filter(email=email).exists():
                acc = Account(username=name, email=email, password=password)
                acc.save()
                if request.COOKIES.get('redirect'):
                    if request.COOKIES.get('redirect') == 'quiz':
                        response = redirect('quiz', quiz_id=request.COOKIES.get('quiz_id'))
                    else:
                        response = redirect(request.COOKIES.get('redirect'))
                else:
                    response = redirect('main')
                response.set_cookie('email', email)
                return response
            else:
                context = {
                    'email_used': True,
                    'signup': True,
                    'email': email,
                    'name': name,
                    'password': password
                }
        else:
            # Login Here
            if Account.objects.filter(email=email, password=password).exists():
                if request.COOKIES.get('redirect'):
                    if request.COOKIES.get('redirect') == 'quiz':
                        response = redirect('quiz', quiz_id=request.COOKIES.get('quiz_id'))
                    else:
                        response = redirect(request.COOKIES.get('redirect'))
                else:
                    response = redirect('main')
                response.set_cookie('email', email)
                return response
            else:
                context = {
                    'password_is_incorrect': True,
                    'signup': False,
                    'email': email,
                    'password': password
                }

    return render(request, 'authentication/auth.html', context)