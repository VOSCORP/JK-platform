from django.shortcuts import render
from django.db.models import Count, Avg, Q
from complexes.models import Apartment, ResidentialComplex, Application, CommercialSpace, CommercialApplication
from users.models import DeveloperProfile
import json


def analytics_home(request):
    # ── Жалпы сандар ──────────────────────────────────────────
    total_complexes    = ResidentialComplex.objects.count()
    total_apartments   = Apartment.objects.count()
    free_count         = Apartment.objects.filter(status='free').count()
    booked_count       = Apartment.objects.filter(status='booked').count()
    sold_count         = Apartment.objects.filter(status='sold').count()
    total_applications = Application.objects.count()
    total_commercial   = CommercialSpace.objects.count()
    total_com_apps     = CommercialApplication.objects.count()

    # ── 1. Баға диапазоны бойынша пәтерлер (Bar) ──────────────
    price_ranges = [
        ('до 10 млн',   0,          10_000_000),
        ('10–20 млн',   10_000_000, 20_000_000),
        ('20–30 млн',   20_000_000, 30_000_000),
        ('30–50 млн',   30_000_000, 50_000_000),
        ('50–80 млн',   50_000_000, 80_000_000),
        ('80–100 млн',  80_000_000, 100_000_000),
        ('100 млн+',    100_000_000, 999_999_999),
    ]
    price_labels = [r[0] for r in price_ranges]
    price_counts = [Apartment.objects.filter(price__gte=r[1], price__lt=r[2]).count() for r in price_ranges]

    # ── 2. Сатып алу тәсілдері (Doughnut) ─────────────────────
    type_map = {'full': 'Толық төлем', 'mortgage': 'Ипотека', 'social': 'Әлеуметтік бағдарлама'}
    type_qs = Application.objects.values('application_type').annotate(count=Count('id'))
    type_labels = [type_map.get(t['application_type'], t['application_type']) for t in type_qs]
    type_counts = [t['count'] for t in type_qs]

    # ── 3. Пәтер мәртебесі (Bar) ──────────────────────────────
    # (free_count / booked_count / sold_count already computed)

    # ── 4. ЖК мәртебесі (Pie) ─────────────────────────────────
    status_map = {'building': 'Салынуда', 'ready': 'Тапсырылды', 'planned': 'Жоспарда'}
    complex_status_qs = ResidentialComplex.objects.values('status').annotate(count=Count('id'))
    complex_labels = [status_map.get(s['status'], s['status']) for s in complex_status_qs]
    complex_counts = [s['count'] for s in complex_status_qs]

    # ── 5. Пәтер түрі бойынша (Bar) ───────────────────────────
    apt_type_map = {'studio': 'Студия', '1': '1 бөлмелі', '2': '2 бөлмелі', '3': '3 бөлмелі', '4+': '4+ бөлмелі'}
    apt_type_order = ['studio', '1', '2', '3', '4+']
    apt_type_qs = {a['apartment_type']: a['count']
                   for a in Apartment.objects.values('apartment_type').annotate(count=Count('id'))}
    apt_type_labels = [apt_type_map[t] for t in apt_type_order]
    apt_type_counts = [apt_type_qs.get(t, 0) for t in apt_type_order]

    # ── 6. Ауданы бойынша пәтерлер (Bar) ──────────────────────
    area_ranges = [
        ('15–40 м²',  15,  40),
        ('40–60 м²',  40,  60),
        ('60–80 м²',  60,  80),
        ('80–100 м²', 80,  100),
        ('100–130 м²',100, 130),
        ('130+ м²',   130, 9999),
    ]
    area_labels = [r[0] for r in area_ranges]
    area_counts = [Apartment.objects.filter(area__gte=r[1], area__lt=r[2]).count() for r in area_ranges]

    # ── 7. Қабат бойынша пәтерлер (Bar) ──────────────────────
    floor_ranges = [
        ('1–3',   1,  4),
        ('4–6',   4,  7),
        ('7–10',  7,  11),
        ('11–15', 11, 16),
        ('16–20', 16, 21),
        ('21+',   21, 9999),
    ]
    floor_labels = [r[0] for r in floor_ranges]
    floor_counts = [Apartment.objects.filter(floor__gte=r[1], floor__lt=r[2]).count() for r in floor_ranges]

    # ── 8. Қала бойынша ЖК саны (Horizontal Bar) ─────────────
    city_qs = (ResidentialComplex.objects
               .values('city').annotate(count=Count('id'))
               .order_by('-count')[:15])
    city_labels = [c['city'] for c in city_qs]
    city_counts = [c['count'] for c in city_qs]

    # ── 9. Қала бойынша орташа пәтер бағасы (Bar) ────────────
    city_price_qs = (Apartment.objects
                     .values('complex__city')
                     .annotate(avg_price=Avg('price'))
                     .order_by('-avg_price')[:15])
    city_price_labels = [c['complex__city'] for c in city_price_qs]
    city_price_values = [round(float(c['avg_price'] or 0) / 1_000_000, 1) for c in city_price_qs]

    # ── 10. Коммерция өлшемі бойынша (Doughnut) ───────────────
    size_map = {'tiny': 'Өте кішкентай\n(15–30м²)', 'small': 'Кішкентай\n(30–60м²)',
                'medium': 'Орташа\n(60–120м²)', 'large': 'Үлкен\n(120–250м²)', 'xlarge': 'Өте үлкен\n(250+м²)'}
    com_size_qs = CommercialSpace.objects.values('size_category').annotate(count=Count('id'))
    com_size_labels = [size_map.get(s['size_category'], s['size_category']) for s in com_size_qs]
    com_size_counts = [s['count'] for s in com_size_qs]

    # ── 11. Коммерция мәртебесі (Pie) ─────────────────────────
    com_status_map = {'free': 'Бос', 'booked': 'Брондалған', 'sold': 'Сатылған', 'rented': 'Жалда'}
    com_status_qs = CommercialSpace.objects.values('status').annotate(count=Count('id'))
    com_status_labels = [com_status_map.get(s['status'], s['status']) for s in com_status_qs]
    com_status_counts = [s['count'] for s in com_status_qs]

    # ── 12. Медеу vs басқа аудандар орташа коммерция бағасы ───
    medeu_avg = CommercialSpace.objects.filter(
        complex__city='Алматы', complex__district='Медеу'
    ).aggregate(avg=Avg('price'))['avg'] or 0
    other_avg = CommercialSpace.objects.exclude(
        complex__city='Алматы', complex__district='Медеу'
    ).aggregate(avg=Avg('price'))['avg'] or 0
    district_price_labels = ['Медеу (Алматы)', 'Басқа аудандар']
    district_price_values = [round(float(medeu_avg) / 1_000_000, 1), round(float(other_avg) / 1_000_000, 1)]

    # ── 13. Застройщик бойынша сатылған пәтер топ-10 (Horizontal Bar) ──
    devs = (DeveloperProfile.objects
            .annotate(sold=Count('complexes__apartments', filter=Q(complexes__apartments__status='sold')))
            .order_by('-sold')[:10])
    dev_labels = [d.company_name for d in devs]
    dev_sold   = [d.sold for d in devs]

    # ── 14. Застройщик үлесі (Pie топ-10) ─────────────────────
    total_sold_all = sum(dev_sold) or 1
    dev_shares = [round(s / total_sold_all * 100, 1) for s in dev_sold]

    # ── 15. Айлар бойынша өтінімдер (Line) ────────────────────
    from django.db.models.functions import TruncMonth
    monthly_apt = (Application.objects
                   .annotate(month=TruncMonth('created_at'))
                   .values('month').annotate(count=Count('id'))
                   .order_by('month')[:12])
    monthly_com = (CommercialApplication.objects
                   .annotate(month=TruncMonth('created_at'))
                   .values('month').annotate(count=Count('id'))
                   .order_by('month')[:12])

    month_names = {1:'Қаң',2:'Ақп',3:'Нау',4:'Сәу',5:'Мам',6:'Мау',
                   7:'Шіл',8:'Там',9:'Қыр',10:'Қаз',11:'Қар',12:'Жел'}

    apt_monthly_labels  = [month_names.get(m['month'].month, '') + f" '{str(m['month'].year)[2:]}" for m in monthly_apt]
    apt_monthly_counts  = [m['count'] for m in monthly_apt]
    com_monthly_labels  = [month_names.get(m['month'].month, '') + f" '{str(m['month'].year)[2:]}" for m in monthly_com]
    com_monthly_counts  = [m['count'] for m in monthly_com]

    context = {
        # жалпы
        'total_complexes': total_complexes, 'total_apartments': total_apartments,
        'free_count': free_count, 'booked_count': booked_count, 'sold_count': sold_count,
        'total_applications': total_applications, 'total_commercial': total_commercial,
        'total_com_apps': total_com_apps,
        # chart data (json-safe)
        'price_labels':          json.dumps(price_labels,          ensure_ascii=False),
        'price_counts':          json.dumps(price_counts),
        'type_labels':           json.dumps(type_labels,           ensure_ascii=False),
        'type_counts':           json.dumps(type_counts),
        'free_count_js':         free_count,
        'booked_count_js':       booked_count,
        'sold_count_js':         sold_count,
        'complex_labels':        json.dumps(complex_labels,        ensure_ascii=False),
        'complex_counts':        json.dumps(complex_counts),
        'apt_type_labels':       json.dumps(apt_type_labels,       ensure_ascii=False),
        'apt_type_counts':       json.dumps(apt_type_counts),
        'area_labels':           json.dumps(area_labels,           ensure_ascii=False),
        'area_counts':           json.dumps(area_counts),
        'floor_labels':          json.dumps(floor_labels,          ensure_ascii=False),
        'floor_counts':          json.dumps(floor_counts),
        'city_labels':           json.dumps(city_labels,           ensure_ascii=False),
        'city_counts':           json.dumps(city_counts),
        'city_price_labels':     json.dumps(city_price_labels,     ensure_ascii=False),
        'city_price_values':     json.dumps(city_price_values),
        'com_size_labels':       json.dumps(com_size_labels,       ensure_ascii=False),
        'com_size_counts':       json.dumps(com_size_counts),
        'com_status_labels':     json.dumps(com_status_labels,     ensure_ascii=False),
        'com_status_counts':     json.dumps(com_status_counts),
        'district_price_labels': json.dumps(district_price_labels, ensure_ascii=False),
        'district_price_values': json.dumps(district_price_values),
        'dev_labels':            json.dumps(dev_labels,            ensure_ascii=False),
        'dev_sold':              json.dumps(dev_sold),
        'dev_shares':            json.dumps(dev_shares),
        'apt_monthly_labels':    json.dumps(apt_monthly_labels,    ensure_ascii=False),
        'apt_monthly_counts':    json.dumps(apt_monthly_counts),
        'com_monthly_labels':    json.dumps(com_monthly_labels,    ensure_ascii=False),
        'com_monthly_counts':    json.dumps(com_monthly_counts),
    }
    return render(request, 'analytics/home.html', context)


def monopoly(request):
    from django.db.models import Q as DQ
    developers = DeveloperProfile.objects.annotate(
        total_apartments=Count('complexes__apartments'),
        sold_apartments=Count('complexes__apartments', filter=DQ(complexes__apartments__status='sold')),
        total_complexes=Count('complexes'),
    ).order_by('-sold_apartments')

    total_sold = sum(d.sold_apartments for d in developers)

    developer_data = []
    for d in developers:
        share = round((d.sold_apartments / total_sold * 100), 1) if total_sold > 0 else 0
        developer_data.append({
            'name': d.company_name,
            'total_apartments': d.total_apartments,
            'sold_apartments': d.sold_apartments,
            'total_complexes': d.total_complexes,
            'share': share,
        })

    context = {
        'developer_data': developer_data,
        'total_sold': total_sold,
        'labels': json.dumps([d['name'] for d in developer_data[:10]], ensure_ascii=False),
        'shares': json.dumps([d['share'] for d in developer_data[:10]]),
    }
    return render(request, 'analytics/monopoly.html', context)
