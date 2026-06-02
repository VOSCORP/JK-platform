import os
import django
import random
from datetime import date, timedelta
from decimal import Decimal

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'jk_platform.settings')
django.setup()

from users.models import CustomUser, DeveloperProfile
from complexes.models import (ResidentialComplex, Block, Apartment, SocialProgram,
                               Application, Review, Favorite, PriceHistory,
                               CommercialSpace, BUSINESS_SIZE_MAP)

print("🚀 Деректерді жүктеу басталды...")

developers_data = [
    ('Bazis-A',             '123456789001', 'bazisa',      'info@bazisa.kz',      '+77001112233'),
    ('BI Group',            '234567890002', 'bigroup',     'info@bigroup.kz',     '+77012223344'),
    ('Qazaq Stroy',         '345678901003', 'qazaqstroy',  'info@qazaqstroy.kz',  '+77023334455'),
    ('Saba Group KZ',       '456789012004', 'sabagroup',   'info@sabagroup.kz',   '+77034445566'),
    ('Exclusive Qurylys',   '567890123005', 'exclusive',   'info@exclusive.kz',   '+77045556677'),
    ('ЭлитСтрой',           '678901234006', 'elitstroy',   'info@elitstroy.kz',   '+77056667788'),
    ('Novec',               '789012345007', 'novec',       'info@novec.kz',       '+77067778899'),
    ('Корпорация BEK',      '890123456008', 'corpbek',     'info@corpbek.kz',     '+77078889900'),
    ('Dial Group',          '901234567009', 'dialgroup',   'info@dialgroup.kz',   '+77089990011'),
    ('RAMS Qazaqstan',      '112233445510', 'rams',        'info@rams.kz',        '+77011223344'),
    ('KazSMU',              '223344556611', 'kazsmu',      'info@kazsmu.kz',      '+77022334455'),
    ('Everest Development', '334455667712', 'everest',     'info@everest.kz',     '+77033445566'),
    ('Svoy DOM',            '445566778813', 'svoydom',     'info@svoydom.kz',     '+77044556677'),
    ('Sensata GROUP',       '556677889914', 'sensata',     'info@sensata.kz',     '+77055667788'),
]

dev_map = {}
for company, bin_num, username, email, phone in developers_data:
    user, created = CustomUser.objects.get_or_create(
        username=username,
        defaults={'email': email, 'phone': phone, 'role': 'developer'}
    )
    if created:
        user.set_password('dev1234')
        user.save()
    profile, _ = DeveloperProfile.objects.get_or_create(
        user=user,
        defaults={'company_name': company, 'bin_number': bin_num, 'is_verified': True}
    )
    dev_map[company] = profile

print(f"✅ Застройщиктер: {len(dev_map)}")

