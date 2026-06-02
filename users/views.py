from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import CustomUser, DeveloperProfile
from complexes.models import Application
import uuid
from django.core.cache import cache
from mail.views import send_mail_to_user


def register_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        role = request.POST.get('role', 'buyer')
        iin = request.POST.get('iin', '').strip()

        if password1 != password2:
            messages.error(request, 'Құпия сөздер сәйкес келмейді')
            return render(request, 'users/register.html')

        if CustomUser.objects.filter(username=username).exists():
            messages.error(request, 'Бұл пайдаланушы аты бос емес')
            return render(request, 'users/register.html')

        if iin and CustomUser.objects.filter(iin=iin).exists():
            messages.error(request, 'Бұл ИИН тіркелген')
            return render(request, 'users/register.html')

        if iin and (len(iin) != 12 or not iin.isdigit()):
            messages.error(request, 'ИИН 12 цифрдан тұруы керек')
            return render(request, 'users/register.html')

        # eGov-тан деректер алу
        from complexes.egov import get_egov_data
        egov_data = get_egov_data(iin) if iin else {}

        user = CustomUser.objects.create_user(
            username=username,
            email=email,
            password=password1,
            role=role,
            iin=iin if iin else None,
            first_name=egov_data.get('first_name', ''),
            last_name=egov_data.get('last_name', ''),
            phone=egov_data.get('phone', ''),
            gender=egov_data.get('gender', '').replace('Ер', 'M').replace('Әйел', 'F'),
        )

        if egov_data.get('birth_date'):
            try:
                from datetime import datetime
                user.birth_date = datetime.strptime(egov_data['birth_date'], '%d.%m.%Y').date()
                user.save()
            except:
                pass

        if role == 'developer':
            company_name = request.POST.get('company_name', '')
            bin_number = request.POST.get('bin_number', '')
            DeveloperProfile.objects.create(
                user=user,
                company_name=company_name,
                bin_number=bin_number
            )

        login(request, user)
        messages.success(request, 'Тіркелу сәтті өтті!')
        return redirect('complexes:home')

    return render(request, 'users/register.html')


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)

        if user:
            login(request, user)
            return redirect('complexes:home')
        else:
            messages.error(request, 'Логин немесе құпия сөз қате')

    return render(request, 'users/login.html')


def logout_view(request):
    logout(request)
    return redirect('complexes:home')


@login_required
def profile_view(request):
    context = {}
    if request.user.is_buyer():
        from complexes.models import Application, CommercialApplication
        applications = Application.objects.filter(user=request.user).select_related('apartment__complex')
        commercial_apps = CommercialApplication.objects.filter(user=request.user).select_related('space__complex')
        context['applications'] = applications
        context['commercial_apps'] = commercial_apps

    if request.user.is_developer():
        from complexes.models import Application, CommercialApplication
        profile = request.user.developer_profile
        page_apt = request.GET.get('page_apt', 1)
        page_com = request.GET.get('page_com', 1)

        from django.core.paginator import Paginator
        apt_qs = Application.objects.filter(
            apartment__complex__developer=profile
        ).select_related('user', 'apartment__complex').order_by('-created_at')
        com_qs = CommercialApplication.objects.filter(
            space__complex__developer=profile
        ).select_related('user', 'space__complex').order_by('-created_at')

        context['apt_applications'] = Paginator(apt_qs, 20).get_page(page_apt)
        context['commercial_applications'] = Paginator(com_qs, 20).get_page(page_com)

    return render(request, 'users/profile.html', context)


@login_required
def developer_dashboard(request):
    if not request.user.is_developer():
        return redirect('complexes:home')

    from complexes.models import Application, CommercialApplication

    profile = request.user.developer_profile
    complexes = profile.complexes.all().prefetch_related('apartments')

    total_apartments = sum(c.apartments.count() for c in complexes)
    sold_apartments = sum(c.apartments.filter(status='sold').count() for c in complexes)
    free_apartments = sum(c.apartments.filter(status='free').count() for c in complexes)
    total_applications = (
        Application.objects.filter(apartment__complex__developer=profile).count() +
        CommercialApplication.objects.filter(space__complex__developer=profile).count()
    )

    context = {
        'profile': profile,
        'complexes': complexes,
        'total_apartments': total_apartments,
        'sold_apartments': sold_apartments,
        'free_apartments': free_apartments,
        'total_applications': total_applications,
    }
    return render(request, 'users/developer_dashboard.html', context)


def forgot_password(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        try:
            user = CustomUser.objects.get(username=username)
            token = str(uuid.uuid4())
            cache.set(f'reset_{token}', user.pk, timeout=3600)

            reset_link = request.build_absolute_uri(f'/users/reset-password/{token}/')

            send_mail_to_user(
                username=user.username,
                subject='🔐 Құпия сөзді қалпына келтіру',
                body=f"""Сәлеметсіз бе, {user.first_name or user.username}!

Сіз құпия сөзді қалпына келтіру сұрауын жібердіңіз.

Құпия сөзді қалпына келтіру үшін төмендегі сілтемені басыңыз:

{reset_link}

Бұл сілтеме 1 сағат бойы жарамды.

Егер сіз бұл сұрауды жібермесеңіз, хатты елемеңіз.

ЖК Платформасы команда
noreply@vmail.com""",
                from_name='ЖК Платформасы'
            )
            messages.success(request, f'Хат {user.username}@vmail.com поштасына жіберілді!')
            return redirect('users:login')

        except CustomUser.DoesNotExist:
            messages.error(request, 'Бұл пайдаланушы табылмады')

    return render(request, 'users/forgot_password.html')


def reset_password(request, token):
    user_pk = cache.get(f'reset_{token}')
    if not user_pk:
        messages.error(request, 'Сілтеме жарамсыз немесе мерзімі өтіп кетті')
        return redirect('users:login')

    if request.method == 'POST':
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')

        if password1 != password2:
            messages.error(request, 'Құпия сөздер сәйкес келмейді')
            return render(request, 'users/reset_password.html', {'token': token})

        if len(password1) < 6:
            messages.error(request, 'Құпия сөз кемінде 6 символдан тұруы керек')
            return render(request, 'users/reset_password.html', {'token': token})

        user = CustomUser.objects.get(pk=user_pk)
        user.set_password(password1)
        user.save()
        cache.delete(f'reset_{token}')
        messages.success(request, 'Құпия сөз сәтті өзгертілді!')
        return redirect('users:login')

    return render(request, 'users/reset_password.html', {'token': token})