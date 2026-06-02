from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Avg, Count
from django.http import JsonResponse
from .egov import get_egov_data
from .kaspi import get_kaspi_data, calculate_mortgage
from mail.views import send_mail_to_user
from .models import ResidentialComplex, Apartment, Application, Favorite, SocialProgram, MortgageCalculation, CommercialSpace, CommercialApplication, BUSINESS_TYPES, BUSINESS_SIZE_MAP, BUSINESS_DISCOUNTS


def home(request):
    complexes = ResidentialComplex.objects.all().prefetch_related('photos')[:6]
    total_complexes = ResidentialComplex.objects.count()
    total_apartments = Apartment.objects.count()
    total_sold = Apartment.objects.filter(status='sold').count()
    context = {
        'complexes': complexes,
        'total_complexes': total_complexes,
        'total_apartments': total_apartments,
        'total_sold': total_sold,
    }
    return render(request, 'complexes/home.html', context)


def catalog(request):
    complexes = ResidentialComplex.objects.all().prefetch_related('photos', 'apartments')

    city = request.GET.get('city')
    status = request.GET.get('status')
    price_min = request.GET.get('price_min')
    price_max = request.GET.get('price_max')

    if city:
        complexes = complexes.filter(city__icontains=city)
    if status:
        complexes = complexes.filter(status=status)
    if price_min:
        complexes = complexes.filter(apartments__price__gte=price_min).distinct()
    if price_max:
        complexes = complexes.filter(apartments__price__lte=price_max).distinct()

    paginator = Paginator(complexes, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'complexes': page_obj,
        'page_obj': page_obj,
        'city': city or '',
        'status': status or '',
        'price_min': price_min or '',
        'price_max': price_max or '',
    }
    return render(request, 'complexes/catalog.html', context)


def complex_detail(request, pk):
    complex = get_object_or_404(ResidentialComplex, pk=pk)
    apartments_qs = complex.apartments.all()
    reviews = complex.reviews.all().select_related('user')
    avg_rating = reviews.aggregate(Avg('rating'))['rating__avg']
    is_favorite = False
    if request.user.is_authenticated:
        is_favorite = Favorite.objects.filter(user=request.user, complex=complex).exists()
    apt_paginator = Paginator(apartments_qs, 50)
    apt_page = request.GET.get('page')
    apartments = apt_paginator.get_page(apt_page)

    context = {
        'complex': complex,
        'apartments': apartments,
        'apt_page_obj': apartments,
        'reviews': reviews,
        'avg_rating': avg_rating,
        'is_favorite': is_favorite,
    }
    return render(request, 'complexes/complex_detail.html', context)


def apartment_detail(request, pk):
    apartment = get_object_or_404(Apartment, pk=pk)
    social_programs = SocialProgram.objects.all()
    context = {
        'apartment': apartment,
        'social_programs': social_programs,
    }
    return render(request, 'complexes/apartment_detail.html', context)