programs_data = [
    ('7-20-25',                 'discount', 'Жас отбасыларға арналған ипотека.',              25000000, 20, 7.0,  25, 0,   False, False, False, False, False, False, False, 0),
    ('Баспана Хит',             'discount', 'Халыққа арналған тұрғын үй бағдарламасы.',       20000000, 20, 8.5,  20, 0,   False, False, False, False, False, False, False, 0),
    ('Нұрлы жер',               'discount', 'Мемлекеттік тұрғын үй бағдарламасы.',            30000000, 30, 12.0, 15, 0,   False, False, False, False, False, False, False, 0),
    ('Бақытты Ана',             'free',     'Жалғызбасты аналарға мемлекет тегін пәтер.',     50000000, 0,  0.0,  0,  100, True,  False, False, False, False, False, False, 1),
    ('Отан Қорғаушы',           'free',     'Әскери, полиция, медик қызметкерлеріне тегін.',  50000000, 0,  0.0,  0,  100, False, True,  False, False, False, False, False, 0),
    ('Қазақстанның Болашағы',   'partial',  'Студенттерге ипотеканың 50 пайызын мемлекет өтейді.', 20000000, 10, 7.0, 25, 50, False, False, True, False, False, False, False, 0),
    ('Жас Отбасы',              'discount', '29 жасқа дейінгі жас отбасыларға.',              22000000, 10, 6.0,  25, 0,   False, False, False, False, False, False, False, 0),
    ('Мәңгілік Ел',             'discount', '4 және одан көп балалы отбасыларға.',            35000000, 10, 5.5,  25, 0,   False, False, False, False, True,  False, False, 4),
    ('Ардагер',                 'partial',  'Соғыс ардагерлеріне 70 пайыз мемлекет өтейді.', 40000000, 0,  0.0,  20, 70,  False, False, False, True,  False, False, False, 0),
    ('Ауыл Баспанасы',          'discount', 'Ауылдық жерлерге көшкісі келетіндерге.',         15000000, 10, 2.0,  20, 0,   False, False, False, False, False, False, False, 0),
    ('Цифрлы Қазақстан',        'free',     'IT маман болсаң мемлекет тегін пәтер береді.',   30000000, 0,  0.0,  0,  100, False, False, False, False, False, False, False, 0),
    ('Денсаулық',               'discount', 'Медицина қызметкерлеріне жеңілдікті ипотека.',   28000000, 10, 9.5,  25, 0,   False, False, False, False, False, True,  False, 0),
    ('Білім',                   'discount', 'Мұғалімдер мен оқытушыларға арналған.',          25000000, 10, 11.0, 25, 0,   False, False, False, False, False, False, True,  0),
    ('Жасыл Ел',                'discount', 'Экологиялық таза материалдардан салынған үйлер.',35000000, 15, 13.5, 25, 0,   False, False, False, False, False, False, False, 0),
    ('Зейнеткер',               'discount', 'Зейнеткерлерге арналған жеңілдікті ипотека.',    20000000, 5,  4.0,  15, 0,   False, False, False, False, False, False, False, 0),
]

for p in programs_data:
    SocialProgram.objects.get_or_create(
        name=p[0],
        defaults={
            'program_type': p[1], 'description': p[2], 'max_price': p[3],
            'min_down_payment': p[4], 'interest_rate': p[5], 'max_term': p[6],
            'state_covers_percent': p[7], 'for_single_mothers': p[8],
            'for_military': p[9], 'for_students': p[10], 'for_veterans': p[11],
            'for_large_families': p[12], 'for_medical': p[13], 'for_teachers': p[14],
            'min_children': p[15], 'is_active': True,
        }
    )

print("✅ Әлеуметтік бағдарламалар: 15")

