from pages.forms import SignupForm
from django.contrib.auth import login, logout
from django.shortcuts import redirect
from django.contrib import messages
from django.conf import settings
from django.template.loader import render_to_string
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from django.core.mail import EmailMessage
from django.utils.encoding import force_bytes,force_str
from django.contrib.sites.shortcuts import get_current_site
from pages.tokens import account_activation_token
import requests
from django.conf import settings
from pages.models import FoodBridgeUser

def verify_recaptcha(token):
    """Helper function to verify reCAPTCHA"""    
    data = {
        'secret': settings.RECAPTCHA_PRIVATE_KEY,
        'response': token
    }
    
    try:
        response = requests.post(
            'https://www.google.com/recaptcha/api/siteverify',
            data=data,
            timeout=10
        )
        result = response.json()
        return result.get('success', False)
    except:
        return False
    
def activate(request, uidb64, token):
        try:
          uid = force_str(urlsafe_base64_decode(uidb64))
          fooduser = FoodBridgeUser.objects.get(pk = uid)
        except:
            fooduser = None
        
        if fooduser is not None and account_activation_token.check_token(fooduser, token):
            fooduser.is_active = True
            fooduser.is_verified = True
            fooduser.save()
            return redirect('signup')
        else:
            messages.error(request, "Activation Failed!!")
        return redirect('')

def ActivateEmail(request,user, to_email):
    mail_subject = "Activate your account"
    message = render_to_string("pages/template_activate.html", {
        'user' : user.username,
        'domain': get_current_site(request).domain,
         'uid': urlsafe_base64_encode(force_bytes(user.pk)),
         'token': account_activation_token.make_token(user),
         "protocol": 'https' if request.is_secure() else 'http'
    })
    email = EmailMessage(mail_subject, message, to=[to_email])
    return email.send()

def signup_view(request):
    if request.method == 'POST':
        post_data = request.POST.copy()
        if 'g-recaptcha-response' in request.POST:
            post_data['recaptcha_token'] = request.POST.get('g-recaptcha-response')
        form = SignupForm(post_data) 
        if form.is_valid():
            foodbridge = form.save(commit=False)
            foodbridge.is_active = False
            foodbridge.save()
            if ActivateEmail(request, foodbridge, form.cleaned_data.get('email')):
                messages.success(request, f'Email activation link has been sent to <b>{foodbridge.email}</b>')
                return render(request, 'pages/email_verification_sent.html')
            else:
                messages.error(request, "Failed to send email, kindly check if you typed it correct")
        else:
            for error in list(form.errors.values()):
                messages.error(request, error)
    else:
        form = SignupForm()
    return render(request, "pages/signup.html", {'form': form, 'RECAPTCHA_PUBLIC_KEY': settings.RECAPTCHA_PUBLIC_KEY})

def login_view(request):
    from django.contrib.auth.forms import AuthenticationForm
    message = ''
    if request.method == 'POST':
        form = AuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            message = 'Login successful!'
            return render(request, 'pages/login.html', {'form': form, 'message': message, 'success': True})
        else:
            message = 'Invalid username or password.'
            return render(request, 'pages/login.html', {'form': form, 'message': message, 'success': False})
    else:
        form = AuthenticationForm()
    return render(request, 'pages/login.html', {'form': form, 'message': message})

def logout_view(request):
    if request.method == 'POST':
        logout(request)
        return redirect('home')
from django.shortcuts import render, redirect
from pages.forms import DonateFoodForm, JoinTeamForm, ContactForm

def home(request):
    return render(request, 'pages/home.html')

def about(request):
    return render(request, 'pages/about.html')

def donate_food(request):
    success = False
    if request.method == 'POST':
        form = DonateFoodForm(request.POST)
        if form.is_valid():
            form.save()
            success = True
    else:
        form = DonateFoodForm()
    return render(request, 'pages/donate_food.html', {'form': form, 'success': success})

def join_team(request):
    success = False
    if request.method == 'POST':
        form = JoinTeamForm(request.POST)
        if form.is_valid():
            form.save()
            success = True
    else:
        form = JoinTeamForm()
    return render(request, 'pages/join_team.html', {'form': form, 'success': success})

def events(request):
    return render(request, 'pages/events.html')

def impact(request):
    return render(request, 'pages/impact.html')

def partners(request):
    return render(request, 'pages/partners.html')

def contact(request):
    success = False
    if request.method == 'POST':
        form = ContactForm(request.POST)
        if form.is_valid():
            # Save or send email here
            success = True
    else:
        form = ContactForm()
    return render(request, 'pages/contact.html', {'success': success})

def gallery(request):
    return render(request, 'pages/gallery.html')
