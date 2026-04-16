from django.shortcuts import render, redirect
from django.http import JsonResponse
from accounts.models import User, UserToken
from django.utils import timezone
from datetime import timedelta

# Mail Sending
from django.conf import settings
from django.contrib.sites.shortcuts import get_current_site     # Check if contrib.sites is installed and return either the current Site object or a RequestSite object based on the request.
from django.urls import reverse
from django.template.loader import render_to_string     # Load a template and render it with a context. Return a string.
from django.utils.http import urlsafe_base64_encode     # Encode a bytestring to a base64 string for use in URLs. Strip any trailing equal signs.
from django.utils.http import urlsafe_base64_decode     # Decode a base64 encoded string. Add back any trailing equal signs that might have been stripped.
from django.utils.encoding import force_bytes   # Similar to smart_bytes, except that lazy instances are resolved to strings, rather than kept as lazy objects. If strings_only is True, don't convert (some) non-string-like objects.
from django.core.mail import EmailMessage   # A container for email information.

from django.utils.encoding import force_bytes   # Similar to smart_bytes, except that lazy instances are resolved to strings, rather than kept as lazy objects. If strings_only is True, don't convert (some) non-string-like objects.
from django.contrib.auth.tokens import default_token_generator  # default_token_generator: Any
from django.contrib.auth import authenticate, login, logout
# authenticate: If the given credentials are valid, return a User object.
# login: Persist a user id and a backend in the request. This way a user doesn't have to reauthenticate on every request. Note that data set during the anonymous session is retained when the user logs in.
# logout: Remove the authenticated user's ID from the request and flush their session data.

from accounts.authentication import create_access_token, create_refresh_token
from accounts.decorators import jwt_required
from django.utils.http import url_has_allowed_host_and_scheme   # Return True if the url uses an allowed host and a safe scheme. Always return False on an empty url. If require_https is True, only 'https' will be considered a valid scheme, as opposed to 'http' and 'https' with the default, False.
from django.contrib.auth.hashers import check_password      # For Check password manually
from django.contrib.auth import get_user_model


# Activate the user by setting the is_active status to True
def activate(request, uidb64, token):
    try:
        uid = urlsafe_base64_decode(uidb64).decode()
        user = User._default_manager.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        user.is_active = True
        user.save()
        return redirect('/?showLogin=true')
        # return redirect('/account/login/?activated=true')
    else:
        return redirect('/')
        # return redirect('/account/login/?invalid_token=true')
    

# Send verification email New
def send_verification_email(request, user, mail_subject, email_template):
    from_email = settings.DEFAULT_FROM_EMAIL
    current_site = get_current_site(request)
    
    # Encode user pk and ensure it's a string
    uid_encoded = urlsafe_base64_encode(force_bytes(user.pk))
    uid = str(uid_encoded) if not isinstance(uid_encoded, str) else uid_encoded
    token = str(default_token_generator.make_token(user))
    
    # Build the activation URL
    activate_url = reverse('accounts:activate', kwargs={'uidb64': uid, 'token': token})
    activation_link = f'http://{current_site.domain}{activate_url}'
    
    message = render_to_string(email_template, {
        'user': user,
        'domain': current_site,
        'activation_link': activation_link,
    })
    to_email = user.email
    mail = EmailMessage(mail_subject, message, from_email, to=[to_email])
    mail.content_subtype = "html"
    mail.send()


# Send verification email OLD
# def send_verification_email(request, user, mail_subject, email_template):
#     from_email = settings.DEFAULT_FROM_EMAIL
#     current_site = get_current_site(request)            # Get the current site
#     message = render_to_string(email_template, {        # Render the email template with the context
#         'user': user,
#         'domain': current_site,
#         'uid': urlsafe_base64_encode(force_bytes(user.pk)),     # Encode the user's primary key
#         'token': default_token_generator.make_token(user),      # Generate a token for the user
#     })
#     print(f'from_email: {from_email}')
#     print(f'current_site: {current_site}')
#     print(f'message: {message}')
#     to_email = user.email
#     mail = EmailMessage(mail_subject, message, from_email, to=[to_email])
#     mail.content_subtype = "html"
#     mail.send()


# User Registration
def register_view(request):
    # if request.method == 'GET':
    #     return render(request, 'account/register.html', {'roles': User.ROLE_CHOICES})

    # Register Through Modal #signUpModal
    if request.method == 'POST':
        print("POST DATA:", request.POST)
        user = None  # Safeguard for cleanup on exception

        try:
            first_name = request.POST.get("first_name", '').strip()
            last_name = request.POST.get("last_name", '').strip()
            username = request.POST.get("username", '').strip()
            email = request.POST.get("email", '').strip()
            password = request.POST.get("password", '')
            confirm_password = request.POST.get("confirm_password", '')
            role = request.POST.get("role", '')

            # Validation
            if not all([first_name, last_name, username, email, password, confirm_password, role]):
                return JsonResponse({'error': 'All fields are required!'}, status=400)

            if User.objects.filter(email=email).exists():
                return JsonResponse({'error': 'Email already exists!'}, status=400)

            if User.objects.filter(username=username).exists():
                return JsonResponse({'error': 'Username already exists!'}, status=400)

            if password != confirm_password:
                return JsonResponse({'error': 'Passwords do not match!'}, status=400)

            if len(password) < 5:
                return JsonResponse({'error': 'Password must be at least 5 characters long'}, status=400)
            
            if role not in dict(User.ROLE_CHOICES):
                return JsonResponse({'error': 'Invalid role selected!'}, status=400)

            # Create the user (inactive)
            user = User.objects.create_user(
                first_name=first_name,
                last_name=last_name,
                username=username,
                email=email,
                password=password,
                role=role,
                is_active=False
                # is_active=True  # Avoid Email Varification
            )
            print("User created successfully:", user.email)

            # Send verification email
            mail_subject = 'Please activate your account'
            email_template = 'account/email/account_verification_email.html'
            send_verification_email(request, user, mail_subject, email_template)
            print("Verification email sent to:", email)

            return JsonResponse({
                'success': True,
                'message': 'Check your email for the activation link!',
                'redirect_url': '/'
            }, status=201)

        except Exception as e:
            print("Error during registration:", str(e))
            if user:  # Delete only if user was created
                user.delete()
            return JsonResponse({'error': str(e)}, status=400)

    return JsonResponse({'error': 'Invalid HTTP method'}, status=405)