complexes_data = [
    # name, developer, district, address, floors, blocks, min_apt, max_apt, status, city
    ('ЖК Легенда',              'Bazis-A',            'Бостандық',  'пр. Абая 136',               21, 6,  50, 80,  'ready',    'Алматы'),
    ('ЖК Арай',                 'BI Group',           'Алмалы',     'ул. Достык 46',               21, 4,  40, 60,  'ready',    'Алматы'),
    ('ЖК Дом на Абая',          'RAMS Qazaqstan',     'Медеу',      'пр. Аль-Фараби 54',           22, 5,  60, 90,  'ready',    'Алматы'),
    ('ЖК 4You',                 'Qazaq Stroy',        'Ауэзов',     'ул. Толе би 50',              17, 7,  50, 70,  'ready',    'Алматы'),
    ('ЖК AFD Plaza',            'Saba Group KZ',      'Наурызбай',  'пр. Назарбаева 73',           17, 4,  40, 55,  'ready',    'Алматы'),
    ('ЖК Керуен',               'Exclusive Qurylys',  'Бостандық',  'ул. Байтурсынова 74',         17, 5,  35, 50,  'ready',    'Алматы'),
    ('ЖК Metropole',            'ЭлитСтрой',          'Алмалы',     'пр. Сейфуллина 124',          25, 9,  80, 120, 'ready',    'Алматы'),
    ('ЖК Lumiere',              'Novec',              'Медеу',      'ул. Жандосова 80',            17, 6,  45, 65,  'ready',    'Алматы'),
    ('ЖК Манхэттен',            'Корпорация BEK',     'Ауэзов',     'пр. Райымбека 104',           19, 7,  40, 60,  'ready',    'Алматы'),
    ('ЖК Alma City',            'Dial Group',         'Наурызбай',  'пр. Момышулы 49',             21, 8,  55, 80,  'ready',    'Алматы'),
    ('ЖК Rams City',            'RAMS Qazaqstan',     'Медеу',      'ул. Фурманова 99',            23, 7,  50, 75,  'ready',    'Алматы'),
    ('ЖК Нурлы Дала',           'Bazis-A',            'Бостандық',  'пр. Абая 200',                15, 9,  40, 60,  'ready',    'Алматы'),
    ('ЖК Sensata City',         'Sensata GROUP',      'Алатау',     'ул. Саина 111',               23, 8,  55, 80,  'ready',    'Алматы'),
    ('ЖК Esentai City',         'Everest Development','Медеу',      'пр. Аль-Фараби 77',           10, 5,  45, 65,  'ready',    'Алматы'),
    ('ЖК Симфония',             'Svoy DOM',           'Ауэзов',     'пр. Суюнбая 91',              13, 4,  60, 90,  'ready',    'Алматы'),
    ('ЖК Шахристан',            'Qazaq Stroy',        'Бостандық',  'ул. Розыбакиева 88',          18, 6,  200,250, 'ready',    'Алматы'),
    ('ЖК Riverside',            'BI Group',           'Бостандық',  'ул. Сатпаева 30/5',           15, 4,  50, 60,  'ready',    'Алматы'),
    ('ЖК Алатау Сити',          'Exclusive Qurylys',  'Алатау',     'мкр. Дарабоз 1',              12, 5,  80, 100, 'ready',    'Алматы'),
    ('ЖК Tengiz Towers',        'Qazaq Stroy',        'Алмалы',     'ул. Тимирязева 42',           21, 5,  70, 90,  'ready',    'Алматы'),
    ('ЖК Бухар жырау Towers',   'RAMS Qazaqstan',     'Медеу',      'бул. Бухар Жырау 27',         23, 4,  100,120, 'ready',    'Алматы'),
    ('ЖК A27 Apartments',       'Novec',              'Ауэзов',     'ул. Алтынсарина 27',          14, 3,  60, 80,  'building', 'Алматы'),
    ('ЖК Central Avenue',       'Bazis-A',            'Алмалы',     'пр. Достык 130',              18, 6,  50, 70,  'ready',    'Алматы'),
    ('ЖК Orion Residence',      'Saba Group KZ',      'Медеу',      'ул. Карасай батыра 48',       16, 4,  65, 85,  'building', 'Алматы'),
    ('ЖК Esentai Residence',    'Everest Development','Медеу',      'пр. Аль-Фараби 55',           20, 5,  70, 90,  'ready',    'Алматы'),
    ('ЖК Жеруйык',              'Dial Group',         'Наурызбай',  'ул. Жандосова 180',           12, 4,  50, 65,  'ready',    'Алматы'),
    ('ЖК Jer Ana',              'Svoy DOM',           'Алатау',     'мкр. Алатау 15',              10, 3,  55, 70,  'building', 'Алматы'),
    ('ЖК Меркур Тауэрс',        'Корпорация BEK',     'Алмалы',     'ул. Макатаева 117',           22, 5,  75, 95,  'ready',    'Алматы'),
    ('ЖК Новый мир',            'Sensata GROUP',      'Ауэзов',     'пр. Райымбека 200',           15, 6,  40, 55,  'ready',    'Алматы'),
    ('ЖК Алтын Булак-1',        'KazSMU',             'Наурызбай',  'мкр. Алтын Булак 1',          9,  5,  30, 40,  'ready',    'Алматы'),
    ('ЖК Алтын Булак-2',        'KazSMU',             'Наурызбай',  'мкр. Алтын Булак 2',          9,  5,  30, 40,  'building', 'Алматы'),
    ('ЖК Samal Tower',          'Everest Development','Медеу',      'ул. Снегина 20',              20, 3,  55, 70,  'ready',    'Алматы'),
    ('ЖК Пионер',               'ЭлитСтрой',          'Бостандық',  'ул. Пионерская 10',           11, 4,  45, 60,  'ready',    'Алматы'),
    ('ЖК Терренкур',            'RAMS Qazaqstan',     'Медеу',      'ул. Горная 5',                13, 4,  55, 70,  'ready',    'Алматы'),
    ('ЖК Арман',                'BI Group',           'Ауэзов',     'пр. Абая 310',                16, 6,  45, 60,  'ready',    'Алматы'),
    ('ЖК Ortau',                'Exclusive Qurylys',  'Алатау',     'мкр. Шанырак 3',              14, 4,  60, 80,  'building', 'Алматы'),
    ('ЖК Керемет',              'Bazis-A',            'Бостандық',  'ул. Тимирязева 28',           17, 45, 30, 45,  'ready',    'Алматы'),
    ('ЖК Молодежный',           'Sensata GROUP',      'Ауэзов',     'пр. Момышулы 12',             12, 6,  35, 50,  'ready',    'Алматы'),
    ('ЖК Meridian Apartments',  'Dial Group',         'Алмалы',     'ул. Кабанбай батыра 55',      19, 5,  65, 85,  'building', 'Алматы'),
    ('ЖК АЭЛИТА',               'Корпорация BEK',     'Медеу',      'ул. Ладушкина 97',            16, 5,  60, 80,  'ready',    'Алматы'),
    ('ЖК Mega Tower Almaty',    'Bazis-A',            'Бостандық',  'ул. Каблукова 264',           25, 10, 200,250, 'ready',    'Алматы'),
    # АСТАНА
    ('ЖК Байтерек Residence',   'BI Group',           'Есіл',       'пр. Мангілік Ел 55',          25, 6,  60, 90,  'ready',    'Астана'),
    ('ЖК Nur Sultan Tower',     'Bazis-A',            'Алматы р.',  'ул. Сауран 10',               22, 5,  50, 80,  'ready',    'Астана'),
    ('ЖК Столичный',            'RAMS Qazaqstan',     'Сарыарка',   'ул. Бейбітшілік 45',          18, 4,  40, 60,  'ready',    'Астана'),
    ('ЖК Астана Хол',           'Exclusive Qurylys',  'Есіл',       'пр. Туран 24',                20, 5,  55, 75,  'building', 'Астана'),
    ('ЖК Emerald',              'Everest Development','Есіл',       'ул. Кабанбай батыр 13',       24, 7,  70, 100, 'ready',    'Астана'),
    ('ЖК Capital Park',         'Qazaq Stroy',        'Байконыр',   'пр. Республики 33',           20, 5,  50, 70,  'ready',    'Астана'),
    ('ЖК Астана Плаза',         'Sensata GROUP',      'Алматы р.',  'ул. Достык 18',               18, 4,  45, 65,  'building', 'Астана'),
    # ШЫМКЕНТ
    ('ЖК Шымкент Сити',         'Qazaq Stroy',        'Аль-Фараби', 'пр. Тауке хан 28',            16, 5,  45, 65,  'ready',    'Шымкент'),
    ('ЖК Онтустік',             'Sensata GROUP',      'Абай',       'ул. Байтурсынов 15',          14, 4,  40, 55,  'ready',    'Шымкент'),
    ('ЖК Алтын Кала',           'Dial Group',         'Енбекші',    'ул. Рыскулов 77',             12, 4,  35, 50,  'building', 'Шымкент'),
    ('ЖК Жибек Жолы',           'BI Group',           'Аль-Фараби', 'пр. Казыбек би 5',            15, 4,  40, 60,  'ready',    'Шымкент'),
    # КАРАГАНДA
    ('ЖК Сарыарка',             'KazSMU',             'Казыбек би', 'пр. Бухар Жырау 40',          15, 4,  40, 55,  'ready',    'Қарағанды'),
    ('ЖК Индустриальный',       'Корпорация BEK',     'Октябрь',    'ул. Ерубаев 12',              13, 3,  35, 50,  'ready',    'Қарағанды'),
    ('ЖК Шахтер',               'ЭлитСтрой',          'Казыбек би', 'ул. Гоголя 38',               12, 3,  30, 45,  'ready',    'Қарағанды'),
    # АТЫРАУ
    ('ЖК Жайык',                'Novec',              'Махамбет',   'ул. Азаттык 88',              12, 3,  35, 50,  'ready',    'Атырау'),
    ('ЖК Каспий',               'Saba Group KZ',      'Индустрия',  'пр. Абу-Бакир Кердери 5',    14, 3,  40, 55,  'building', 'Атырау'),
    ('ЖК Нефтяник',             'Everest Development','Махамбет',   'ул. Студенческая 22',         13, 3,  35, 50,  'ready',    'Атырау'),
    # АКТОБЕ
    ('ЖК Актобе Плаза',         'ЭлитСтрой',          'Астана р.',  'пр. Алия Молдагулова 10',     14, 3,  35, 50,  'ready',    'Ақтөбе'),
    ('ЖК Батыс',                'Svoy DOM',           'Нур Астана', 'ул. Маресьева 5',             12, 3,  30, 45,  'building', 'Ақтөбе'),
    # ПАВЛОДАР
    ('ЖК Иртыш',                'Svoy DOM',           'Ленин',      'ул. Академик Сатпаев 18',     11, 3,  30, 45,  'ready',    'Павлодар'),
    ('ЖК Есіл',                 'KazSMU',             'Ленин',      'ул. Луначарского 33',         10, 3,  25, 40,  'ready',    'Павлодар'),
    # ТАРАЗ
    ('ЖК Жамбыл',               'Everest Development','Тараз',      'пр. Толе би 33',              10, 3,  30, 40,  'ready',    'Тараз'),
    # СЕМЕЙ
    ('ЖК Ертіс',                'Dial Group',         'Ертіс',      'ул. Шакарима 15',             10, 3,  25, 40,  'ready',    'Семей'),
    # ОСКЕМЕН
    ('ЖК Алтай',                'Корпорация BEK',     'Ульба',      'пр. Независимости 28',        11, 3,  30, 45,  'ready',    'Өскемен'),
]