@login_required
def apply(request, pk):
    apartment = get_object_or_404(Apartment, pk=pk)

    if request.method == 'POST':
        application_type = request.POST.get('application_type')
        social_program_id = request.POST.get('social_program')
        comment = request.POST.get('comment', '')

        if Application.objects.filter(user=request.user, apartment=apartment, status='pending').exists():
            messages.error(request, 'Сіз бұл пәтерге өтінім бердіңіз')
            return redirect('complexes:apartment_detail', pk=pk)

        application = Application.objects.create(
            user=request.user,
            apartment=apartment,
            application_type=application_type,
            comment=comment,
        )

        if application_type == 'social' and social_program_id:
            application.social_program_id = social_program_id
            application.save()

        if application_type == 'mortgage':
            down_payment = request.POST.get('down_payment')
            term_years = request.POST.get('term_years')
            interest_rate = request.POST.get('interest_rate')
            if down_payment and term_years and interest_rate:
                principal = float(apartment.price) - float(down_payment)
                monthly_rate = float(interest_rate) / 100 / 12
                n = int(term_years) * 12
                monthly_payment = principal * (monthly_rate * (1 + monthly_rate) ** n) / ((1 + monthly_rate) ** n - 1)
                MortgageCalculation.objects.create(
                    user=request.user,
                    apartment=apartment,
                    down_payment=down_payment,
                    term_years=term_years,
                    interest_rate=interest_rate,
                    monthly_payment=round(monthly_payment, 2)
                )

        apartment.status = 'booked'
        apartment.save()
        messages.success(request, 'Өтінім сәтті берілді!')

        # Застройщикке хат жіберу
        try:
            developer_user = apartment.complex.developer.user
            app_label = dict(Application.TYPE_CHOICES).get(application_type, application_type)
            send_mail_to_user(
                username=developer_user.username,
                subject=f'📋 Жаңа өтінім: {apartment.complex.name}',
                body=f"""Жаңа өтінім келді!

🏢 ЖК: {apartment.complex.name}
🏠 Пәтер: {apartment.get_apartment_type_display()} — {apartment.area} м², {apartment.floor}-қабат
💰 Баға: {apartment.price:,} ₸
📋 Өтінім түрі: {app_label}
👤 Сатып алушы: {request.user.last_name} {request.user.first_name} (@{request.user.username})
📞 Телефон: {request.user.phone or '—'}

Өтінімді қарау үшін дашбордқа кіріңіз.

ЖК Платформасы"""
            )
        except Exception:
            pass

        return redirect('users:profile')

    return redirect('complexes:apartment_detail', pk=pk)


@login_required
def favorites(request):
    favs = Favorite.objects.filter(user=request.user).select_related('complex')
    return render(request, 'complexes/favorites.html', {'favorites': favs})


@login_required
def add_favorite(request, pk):
    complex = get_object_or_404(ResidentialComplex, pk=pk)
    fav, created = Favorite.objects.get_or_create(user=request.user, complex=complex)
    if not created:
        fav.delete()
        messages.info(request, 'Таңдаулылардан өшірілді')
    else:
        messages.success(request, 'Таңдаулыларға қосылды')
    return redirect('complexes:complex_detail', pk=pk)


def check_iin(request):
    if request.method == 'POST':
        import json
        data = json.loads(request.body)
        iin = data.get('iin', '').strip()

        if len(iin) != 12 or not iin.isdigit():
            return JsonResponse({'success': False, 'error': 'ИИН 12 цифрдан тұруы керек'})

        profile_user = request.user if (request.user.is_authenticated and request.user.iin == iin) else None
        egov = get_egov_data(iin, user=profile_user)
        kaspi = get_kaspi_data(iin)

        # Соц бағдарламаны автоматты анықтау
        auto_program = None
        if egov['social_program']:
            try:
                program = SocialProgram.objects.get(name=egov['social_program'], is_active=True)
                auto_program = {
                    'id': program.id,
                    'name': program.name,
                    'type': program.program_type,
                    'interest_rate': program.interest_rate,
                    'state_covers_percent': program.state_covers_percent,
                    'description': program.description,
                }
            except SocialProgram.DoesNotExist:
                pass

        return JsonResponse({
            'success': True,
            'egov': egov,
            'kaspi': kaspi,
            'auto_program': auto_program,
        })

    return JsonResponse({'success': False, 'error': 'POST сұраныс қажет'})


def mortgage_calculator(request, pk):
    apartment = get_object_or_404(Apartment, pk=pk)
    social_programs = SocialProgram.objects.filter(is_active=True)
    return render(request, 'complexes/mortgage_calculator.html', {
        'apartment': apartment,
        'social_programs': social_programs,
    })


