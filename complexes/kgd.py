import random

COMPANY_TYPES = ['ТОО', 'АҚ', 'ЖШС', 'ЖАҚ', 'МКБ']

# ── Бизнес түріне сәйкес қызмет атаулары ──────────────────────────────────────
ACTIVITY_BY_BUSINESS_TYPE = {
    'pvz': [
        'Ozon', 'Wildberries', 'Teez', 'JanaPost', 'СДЭК',
        'Пункт выдачи Ozon', 'Пункт выдачи Wildberries',
    ],
    'grocery': [
        'Азық-түлік дүкені', 'Супермаркет', 'Мини-маркет',
        'Продуктовый магазин', 'Фермерлік өнімдер дүкені',
    ],
    'weapons': [
        'Қару-жарақ дүкені', 'Аңшылық дүкені', 'Спорттық қарулар',
        'Охотничий магазин',
    ],
    'auto': [
        'Автосервис', 'СТО', 'Шиномонтаж', 'Автомойка',
        'Детейлинг', 'Авторемонт', 'Car service',
    ],
    'nightclub': [
        'Түнгі клуб', 'Nightclub', 'Бар', 'Lounge bar',
        'Развлекательный клуб',
    ],
    'paintball': [
        'Пейнтбол клубы', 'Лазертаг клубы', 'Paintball club',
        'Страйкбол клубы',
    ],
    'restaurant': [
        'Мейрамхана', 'Ресторан', 'Кафе', 'Bistro',
        'Столовая', 'Тамақтандыру орны',
    ],
    'doner': [
        'Донер', 'Самса', 'Шаурма', 'Fast food',
        'Фастфуд нүктесі', 'Дүкен-асхана',
    ],
    'office': [
        'Офис', 'Коворкинг', 'Бизнес-орталық',
        'Офистік кеңістік', 'Shared office',
    ],
    'retail': [
        'Бөлшек сауда', 'Сату бөлімі', 'Магазин',
        'Retail дүкені', 'Торговая точка',
    ],
    'bank': [
        'Банктік қызметтер (акционерлік қоғам)',
        'Несиелеу және депозиттік қызметтер',
        'Қаржылық делдалдық қызметтер',
        'Акционерлік коммерциялық банк',
        'Тұтынушылық несиелеу қызметтері',
        'Заңды тұлғаларға қаржылық қызмет',
        'Төлем жүйелері және карт қызметтері',
    ],
    'clinic': [
        'Стоматология', 'Поликлиника', 'Клиника',
        'Медициналық орталық', 'Емхана', 'Дантист',
        'Стоматологиялық кабинет', 'Жеке дәрігерхана',
    ],
    'stationery': [
        'Канцелярия', 'Кеңсе тауарлары дүкені',
        'Учебные принадлежности', 'Типография',
    ],
    'gaming': [
        'Ойын клубы', 'Компьютерный клуб', 'Gaming cafe',
        'PlayStation клубы', 'VR клубы',
    ],
    'hostel': [
        'Хостел', 'Мини-қонақ үй', 'Hostel',
        'Гостиница', 'Апарт-отель',
    ],
}

# Жалпы fallback тізімі
ACTIVITIES_DEFAULT = [
    'Бөлшек сауда', 'Тамақтандыру қызметтері', 'IT-қызметтері',
    'Құрылыс жұмыстары', 'Жылжымайтын мүлік операциялары',
    'Логистика және тасымалдау', 'Медициналық қызметтер',
    'Білім беру қызметтері', 'Өндіріс', 'Консалтинг',
    'Жарнама қызметтері', 'Автосервис', 'Тазалық қызметтері',
]