APT_TYPES    = ['studio', '1',  '2',  '3',  '4+']
APT_WEIGHTS  = [10,       30,   35,   20,   5  ]
APT_STATUSES = ['free','free','free','booked','sold','sold']
SIZE_CATEGORIES = ['tiny','small','medium','large','xlarge']
SIZE_WEIGHTS    = [20,    30,     30,      15,     5    ]

total_apts = 0
total_commercial = 0

for c_data in complexes_data:
    name, dev_name, district, address, floors, block_count, min_apt, max_apt, status, city = c_data
    developer = dev_map[dev_name]
    total_planned = block_count * random.randint(min_apt, max_apt)

    complex_obj, _ = ResidentialComplex.objects.get_or_create(
        name=name,
        defaults={
            'developer': developer,
            'description': f'{name} — {city} қаласының {district} ауданындағы заманауи тұрғын үй кешені.',
            'address': address, 'city': city, 'district': district,
            'status': status, 'total_floors': floors, 'total_apartments': total_planned,
        }
    )

    apts_to_create = []
    commercial_to_create = []

    for b_num in range(1, block_count + 1):
        entrances = random.randint(1, 4)
        apts_in_block = random.randint(min_apt, max_apt)

        block, _ = Block.objects.get_or_create(
            complex=complex_obj, number=b_num,
            defaults={'name': f'{b_num}-блок', 'floors': floors,
                      'entrances': entrances, 'total_apartments': apts_in_block}
        )

        for _ in range(apts_in_block):
            apt_type = random.choices(APT_TYPES, weights=APT_WEIGHTS)[0]
            floor = random.randint(2, floors)
            if apt_type == 'studio':
                area = round(random.uniform(28, 55), 1)
                ppsm = random.randint(350000, 600000)
            elif apt_type == '1':
                area = round(random.uniform(35, 65), 1)
                ppsm = random.randint(320000, 550000)
            elif apt_type == '2':
                area = round(random.uniform(55, 90), 1)
                ppsm = random.randint(300000, 500000)
            elif apt_type == '3':
                area = round(random.uniform(80, 130), 1)
                ppsm = random.randint(280000, 480000)
            else:
                area = round(random.uniform(120, 200), 1)
                ppsm = random.randint(260000, 450000)

            apts_to_create.append(Apartment(
                complex=complex_obj, block=block,
                apartment_type=apt_type, floor=floor,
                area=area, price=round(area * ppsm, 2),
                status=random.choice(APT_STATUSES),
            ))

        commercial_count = random.randint(2, 5)
        for _ in range(commercial_count):
            size_cat = random.choices(SIZE_CATEGORIES, weights=SIZE_WEIGHTS)[0]
            if size_cat == 'tiny':
                area_c = round(random.uniform(15, 30), 1)
            elif size_cat == 'small':
                area_c = round(random.uniform(30, 60), 1)
            elif size_cat == 'medium':
                area_c = round(random.uniform(60, 120), 1)
            elif size_cat == 'large':
                area_c = round(random.uniform(120, 250), 1)
            else:
                area_c = round(random.uniform(250, 500), 1)

            price_c = Decimal(str(round(area_c * random.randint(400000, 900000), -3)))
            rent_c  = Decimal(str(round(area_c * random.randint(8000, 20000), -3)))

            commercial_to_create.append(CommercialSpace(
                complex=complex_obj, block=block,
                area=area_c, price=price_c,
                monthly_rent=rent_c,
                floor=1, size_category=size_cat,
                status=random.choices(['free','free','free','booked'], weights=[70,15,10,5])[0],
            ))

    Apartment.objects.bulk_create(apts_to_create, ignore_conflicts=True, batch_size=5000)
    CommercialSpace.objects.bulk_create(commercial_to_create, ignore_conflicts=True, batch_size=1000)
    total_apts += len(apts_to_create)
    total_commercial += len(commercial_to_create)
    print(f"  ✅ {name} ({city}): {block_count} блок, {len(apts_to_create)} пәтер, {len(commercial_to_create)} коммерция")