def commercial_catalog(request):
    spaces = CommercialSpace.objects.filter(status='free').select_related('complex', 'block')

    city = request.GET.get('city', '')
    size = request.GET.get('size', '')
    business_type = request.GET.get('business_type', '')

    if city:
        spaces = spaces.filter(complex__city__icontains=city)
    if size:
        spaces = spaces.filter(size_category=size)
    if business_type:
        needed_size = BUSINESS_SIZE_MAP.get(business_type)
        if needed_size:
            spaces = spaces.filter(size_category=needed_size)

    paginator = Paginator(spaces, 30)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'spaces': page_obj,
        'page_obj': page_obj,
        'business_types': BUSINESS_TYPES,
        'city': city,
        'size': size,
        'business_type': business_type,
        'total': paginator.count,
    }
    return render(request, 'complexes/commercial_catalog.html', context)


def commercial_detail(request, pk):
    space = get_object_or_404(CommercialSpace, pk=pk)
    business_types = BUSINESS_TYPES
    return render(request, 'complexes/commercial_detail.html', {
        'space': space,
        'business_types': business_types,
        'business_size_map': BUSINESS_SIZE_MAP,
        'discounts': BUSINESS_DISCOUNTS,
    })


@login_required
def commercial_apply(request, pk):
    space = get_object_or_404(CommercialSpace, pk=pk)

    if request.method == 'POST':
        business_type = request.POST.get('business_type')
        application_type = request.POST.get('application_type')
        business_name = request.POST.get('business_name')
        bin_iin = request.POST.get('bin_iin')
        comment = request.POST.get('comment', '')

        discount = BUSINESS_DISCOUNTS.get(business_type, 0)
        if application_type == 'buy':
            final_price = float(space.price) * (1 - discount / 100)
        else:
            final_price = float(space.monthly_rent or space.price * 0.005) * (1 - discount / 100)

        CommercialApplication.objects.create(
            user=request.user,
            space=space,
            business_type=business_type,
            application_type=application_type,
            business_name=business_name,
            bin_iin=bin_iin,
            comment=comment,
            discount_percent=discount,
            final_price=round(final_price, 2),
        )

        space.status = 'booked'
        space.save()

        business_label = dict(BUSINESS_TYPES).get(business_type, business_type)
        app_label = 'Сатып алу' if application_type == 'buy' else 'Жалға алу'

        # Пайдаланушыға хат
        try:
            send_mail_to_user(
                username=request.user.username,
                subject='✅ Коммерциялық үй-жай өтінімі қабылданды',
                body=f"""Сәлеметсіз бе, {request.user.first_name or request.user.username}!

Сіздің өтінімізіз қабылданды.

📍 ЖК: {space.complex.name}
📐 Ауданы: {space.area} м²
🏢 Бизнес түрі: {business_label}
📋 Өтінім түрі: {app_label}
🏪 Бизнес атауы: {business_name}
💰 Соңғы баға: {round(final_price):,} ₸
{'🎁 Жеңілдік: ' + str(discount) + '%' if discount > 0 else ''}

Застройщик жақын арада сізбен хабарласады.

ЖК Платформасы команда"""
            )
        except Exception:
            pass

        # Застройщикке хат
        try:
            developer_user = space.complex.developer.user
            send_mail_to_user(
                username=developer_user.username,
                subject=f'🏪 Жаңа коммерциялық өтінім: {space.complex.name}',
                body=f"""Жаңа коммерциялық өтінім келді!

        🏢 ЖК: {space.complex.name}
        📐 Үй-жай: {space.area} м² ({space.get_size_category_display()})
        🏪 Бизнес түрі: {business_label}
        📋 Өтінім түрі: {app_label}
        🏪 Бизнес атауы: {business_name}
        🔢 БИН/ИИН: {bin_iin}
        💰 Соңғы баға: {round(final_price):,} ₸
        👤 Өтініш беруші: {request.user.last_name} {request.user.first_name} (@{request.user.username})
        📞 Телефон: {getattr(request.user, 'phone', None) or '—'}

        ЖК Платформасы"""
            )
        except Exception as e:
            pass

        messages.success(request, 'Өтінім сәтті берілді! VMail поштаңызды тексеріңіз.')
        return redirect('users:profile')

    return redirect('complexes:commercial_detail', pk=pk)