# ── Бизнес түріне сәйкес тендер атаулары ──────────────────────────────────────
TENDERS_BY_BUSINESS_TYPE = {
    'pvz': [
        'Мемлекеттік мекемелерге жеткізу қызметтері (пакеттер)',
        'Коммерциялық жүк тасымалдау тендері',
        'Логистикалық қызмет тендері',
        'Пошталық жеткізу тендері',
        'Соңғы миль жеткізу шарты',
    ],
    'grocery': [
        'Мектепке азық-түлік жеткізу',
        'Балабақшаға тамақ жеткізу',
        'Мемлекеттік мекемеге азық-түлік жеткізу',
        'Азық-түлік өнімдерін жеткізу тендері',
    ],
    'auto': [
        'Мемлекеттік автокөліктерді жөндеу',
        'Жедел жәрдем автокөлік сервисі',
        'Мемлекеттік мекеме үшін автокөлік қызметтері',
        'Автопарк техникалық қызмет тендері',
    ],
    'clinic': [
        'Мемлекеттік медициналық жабдықтар жеткізу',
        'МСАК медициналық қызметтері тендері',
        'Аурухана жабдықтарын жеткізу',
        'Медициналық материалдар жеткізу',
        'Стоматологиялық жабдықтар тендері',
    ],
    'office': [
        'Мемлекеттік мекеме үшін жалдау қызметтері',
        'Коворкинг кеңістіктерін ұсыну тендері',
        'IT-инфрақұрылым орнату',
        'Офис жабдықтары жеткізу',
    ],
    'bank': [
        'Мемлекеттік қаржылық қызметтер тендері',
        'Мемлекеттік мекеме карт қызметтері',
        'Коммуналдық төлемдер инфрақұрылымы',
        'Мемлекеттік бағдарлама несиелеу тендері',
    ],
    'retail': [
        'Мемлекеттік мекемелерге жиһаз жеткізу',
        'Канцелярия жеткізу тендері',
        'Сауда инфрақұрылымы тендері',
        'Мемлекеттік мекемеге тауар жеткізу',
    ],
    'restaurant': [
        'Мемлекеттік мекемеге тамақтандыру',
        'Мектеп асханасы тендері',
        'Корпоративтік тамақтандыру қызметтері',
        'Мемлекеттік іс-шараларға тамақтандыру',
    ],
    'stationery': [
        'Мектепке оқулықтар жеткізу',
        'Мемлекеттік мекемеге канцелярия жеткізу',
        'Баспа қызметтері тендері',
        'Оқу-əдістемелік материалдар жеткізу',
    ],
}

# Жалпы тендерлер (fallback)
TENDER_NAMES_DEFAULT = [
    'Мемлекеттік мекемелерге жиһаз жеткізу',
    'Жол жөндеу жұмыстары (2024)',
    'Медициналық жабдықтар жеткізу',
    'IT-инфрақұрылым орнату',
    'Мектепке оқулықтар жеткізу',
    'Коммуналдық қызметтер',
    'Азық-түлік жеткізу мектептерге',
    'Балабақша жөндеу жұмыстары',
    'Аурухана жабдықтарын жеткізу',
    'Мемлекеттік мекеме үшін автокөлік жалдау',
    'Байланыс қызметтерін ұсыну',
    'Қала абаттандыру жұмыстары',
]

VIOLATIONS = [
    'Салық берешегі бойынша хабарлама (2022)',
    'Декларацияны кешіктіріп тапсыру (2021)',
    'Жұмыс берушінің жарнасын толық төлемеу (2023)',
    'ҚҚС есептілігінде қателер (2022)',
    'Тексеру барысында айыппұл (2020)',
]

PROPERTY_ITEMS = [
    ('Пәтер', 'Алматы қ., Бостандық ауданы', '2-бөлмелі'),
    ('Пәтер', 'Астана қ., Есіл ауданы', '3-бөлмелі'),
    ('Үй', 'Алматы облысы, Қарасай ауданы', '200 м²'),
    ('Коттедж', 'Алматы, Бутаковка шатқалы', '350 м²'),
    ('Жер учаскесі', 'Алматы облысы', '10 сотық'),
    ('Автокөлік', 'Toyota Land Cruiser 200', '2021 жыл'),
    ('Автокөлік', 'Lexus LX 570', '2020 жыл'),
    ('Автокөлік', 'Tesla Model 3', '2023 жыл'),
    ('Автокөлік', 'Mercedes-Benz G-Class', '2022 жыл'),
    ('Яхта / Қайық', 'Моторлы қайық Yamaha', '2019 жыл'),
    ('Коммерциялық үй-жай', 'Алматы, Алмалы ауданы', '85 м²'),
]