print(f"\n✅ Жалпы ЖК: {ResidentialComplex.objects.count()}")
print(f"✅ Жалпы пәтер: {total_apts:,}")
print(f"✅ Жалпы коммерция: {total_commercial:,}")

print("\n👤 Сатып алушылар жасалуда...")

FIRST_NAMES_M = [
    'Арман','Нұрлан','Дәурен','Бекзат','Ерлан','Асқар','Тимур','Жасұлан',
    'Алмас','Қайрат','Серік','Мұрат','Азамат','Болат','Санжар','Руслан',
    'Данияр','Алибек','Нұржан','Ержан','Бауыржан','Темірлан','Аділ','Мейрам',
    'Жандос','Саят','Абай','Еркебұлан','Мансұр','Талғат','Берік','Олжас',
    'Қуаныш','Сейіт','Нартай','Жақып','Ұлан','Мади','Амір','Тұрар','Ислам',
]

FIRST_NAMES_F = [
    'Айгерім','Дина','Зарина','Мадина','Асел','Гүлнар','Сауле','Назгүл',
    'Айнұр','Жұлдыз','Меруерт','Алия','Камила','Акерке','Нұргүл','Айдана',
    'Сымбат','Ақмарал','Гүлжан','Рауышан','Зухра','Перизат','Назым','Шолпан',
    'Молдір','Гүлмира','Айжан','Нұрия','Зауре','Мариям','Балжан','Ботакоз',
    'Карлыгаш','Венера','Назира','Күнсұлу','Акбота','Толқын','Айслу','Жанар',
]