def find_space(request):
    if request.method == 'POST':
        import json
        data = json.loads(request.body)
        business_type = data.get('business_type')
        complex_pk = data.get('complex_pk')

        needed_size = BUSINESS_SIZE_MAP.get(business_type)
        if not needed_size:
            return JsonResponse({'success': False, 'error': 'Бизнес түрі табылмады'})

        spaces = CommercialSpace.objects.filter(
            status='free',
            size_category=needed_size,
        )
        if complex_pk:
            spaces = spaces.filter(complex_id=complex_pk)

        spaces = spaces.select_related('complex')[:5]

        result = []
        for s in spaces:
            discount = BUSINESS_DISCOUNTS.get(business_type, 0)
            final_price = float(s.price) * (1 - discount / 100)
            result.append({
                'id': s.pk,
                'complex': s.complex.name,
                'area': s.area,
                'price': int(final_price),
                'monthly_rent': int(float(s.monthly_rent or 0)),
                'discount': discount,
                'size_category': s.get_size_category_display(),
            })

        return JsonResponse({'success': True, 'spaces': result})

    return JsonResponse({'success': False})

# ─── ЗАСТРОЙЩИК: УПРАВЛЕНИЕ ЗАЯВКАМИ ───────────────────────────────────────

@login_required
def developer_applications(request):
    if not request.user.is_developer():
        return redirect('complexes:home')

    profile = request.user.developer_profile

    apt_qs = Application.objects.filter(
        apartment__complex__developer=profile
    ).select_related('user', 'apartment__complex', 'social_program').order_by('-created_at')

    com_qs = CommercialApplication.objects.filter(
        space__complex__developer=profile
    ).select_related('user', 'space__complex').order_by('-created_at')

    # Фильтры
    status_filter = request.GET.get('status', '')
    apt_type = request.GET.get('type', 'apt')

    if status_filter:
        apt_qs = apt_qs.filter(status=status_filter)
        com_qs = com_qs.filter(status=status_filter)

    apt_paginator = Paginator(apt_qs, 15)
    com_paginator = Paginator(com_qs, 15)
    apt_page = apt_paginator.get_page(request.GET.get('page_apt', 1))
    com_page = com_paginator.get_page(request.GET.get('page_com', 1))

    context = {
        'profile': profile,
        'apt_applications': apt_page,
        'com_applications': com_page,
        'status_filter': status_filter,
        'apt_type': apt_type,
        'total_pending_apt': Application.objects.filter(apartment__complex__developer=profile, status='pending').count(),
        'total_pending_com': CommercialApplication.objects.filter(space__complex__developer=profile, status='pending').count(),
    }
    return render(request, 'users/developer_applications.html', context)


@login_required
def developer_application_detail(request, pk, app_type):
    if not request.user.is_developer():
        return redirect('complexes:home')

    profile = request.user.developer_profile

    if app_type == 'apt':
        app = get_object_or_404(
            Application,
            pk=pk,
            apartment__complex__developer=profile
        )
        buyer = app.user
        obj_info = {
            'type': 'apt',
            'label': f"{app.apartment.get_apartment_type_display()}, {app.apartment.area} м², {app.apartment.floor}-қабат",
            'complex': app.apartment.complex.name,
            'price': app.apartment.price,
            'app_type_label': app.get_application_type_display(),
            'social_program': app.social_program,
        }
    else:
        app = get_object_or_404(
            CommercialApplication,
            pk=pk,
            space__complex__developer=profile
        )
        buyer = app.user
        obj_info = {
            'type': 'com',
            'label': f"{app.space.area} м² ({app.space.get_size_category_display()})",
            'complex': app.space.complex.name,
            'price': app.final_price or app.space.price,
            'app_type_label': app.get_application_type_display(),
            'business_name': app.business_name,
            'business_type': app.get_business_type_display(),
            'bin_iin': app.bin_iin,
            'discount': app.discount_percent,
        }

    # Коммерциялық өтінімде — KGD деректері (БИН/ИИН бойынша бизнес)
    # Пәтер өтінімінде — eGov + Kaspi (жеке тұлға)
    egov_data = None
    kaspi_data = None
    kgd_data = None

    if app_type == 'com':
        from .kgd import get_kgd_data
        bin_iin = getattr(app, 'bin_iin', None)
        if bin_iin:
            kgd_data = get_kgd_data(
                bin_iin=bin_iin,
                business_name=getattr(app, 'business_name', None),
                business_type=getattr(app, 'business_type', None),
            )
    else:
        if buyer.iin:
            egov_data = get_egov_data(buyer.iin, user=buyer)
            kaspi_data = get_kaspi_data(buyer.iin)

    context = {
        'app': app,
        'app_type': app_type,
        'buyer': buyer,
        'obj_info': obj_info,
        'egov': egov_data,
        'kaspi': kaspi_data,
        'kgd': kgd_data,
    }
    return render(request, 'users/developer_application_detail.html', context)