# ── Бизнес түрін нормализациялау ──────────────────────────────────────────────
# Фронтеңнен келетін мәнді ішкі кілтке айналдыру
BUSINESS_TYPE_MAP = {
    # ПВЗ
    'pvz': 'pvz',
    'пвз': 'pvz',
    'ozon': 'pvz',
    'wildberries': 'pvz',
    'janapost': 'pvz',
    'teez': 'pvz',
    'сдэк': 'pvz',
    # Азық-түлік
    'grocery': 'grocery',
    'азық-түлік дүкені': 'grocery',
    'азық': 'grocery',
    # Қару
    'weapons': 'weapons',
    'қару-жарақ дүкені': 'weapons',
    'қару': 'weapons',
    # Авто
    'auto': 'auto',
    'сто': 'auto',
    'автосервис': 'auto',
    'сто / автосервис': 'auto',
    # Түнгі клуб
    'nightclub': 'nightclub',
    'түнгі клуб': 'nightclub',
    # Пейнтбол
    'paintball': 'paintball',
    'пейнтбол клубы': 'paintball',
    # Мейрамхана
    'restaurant': 'restaurant',
    'мейрамхана': 'restaurant',
    # Донер/Самса
    'doner': 'doner',
    'донер / самса нүктесі': 'doner',
    'донер': 'doner',
    # Офис
    'office': 'office',
    'офис / коворкинг': 'office',
    'офис': 'office',
    # Сату
    'retail': 'retail',
    'сату бөлімі': 'retail',
    # Банк
    'bank': 'bank',
    'банк': 'bank',
    # Клиника
    'clinic': 'clinic',
    'емхана / стоматология / клиника': 'clinic',
    'емхана': 'clinic',
    'стоматология': 'clinic',
    # Канцелярия
    'stationery': 'stationery',
    'канцелярия': 'stationery',
    # Ойын клубы
    'gaming': 'gaming',
    'ойын клубы': 'gaming',
    # Хостел
    'hostel': 'hostel',
    'хостел': 'hostel',
}


def normalize_business_type(raw: str) -> str:
    """Фронтеңнен келген business_type мәнін ішкі кілтке айналдыру."""
    if not raw:
        return ''
    return BUSINESS_TYPE_MAP.get(raw.lower().strip(), '')