LAST_NAMES_M = [
    'Ахметов','Беков','Сейтқали','Нұрмағамбетов','Қасымов','Жұмабеков','Алімов',
    'Толегенов','Байжанов','Сатыбалдиев','Қожахметов','Есенов','Дүйсенов','Мұқанов',
    'Сериков','Тоқтаров','Омаров','Тажібаев','Ибрагимов','Болатов','Сабыров',
    'Рахымов','Қарабаев','Мамытов','Сейілов','Нұрбеков','Қалдыбаев','Байұзақов',
    'Мамбетов','Тогжанов','Жексенбеков','Сарқытов','Нұрсұлтанов','Қожабеков',
    'Болекбаев','Дүйсенов','Мухамеджанов','Жолымбетов','Тасболатов','Қаратаев',
    'Байсейітов','Нәлібаев','Жақанов','Рустемов','Сулейменов','Бақтыбеков',
    'Набиев','Касенов','Амірбеков','Жақыпов','Тұрсынов','Мирасов','Бейсенов',
]

LAST_NAMES_F = []
for name in LAST_NAMES_M:
    if name.endswith('ов'):
        LAST_NAMES_F.append(name[:-2] + 'ова')
    elif name.endswith('ев'):
        LAST_NAMES_F.append(name[:-2] + 'ева')
    elif name.endswith('ин'):
        LAST_NAMES_F.append(name[:-2] + 'ина')
    else:
        LAST_NAMES_F.append(name + 'а')