@login_required
def developer_application_action(request, pk, app_type):
    if not request.user.is_developer() or request.method != 'POST':
        return redirect('complexes:home')

    profile = request.user.developer_profile
    action = request.POST.get('action')
    comment = request.POST.get('comment', '')

    if app_type == 'apt':
        app = get_object_or_404(Application, pk=pk, apartment__complex__developer=profile)
        buyer = app.user
        obj_name = f"{app.apartment.get_apartment_type_display()}, {app.apartment.area} м² — {app.apartment.complex.name}"
        space_obj = app.apartment
    else:
        app = get_object_or_404(CommercialApplication, pk=pk, space__complex__developer=profile)
        buyer = app.user
        obj_name = f"{app.space.area} м² — {app.space.complex.name}"
        space_obj = app.space

    old_status = app.status

    if action == 'approve':
        app.status = 'approved'
        if comment:
            app.comment = comment
        app.save()
        space_obj.status = 'booked'
        space_obj.save()
        subject = '✅ Өтінімізіз мақұлданды'
        body_status = 'МАҚҰЛДАНДЫ ✅'

    elif action == 'reject':
        app.status = 'rejected'
        app.comment = comment
        app.save()
        space_obj.status = 'free'
        space_obj.save()
        subject = '❌ Өтінімізіз қабылданбады'
        body_status = 'ҚАБЫЛДАНБАДЫ ❌'

    elif action == 'review':
        app.status = 'pending'
        app.comment = comment
        app.save()
        subject = '🔄 Өтінімізіз қайта қаралуда'
        body_status = 'ҚАЙТА ҚАРАЛУДА 🔄'

    elif action == 'complete':
        app.status = 'completed'
        if comment:
            app.comment = comment
        app.save()
        space_obj.status = 'sold'
        space_obj.save()
        subject = '🏠 Өтінімізіз аяқталды'
        body_status = 'АЯҚТАЛДЫ 🏠'

    else:
        messages.error(request, 'Белгісіз әрекет')
        return redirect('users:developer_application_detail', pk=pk, app_type=app_type)

    # Хат жіберу покупателю
    try:
        comment_line = f"\n💬 Застройщик пікірі: {comment}" if comment else ""
        send_mail_to_user(
            username=buyer.username,
            subject=subject,
            body=f"""Сәлеметсіз бе, {buyer.first_name or buyer.username}!

Сіздің өтінімізіздің мәртебесі өзгерді.

📋 Өтінім: {obj_name}
📌 Жаңа мәртебе: {body_status}{comment_line}

ЖК Платформасы"""
        )
    except Exception:
        pass

    action_labels = {
        'approve': 'мақұлданды',
        'reject': 'қабылданбады',
        'review': 'қайта қарауға жіберілді',
        'complete': 'аяқталды',
    }
    messages.success(request, f'Өтінім {action_labels.get(action, "өзгертілді")}!')
    return redirect('users:developer_applications')