def get_kgd_data(bin_iin: str, business_name: str = None, business_type: str = None) -> dict:
    """
    КГД МҚМ базасынан БИН/ИИН бойынша деректер алу (имитация).

    Параметрлер:
        bin_iin       — БИН немесе ИИН
        business_name — Заявкадан алынған бизнес атауы (CommercialApplication.business_name)
        business_type — Заявкадан алынған бизнес түрі (CommercialApplication.business_type),
                        мысалы: 'pvz', 'clinic', 'restaurant' және т.б.
    """
    seed = int(bin_iin[:9]) if bin_iin.isdigit() and len(bin_iin) == 12 else hash(bin_iin)
    rng = random.Random(seed + 77)

    is_ip = len(bin_iin) == 12 and bin_iin.isdigit() and int(bin_iin[4]) in (1, 2, 3)
    is_too = not is_ip

    # Бизнес түрін нормализациялау
    btype = normalize_business_type(business_type or '')

    # Тіркелу жылы
    reg_year = rng.randint(2005, 2023)
    years_active = 2026 - reg_year

    # Компания атауы — заявкадан алынады, болмаса рандом
    if is_too:
        org_type = rng.choice(COMPANY_TYPES)
        company_suffixes = [
            'Строй Сервис', 'Бизнес Плюс', 'Нұр Трейд', 'Алматы Груп',
            'Технологии Будущего', 'Қазақ Бизнес', 'Стандарт Плюс',
            'Алтын Дала', 'Прайм Солюшн', 'Успех KZ',
        ]
        company_name = business_name if business_name else f'{org_type} «{rng.choice(company_suffixes)}»'
    else:
        company_name = business_name if business_name else 'Жеке кәсіпкер (ИП)'
        org_type = 'ЖК'

    # Негізгі қызмет — бизнес түріне сәйкес рандом таңдалады
    activity_pool = ACTIVITY_BY_BUSINESS_TYPE.get(btype, ACTIVITIES_DEFAULT)
    main_activity = rng.choice(activity_pool)

    # Қызметкерлер саны
    if is_too:
        employees = rng.randint(3, 150)
    else:
        employees = rng.randint(1, 15)

    # Жылдық айналым (тг)
    turnover_ranges = {
        True: (5_000_000, 500_000_000),   # ТОО
        False: (1_000_000, 50_000_000),    # ИП
    }
    min_t, max_t = turnover_ranges[is_too]
    annual_turnover = rng.randint(min_t // 1_000_000, max_t // 1_000_000) * 1_000_000

    # ҚҚС төлеушісі
    is_vat_payer = annual_turnover >= 20_000_000 or (is_too and rng.random() < 0.6)

    # Салық режимі
    if is_vat_payer:
        tax_regime = 'Жалпы режим (ҚҚС төлеушісі)'
    elif annual_turnover < 10_000_000:
        tax_regime = 'Арнайы режим — патент'
    else:
        tax_regime = 'Арнайы режим — жеңілдетілген декларация'

    # 270.00 декларациясы
    declaration_270 = {
        'submitted': rng.random() < 0.85,
        'year': 2025,
        'on_time': rng.random() < 0.80,
        'amount_paid': rng.randint(100_000, 5_000_000) if rng.random() < 0.85 else 0,
    }

    # Салық берешегі
    has_tax_debt = rng.random() < 0.15
    tax_debt_amount = rng.randint(50_000, 3_000_000) if has_tax_debt else 0

    # Уақытылы төлем тарихы
    payment_on_time_percent = rng.randint(60, 100) if not has_tax_debt else rng.randint(30, 70)

    # Тендерлер — бизнес түріне сәйкес пул таңдалады
    tender_pool_all = TENDERS_BY_BUSINESS_TYPE.get(btype, TENDER_NAMES_DEFAULT)
    participated_in_tender = rng.random() < 0.35
    tenders = []
    if participated_in_tender:
        count = rng.randint(1, 4)
        selected = rng.sample(tender_pool_all, min(count, len(tender_pool_all)))
        for t_name in selected:
            t_year = rng.randint(2019, 2025)
            t_won = rng.random() < 0.4
            t_amount = rng.randint(1_000_000, 50_000_000)
            tenders.append({
                'name': t_name,
                'year': t_year,
                'won': t_won,
                'amount': t_amount,
            })

    # Тарих / бұрынғы бұзушылықтар
    has_violations = rng.random() < 0.20
    violations = []
    if has_violations:
        count = rng.randint(1, 2)
        violations = rng.sample(VIOLATIONS, min(count, len(VIOLATIONS)))

    # Банкроттық / тарату тарихы
    had_bankruptcy = rng.random() < 0.04
    is_blacklisted = has_tax_debt and rng.random() < 0.3

    # Госслужащий ба?
    is_civil_servant = rng.random() < 0.07

    # Мүлік тізімі
    property_count = rng.randint(1, 5) if annual_turnover > 20_000_000 else rng.randint(0, 3)
    properties = []
    if property_count > 0:
        pool = rng.sample(PROPERTY_ITEMS, min(property_count, len(PROPERTY_ITEMS)))
        for p_type, p_address, p_detail in pool:
            properties.append({
                'type': p_type,
                'address': p_address,
                'detail': p_detail,
            })

    # Жалпы бағалау (риск деңгейі)
    risk_score = 100
    if has_tax_debt:
        risk_score -= 30
    if is_blacklisted:
        risk_score -= 25
    if has_violations:
        risk_score -= 15
    if had_bankruptcy:
        risk_score -= 20
    if not declaration_270['submitted']:
        risk_score -= 10
    if not declaration_270['on_time']:
        risk_score -= 5
    if payment_on_time_percent < 70:
        risk_score -= 10
    if is_civil_servant:
        risk_score -= 10
    risk_score = max(0, min(100, risk_score))

    if risk_score >= 80:
        risk_level = 'low'
        risk_label = 'Төмен тәуекел'
    elif risk_score >= 55:
        risk_level = 'medium'
        risk_label = 'Орташа тәуекел'
    else:
        risk_level = 'high'
        risk_label = 'Жоғары тәуекел'

    return {
        'success': True,
        'bin_iin': bin_iin,
        'is_ip': is_ip,
        'is_too': is_too,
        'org_type': org_type,
        'company_name': company_name,
        'main_activity': main_activity,
        'reg_year': reg_year,
        'years_active': years_active,
        'employees': employees,
        'annual_turnover': annual_turnover,
        'is_vat_payer': is_vat_payer,
        'tax_regime': tax_regime,
        'declaration_270': declaration_270,
        'has_tax_debt': has_tax_debt,
        'tax_debt_amount': tax_debt_amount,
        'payment_on_time_percent': payment_on_time_percent,
        'participated_in_tender': participated_in_tender,
        'tenders': tenders,
        'has_violations': has_violations,
        'violations': violations,
        'had_bankruptcy': had_bankruptcy,
        'is_blacklisted': is_blacklisted,
        'is_civil_servant': is_civil_servant,
        'properties': properties,
        'risk_score': risk_score,
        'risk_level': risk_level,
        'risk_label': risk_label,
        'last_updated': '01.06.2026',
    }