def login_view(request):
    # if request.method == 'GET':
    #     return render(request, 'account/login.html')

    # login Through Modal #loginModal
    if request.method == 'POST':
        try:
            email = request.POST.get("email")
            password = request.POST.get("password")
            next_url = request.POST.get('next_url')
            print(f'User Email: {email}')
            # print(f'User pass: {password}')

            # Check email verified or not Manually Process - 2
            try:
                user = User.objects.get(email=email)  # or email=email if using email field
            except User.DoesNotExist:
                return JsonResponse({'error': 'Invalid credentials'}, status=401)

            # Check password manually
            if not user.check_password(password):
                return JsonResponse({'error': 'Invalid credentials'}, status=401)

            # Now check activation
            if not user.is_active:
                return JsonResponse({
                    'error': 'Your email is not verified. Please check your inbox and activate your account.'
                }, status=403)

            # Check email verified or not Process - 1
            user = authenticate(request, username=email, password=password)

            print("User authenticated:", user.username)
            print("Redirect URL:", next_url)
            
            if user is None:
                return JsonResponse({'error': 'Invalid credentials'}, status=401)
            
            # if not user.is_active:
            #     return JsonResponse({'error': 'Your email is not verified. Please check your inbox and activate your account.'}, status=403)

            login(request, user)

            access_token = create_access_token(user)
            refresh_token = create_refresh_token(user)

            # Validate it before redirecting (avoid open redirect vulnerabilities)
            if next_url and url_has_allowed_host_and_scheme(next_url, allowed_hosts={request.get_host()}):
                redirect_url = next_url
            else:
                redirect_url = '/'

            # Determine redirect URL based on role
            if user.role == 'admin':
                redirect_url = '/admin/dashboard/'
            elif user.role == 'user':
                redirect_url = redirect_url
            elif user.role == 'author':
                redirect_url = redirect_url
            else:
                redirect_url = '/'  # Fallback or 403 page

            # Save refresh token in DB
            UserToken.objects.create(
                user=user,
                token=refresh_token,
                expired_at=timezone.now() + timedelta(days=7)
            )

            response = JsonResponse({
                'success': True,
                'message': "User login Successfully!",
                'redirect_url': redirect_url,
            })

            # Set tokens in HTTP-only cookies (for frontend)
            response.set_cookie(
                key='access_token',
                value=access_token,
                httponly=True,
                secure=False,
                samesite='Lax',         # or 'Strict'
                max_age=2400, # Access token  expires in 40 minutes
                path='/'
            )

            response.set_cookie(
                key='refresh_token',
                value=refresh_token,
                httponly=True,
                secure=False,
                samesite='Lax',
                max_age=7 * 24 * 60 * 60,  # 7 days
                path="/"
            )

            return response

        except Exception as e:
            return JsonResponse({'error': str(e)}, status=400)

    return JsonResponse({'error': 'Invalid HTTP method'}, status=405)

@jwt_required
def dashboard_view(request):
    context = {
        'user': request.user,
        'username': request.user.username,
    }
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        # AJAX request, return partial dashboard content only
        return render(request, 'home.html', context)
    else:
        # When AJAX request is not detected, render 
        return render(request, 'home.html', context)

def logout_view(request):
    try:
        user = request.user
        refresh_token = request.COOKIES.get('refresh_token')

        if refresh_token:
            UserToken.objects.filter(user=user, token=refresh_token).delete()

        logout(request)

        # Redirect back to perv. url
        # next_url = request.GET.get('next', '/')

        next_url = '/'

        response = redirect(next_url)

        response.delete_cookie('access_token', path='/')
        response.delete_cookie('refresh_token', path='/')

        return response

    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=500)

# By SIR
# def logout_view(request):
#     try:
#         user = request.user
#         refresh_token = request.COOKIES.get('refresh_token')

#         if refresh_token:
#             UserToken.objects.filter(user=user, token=refresh_token).delete()

#         logout(request)

#         response = redirect('home')

#         # Delete cookies with the correct paths
#         response.delete_cookie('access_token', path='/')     # Access token
#         response.delete_cookie('refresh_token', path='/')    # Refresh token

#         return response

#     except Exception as e:
#         return JsonResponse({'status': 'error', 'message': str(e)}, status=500)