PATRONYMICS_M = [
    'Арманұлы','Нұрланұлы','Дауренұлы','Бекзатұлы','Ерланұлы','Асқарұлы',
    'Тимурұлы','Жасұланұлы','Алмасұлы','Қайратұлы','Серікұлы','Мұратұлы',
    'Азаматұлы','Болатұлы','Санжарұлы','Русланұлы','Данияpұлы','Алибекұлы',
    'Нұржанұлы','Ержанұлы','Бауыржанұлы','Темірланұлы','Аділұлы','Мейрамұлы',
    'Жандосұлы','Саятұлы','Абайұлы','Еркебұланұлы','Мансұрұлы','Талғатұлы',
    'Берікұлы','Олжасұлы','Қуаныштұлы','Сейітұлы','Нартайұлы','Жақыпұлы',
    'Ұланұлы','Мадиұлы','Амірұлы','Тұрарұлы','Исламұлы',
]

PATRONYMICS_F = [
    'Арманқызы','Нұрланқызы','Дауренқызы','Бекзатқызы','Ерланқызы','Асқарқызы',
    'Тимурқызы','Жасұланқызы','Алмасқызы','Қайратқызы','Серікқызы','Мұратқызы',
    'Азаматқызы','Болатқызы','Санжарқызы','Русланқызы','Данияpқызы','Алибекқызы',
    'Нұржанқызы','Ержанқызы','Бауыржанқызы','Темірланқызы','Аділқызы','Мейрамқызы',
    'Жандосқызы','Саятқызы','Абайқызы','Еркебұланқызы','Мансұрқызы','Талғатқызы',
    'Берікқызы','Олжасқызы','Қуаныштқызы','Сейітқызы','Нартайқызы','Жақыпқызы',
    'Ұланқызы','Мадиқызы','Амірқызы','Тұрарқызы','Исламқызы',
]

buyers = []
for i in range(1, 100001):
    gender = random.choice(['M', 'F'])
    first  = random.choice(FIRST_NAMES_M if gender == 'M' else FIRST_NAMES_F)
    last   = random.choice(LAST_NAMES_M  if gender == 'M' else LAST_NAMES_F)
    middle = random.choice(PATRONYMICS_M if gender == 'M' else PATRONYMICS_F)
    buyers.append(CustomUser(
        username=f'user_{i}',
        email=f'user_{i}@vmail.com',
        phone=f'+7{random.randint(700,778)}{random.randint(1000000,9999999)}',
        role='buyer',
        first_name=first,
        last_name=last,
        middle_name=middle,
        gender=gender,
    ))
    if i % 25000 == 0:
        print(f'  {i} пайдаланушы...')

CustomUser.objects.bulk_create(buyers, ignore_conflicts=True, batch_size=5000)
print("✅ Сатып алушылар: 100,000")

print("\n📋 Өтінімдер жасалуда...")

all_users = list(CustomUser.objects.filter(role='buyer')[:100000])
all_apts  = list(Apartment.objects.select_related('complex')[:200000])
all_progs = list(SocialProgram.objects.all())

APP_TYPES    = ['full', 'mortgage', 'social']
APP_WEIGHTS  = [30,     50,         20      ]
APP_STATUSES = ['pending','approved','approved','completed','rejected']

applications = []
for i in range(200000):
    user     = random.choice(all_users)
    apt      = random.choice(all_apts)
    app_type = random.choices(APP_TYPES, weights=APP_WEIGHTS)[0]
    program  = random.choice(all_progs) if app_type == 'social' else None
    created  = date(2024, 1, 1) + timedelta(days=random.randint(0, 500))
    applications.append(Application(
        user=user, apartment=apt,
        application_type=app_type,
        social_program=program,
        status=random.choice(APP_STATUSES),
        created_at=created,
    ))
    if i % 50000 == 0 and i > 0:
        print(f'  {i} өтінім...')

Application.objects.bulk_create(applications, ignore_conflicts=True, batch_size=5000)
print("✅ Өтінімдер: 200,000")

print("\n📈 Баға тарихы жасалуда...")

sample_apts = list(Apartment.objects.all()[:70000])
price_histories = []
for apt in sample_apts:
    base = float(apt.price)
    for month in range(1, 13):
        change = random.uniform(-0.05, 0.08)
        price_histories.append(PriceHistory(
            apartment=apt,
            price=round(base * (1 + change * month / 12), 2),
            date=date(2025, month, 1),
        ))

PriceHistory.objects.bulk_create(price_histories, ignore_conflicts=True, batch_size=10000)
print(f"✅ Баға тарихы: {len(price_histories):,}")

print("\n💬 Пікірлер жасалуда...")

all_complexes = list(ResidentialComplex.objects.all())
REVIEW_TEXTS = [
    'Өте жақсы ЖК, инфрақұрылым дамыған.',
    'Тұрғын үй сапасы жоғары, ұсынамын.',
    'Орналасуы өте ыңғайлы, қала орталығына жақын.',
    'Баға мен сапа арақатынасы тамаша.',
    'Застройщик өте жауапты, мерзімінде тапсырды.',
    'Балаларға арналған алаңдар бар, өте ыңғайлы.',
    'Паркинг жеткілікті, тыныш аула.',
    'Жылу мен су жүйесі жақсы жұмыс жасайды.',
    'Жоспарлау тиімді, бөлмелер кең.',
    'Сервис деңгейі жоғары деп айта аламын.',
    'Ауланың абаттандырылуы өте жақсы.',
    'Көршілер мәдениетті, тыныш микрорайон.',
    'Лифттер жылдам жұмыс жасайды.',
    'Қауіпсіздік жақсы деңгейде.',
    'Балабақша мен мектеп жанында, өте қолайлы.',
]

reviews = []
for i in range(100000):
    reviews.append(Review(
        user=random.choice(all_users),
        complex=random.choice(all_complexes),
        rating=random.randint(3, 5),
        text=random.choice(REVIEW_TEXTS),
        created_at=date(2024, random.randint(1, 12), random.randint(1, 28)),
    ))

Review.objects.bulk_create(reviews, ignore_conflicts=True, batch_size=10000)
print("✅ Пікірлер: 100,000")

from complexes.models import CommercialSpace
print("\n" + "="*55)
print("🎉 БАРЛЫҚ ДЕРЕКТЕР ЖҮКТЕЛДІ!")
print("="*55)
print(f"🏗️  Застройщиктер:  {DeveloperProfile.objects.count()}")
print(f"🏢  ЖК:             {ResidentialComplex.objects.count()}")
print(f"🧱  Блоктар:        {Block.objects.count()}")
print(f"🏠  Пәтерлер:       {Apartment.objects.count():,}")
print(f"🏪  Коммерция:      {CommercialSpace.objects.count():,}")
print(f"📋  Өтінімдер:      {Application.objects.count():,}")
print(f"💬  Пікірлер:       {Review.objects.count():,}")
print(f"📈  Баға тарихы:    {PriceHistory.objects.count():,}")
print(f"👤  Пайдаланушылар: {CustomUser.objects.count():,}")
total = (Apartment.objects.count() + CommercialSpace.objects.count() +
         Application.objects.count() + Review.objects.count() +
         PriceHistory.objects.count() + CustomUser.objects.count())
print(f"\n📊  ЖАЛПЫ ЖАЗБА:   {total:,}")
print("\nЗастройщик логиндері (пароль: dev1234):")
for company, _, username, _, _ in developers_data:
    print(f"  {username} — {company}")