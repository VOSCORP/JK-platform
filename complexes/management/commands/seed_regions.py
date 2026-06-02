"""
Management command: seed_regions.py
Путь: complexes/management/commands/seed_regions.py

Қалған өңірлер (Алматыдан басқасы) бойынша әрбір қала үшін
15 жаңа ЖК жасайды және бар застройщиктерге байлайды.

Запуск:
    python manage.py seed_regions
    python manage.py seed_regions --dry-run
    python manage.py seed_regions --city Астана        # тек бір қала
    python manage.py seed_regions --per-city 20        # қала басына ЖК саны
"""

import random
from datetime import date, timedelta
from decimal import Decimal

from django.core.management.base import BaseCommand

from complexes.models import Apartment, Block, ResidentialComplex, CommercialSpace
from users.models import DeveloperProfile


# ══════════════════════════════════════════════════════════════
#  АЙМАҚТЫҚ ҚАЛАЛАР — деректер (seed_data.py-дан тәуелсіз)
# ══════════════════════════════════════════════════════════════

REGION_CITIES = {
    "Астана": {
        "districts": ["Есіл", "Алматы р-ны", "Сарыарқа", "Байқоңыр", "Нұра"],
        "streets": [
            "пр. Кабанбай батыра", "пр. Туран", "ул. Сыганак",
            "пр. Мангилик Ел", "ул. Бейбітшілік", "пр. Богенбай батыра",
            "пр. Республики", "ул. Достык",
        ],
        "name_pool": [
            "Астана Сити", "Нур Астана", "Байтерек Резиденс", "Expo City",
            "Emerald", "Capital Tower", "Триумф", "Ак Орда Плаза",
            "Столичный", "Nomad City", "Prime Astana", "Sunrise Tower",
            "Ishim Towers", "Есіл Плаза", "Сарыарқа", "Парковый",
            "Мирас", "Зеленый квартал", "Horizon", "Boulevard",
            "Sky Garden", "Altyn Qala", "Forum", "Жұлдыз", "Орбита",
            "Сенат", "Liberty", "Millennium Tower", "Starlight", "Azure",
        ],
    },
    "Шымкент": {
        "districts": ["Абай р-ны", "Аль-Фараби р-ны", "Қаратау р-ны", "Еңбекші р-ны"],
        "streets": [
            "пр. Республики", "ул. Байтурсынова", "пр. Кунаева",
            "ул. Рыскулова", "пр. Тауке хана", "ул. Дулати",
        ],
        "name_pool": [
            "Шымкент Сити", "Оңтүстік", "Нұрлы Дала", "Жасыл",
            "Береке", "Достык Плаза", "Алтын Шым", "Тауке Хан",
            "Жібек Жолы", "Каратау Хайтс", "South Park", "Бақыт",
            "Отан", "Мирас", "Прайм Шымкент", "Grand South",
            "Болашақ", "Ақ Жол", "Сункар", "Тұлпар",
        ],
    },
    "Қарағанды": {
        "districts": ["Алихан Бөкейхан р-ны", "Қазыбек би р-ны", "Нұра р-ны"],
        "streets": [
            "пр. Бухар жырау", "ул. Ерубаева", "пр. Назарбаева",
            "ул. Гоголя", "пр. Шахтеров",
        ],
        "name_pool": [
            "Сарыарқа Тауэр", "Нұра Резиденс", "Центральный", "Шахтер Плаза",
            "Степной", "Жерұйық", "Прометей", "Горизонт",
            "Жасыл Қаражал", "Орталық", "Восход", "Феникс",
            "Экибастұз Авеню", "Прайм Қарағанды", "Grand Karaganda", "Космос",
            "Алтын", "Береке", "Мирас", "Достык",
        ],
    },
    "Атырау": {
        "districts": ["Достық р-ны", "Жәнібек р-ны", "Махамбет р-ны"],
        "streets": [
            "пр. Азаттық", "ул. Сатпаева", "пр. Абая", "ул. Молдагалиева",
        ],
        "name_pool": [
            "Каспий Тауэр", "Жайық Резиденс", "Нефтяник Плаза", "Атырау Сити",
            "Жібек", "Алтын Жайық", "Берег Каспия", "Парус",
            "Маяк", "Достык", "Нұрлы", "Прайм Атырау",
            "Grand Atyrau", "Sunset", "Каспийский", "Восток",
            "Азаттық", "Жерұйық", "Береке", "Бақыт",
        ],
    },
    "Ақтөбе": {
        "districts": ["Астана р-ны", "Нур Отан р-ны", "Батыс р-ны"],
        "streets": [
            "пр. Абилқайыр хана", "ул. Айтекебий", "пр. Алии Молдагуловой",
        ],
        "name_pool": [
            "Батыс Тауэр", "Ақтөбе Сити", "Орталық", "Прайм Батыс",
            "Жулдыз", "Береке", "Достык", "Болашақ",
            "Grand Aktobe", "Сункар", "Нұрлы", "Алтын",
            "Арыстан", "Ак Жол", "Мирас", "Горизонт",
            "Восход", "Тулпар", "Жасыл", "Отан",
        ],
    },
    "Павлодар": {
        "districts": ["Ленин р-ны", "Кереку р-ны", "Сарыарқа р-ны"],
        "streets": [
            "ул. Академика Сатпаева", "пр. Достык", "пр. Астана",
        ],
        "name_pool": [
            "Ертіс Тауэр", "Павлодар Сити", "Кереку Резиденс", "Степной",
            "Прайм Павлодар", "Жасыл", "Береке", "Алтын",
            "Grand Pavlodar", "Нұрлы", "Горизонт", "Сарыарқа",
            "Достык Плаза", "Восход", "Феникс", "Болашақ",
            "Мирас", "Орталық", "Ертіс", "Тулпар",
        ],
    },
    "Өскемен": {
        "districts": ["Алтай р-ны", "Қорғаныш р-ны", "Сол жақ жағалау"],
        "streets": [
            "пр. Тәуелсіздік", "ул. Горького", "пр. Ауэзова",
        ],
        "name_pool": [
            "Алтай Тауэр", "Ертіс Резиденс", "Өскемен Сити", "Горный",
            "Прайм Өскемен", "Нұрлы", "Береке", "Алтын",
            "Grand Oskemen", "Горизонт", "Достык", "Феникс",
            "Болашақ", "Жасыл", "Мирас", "Восход",
            "Орталық", "Тулпар", "Арыстан", "Сункар",
        ],
    },
    "Семей": {
        "districts": ["Абай р-ны", "Ертіс р-ны", "Шығыс р-ны"],
        "streets": [
            "пр. Шакарима", "ул. Абая", "пр. Семей",
        ],
        "name_pool": [
            "Шакарим Тауэр", "Ертіс Плаза", "Семей Сити", "Абай Резиденс",
            "Прайм Семей", "Нұрлы", "Береке", "Алтын",
            "Grand Semey", "Горизонт", "Достык", "Жасыл",
            "Болашақ", "Мирас", "Восход", "Орталық",
            "Тулпар", "Феникс", "Жерұйық", "Бақыт",
        ],
    },
    "Тараз": {
        "districts": ["Байзақ р-ны", "Жамбыл р-ны", "Тараз қ-сы"],
        "streets": [
            "пр. Жамбыл", "ул. Толе би", "пр. Сулейменова",
        ],
        "name_pool": [
            "Жамбыл Тауэр", "Тараз Сити", "Орталық", "Прайм Тараз",
            "Нұрлы", "Береке", "Алтын", "Grand Taraz",
            "Горизонт", "Достык", "Жасыл", "Болашақ",
            "Мирас", "Восход", "Феникс", "Бақыт",
            "Тулпар", "Сункар", "Арыстан", "Отан",
        ],
    },
    "Қостанай": {
        "districts": ["Алтынсарин р-ны", "Тобыл р-ны", "Қостанай қ-сы"],
        "streets": [
            "пр. Аль-Фараби", "ул. Баймагамбетова", "пр. Абая",
        ],
        "name_pool": [
            "Тобыл Тауэр", "Қостанай Сити", "Степной", "Прайм Қостанай",
            "Нұрлы", "Береке", "Алтын", "Grand Kostanay",
            "Горизонт", "Достык", "Жасыл", "Болашақ",
            "Мирас", "Восход", "Феникс", "Алтынсарин",
            "Тулпар", "Орталық", "Бақыт", "Отан",
        ],
    },
    "Орал": {
        "districts": ["Достық р-ны", "Батыс р-ны", "Орал қ-сы"],
        "streets": [
            "пр. Достык", "ул. Абая", "пр. Назарбаева",
        ],
        "name_pool": [
            "Жайық Тауэр", "Орал Сити", "Батыс Резиденс", "Прайм Орал",
            "Нұрлы", "Береке", "Алтын", "Grand Oral",
            "Горизонт", "Достык", "Жасыл", "Болашақ",
            "Мирас", "Восход", "Феникс", "Бақыт",
            "Тулпар", "Орталық", "Отан", "Жерұйық",
        ],
    },
    "Ақтау": {
        "districts": ["Шымыр р-ны", "Жібек жолы р-ны"],
        "streets": [
            "пр. Абая", "ул. Достык", "пр. Каспийский",
        ],
        "name_pool": [
            "Каспий Резиденс", "Ақтау Сити", "Берег", "Маяк",
            "Прайм Ақтау", "Нұрлы", "Береке", "Алтын",
            "Grand Aktau", "Горизонт", "Достык", "Жасыл",
            "Болашақ", "Мирас", "Парус", "Бақыт",
            "Тулпар", "Орталық", "Феникс", "Восход",
        ],
    },
    "Қызылорда": {
        "districts": ["Сырдария р-ны", "Жаңақорған р-ны"],
        "streets": [
            "пр. Абая", "ул. Желтоқсан", "пр. Байқоңыр",
        ],
        "name_pool": [
            "Сырдария Тауэр", "Қызылорда Сити", "Байқоңыр Резиденс", "Прайм",
            "Нұрлы", "Береке", "Алтын", "Grand Kyzylorda",
            "Горизонт", "Достык", "Жасыл", "Болашақ",
            "Мирас", "Восход", "Феникс", "Бақыт",
            "Тулпар", "Орталық", "Отан", "Жерұйық",
        ],
    },
    "Петропавл": {
        "districts": ["Қызылжар р-ны", "Мағжан Жұмабаев р-ны"],
        "streets": [
            "пр. Конституции", "ул. Абая", "пр. Достык",
        ],
        "name_pool": [
            "Ишим Тауэр", "Петропавл Сити", "Северный", "Прайм Петропавл",
            "Нұрлы", "Береке", "Алтын", "Grand Petropavl",
            "Горизонт", "Достык", "Жасыл", "Болашақ",
            "Мирас", "Восход", "Феникс", "Бақыт",
            "Тулпар", "Орталық", "Отан", "Степной",
        ],
    },
    "Талдықорған": {
        "districts": ["Алтын Емел р-ны", "Қаратал р-ны"],
        "streets": [
            "пр. Тауелсіздік", "ул. Абая", "пр. Назарбаева",
        ],
        "name_pool": [
            "Жетісу Тауэр", "Талдықорған Сити", "Қаратал Резиденс", "Прайм",
            "Нұрлы", "Береке", "Алтын", "Grand Taldykorgan",
            "Горизонт", "Достык", "Жасыл", "Болашақ",
            "Мирас", "Восход", "Феникс", "Бақыт",
            "Тулпар", "Орталық", "Отан", "Жерұйық",
        ],
    },
    "Көкшетау": {
        "districts": ["Бұланды р-ны", "Зеренді р-ны"],
        "streets": [
            "пр. Абая", "ул. Уалиханова", "пр. Победы",
        ],
        "name_pool": [
            "Бурабай Тауэр", "Көкшетау Сити", "Зеренді Резиденс", "Прайм",
            "Нұрлы", "Береке", "Алтын", "Grand Kokshetau",
            "Горизонт", "Достык", "Жасыл", "Болашақ",
            "Мирас", "Восход", "Феникс", "Бақыт",
            "Тулпар", "Орталық", "Отан", "Жерұйық",
        ],
    },
    "Туркістан": {
        "districts": ["Туркістан қ-сы", "Ордабасы р-ны"],
        "streets": [
            "пр. Назарбаева", "ул. Абая", "пр. Тауелсіздік",
        ],
        "name_pool": [
            "Қожа Ахмет Тауэр", "Туркістан Сити", "Ордабасы", "Прайм",
            "Нұрлы", "Береке", "Алтын", "Grand Turkistan",
            "Горизонт", "Достык", "Жасыл", "Болашақ",
            "Мирас", "Восход", "Феникс", "Бақыт",
            "Тулпар", "Орталық", "Отан", "Жерұйық",
        ],
    },
}

# Баға коэффициенттері қала бойынша (Алматы = 1.0 база)
CITY_PRICE_COEF = {
    "Астана": 0.88,
    "Шымкент": 0.62,
    "Қарағанды": 0.58,
    "Атырау": 0.68,
    "Ақтөбе": 0.55,
    "Павлодар": 0.52,
    "Өскемен": 0.52,
    "Семей": 0.50,
    "Тараз": 0.50,
    "Қостанай": 0.48,
    "Орал": 0.47,
    "Ақтау": 0.55,
    "Қызылорда": 0.45,
    "Петропавл": 0.45,
    "Талдықорған": 0.50,
    "Көкшетау": 0.45,
    "Туркістан": 0.42,
}

# Координаталар bbox
CITY_BOXES = {
    "Астана":      (51.05, 71.30, 51.30, 71.60),
    "Шымкент":     (42.25, 69.45, 42.45, 69.80),
    "Қарағанды":   (49.70, 72.80, 49.95, 73.20),
    "Атырау":      (46.95, 51.80, 47.20, 52.10),
    "Ақтөбе":      (50.17, 57.10, 50.40, 57.40),
    "Павлодар":    (51.90, 76.80, 52.10, 77.10),
    "Өскемен":     (49.90, 82.55, 50.10, 82.90),
    "Семей":       (50.35, 80.15, 50.55, 80.45),
    "Тараз":       (42.85, 71.25, 43.05, 71.50),
    "Қостанай":    (53.10, 63.45, 53.35, 63.80),
    "Орал":        (51.15, 51.30, 51.35, 51.55),
    "Ақтау":       (43.60, 51.10, 43.75, 51.30),
    "Қызылорда":   (44.80, 65.45, 44.95, 65.65),
    "Петропавл":   (54.80, 69.10, 55.00, 69.30),
    "Талдықорған": (45.00, 78.35, 45.15, 78.55),
    "Көкшетау":    (53.25, 69.35, 53.45, 69.55),
    "Туркістан":   (43.28, 68.22, 43.38, 68.42),
}

APT_TYPES   = ['studio', '1', '2', '3', '4+']
APT_WEIGHTS = [15, 30, 30, 18, 7]
STATUSES    = ['building', 'ready', 'planned']
APT_STATS   = ['free', 'booked', 'sold']
APT_ST_W    = [55, 25, 20]

SIZE_CATS    = ['tiny', 'small', 'medium', 'large', 'xlarge']
SIZE_PROBS   = [0.25, 0.30, 0.25, 0.15, 0.05]
SIZE_AREAS   = {
    'tiny':   (15,  30),
    'small':  (30,  60),
    'medium': (60,  120),
    'large':  (120, 250),
    'xlarge': (250, 450),
}


# ══════════════════════════════════════════════════════════════
#  ХЕЛПЕРЫ
# ══════════════════════════════════════════════════════════════

def rand_area(apt_type):
    lo, hi = {
        'studio': (28, 55), '1': (42, 72), '2': (60, 100),
        '3': (85, 135), '4+': (115, 180),
    }[apt_type]
    return round(random.uniform(lo, hi), 2)


def rand_price(area, city):
    # Алматы базасы: 350 000–750 000 ₸/м²
    base_lo, base_hi = 350_000, 750_000
    coef = CITY_PRICE_COEF.get(city, 0.55)
    lo = int(base_lo * coef)
    hi = int(base_hi * coef)
    return Decimal(str(round(area * random.uniform(lo, hi), 2)))


def rand_deadline():
    s = date(2020, 1, 1)
    return s + timedelta(days=random.randint(0, (date(2029, 12, 31) - s).days))


def rand_coords(city):
    la1, lo1, la2, lo2 = CITY_BOXES.get(city, (43.0, 76.5, 43.5, 77.5))
    return round(random.uniform(la1, la2), 6), round(random.uniform(lo1, lo2), 6)


def unique_name(base_name, city, existing_names):
    """Атаудың қайталанбайтындығын тексеру."""
    name = f"ЖК {base_name}"
    if name not in existing_names:
        return name
    # Суффикс қосамыз
    for suffix in ["Плюс", "Про", "Нео", "2", "II", "Жаңа", "Grand"]:
        candidate = f"ЖК {base_name} {suffix}"
        if candidate not in existing_names:
            return candidate
    # Соңғы шара — рандом нөмір
    for _ in range(100):
        candidate = f"ЖК {base_name} {random.randint(2, 99)}"
        if candidate not in existing_names:
            return candidate
    return f"ЖК {base_name} {city[:3]}"


# ══════════════════════════════════════════════════════════════
#  COMMAND
# ══════════════════════════════════════════════════════════════

class Command(BaseCommand):
    help = (
        "Алматыдан басқа әрбір қала үшін 15 жаңа ЖК жасайды "
        "және бар застройщиктерге байлайды."
    )

    BATCH = 5_000

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run', action='store_true',
            help='Тек есептеу, БД-ге жазбайды',
        )
        parser.add_argument(
            '--city', type=str, default='',
            help='Тек бір қала үшін орындау (мысалы: --city Астана)',
        )
        parser.add_argument(
            '--per-city', type=int, default=15,
            help='Қала басына ЖК саны (әдепкі: 15)',
        )

    def handle(self, *args, **options):
        dry       = options['dry_run']
        only_city = options['city'].strip()
        per_city  = max(1, options['per_city'])

        self.stdout.write(self.style.MIGRATE_HEADING(
            "=== seed_regions: Аймақтық ЖК генерациясы ==="
        ))

        # 1. Застройщиктерді жүктеу
        developers = list(DeveloperProfile.objects.all())
        if not developers:
            self.stdout.write(self.style.ERROR(
                "Застройщиктер жоқ! Алдымен seed_data команды іске қосыңыз."
            ))
            return
        self.stdout.write(f"  Бар застройщиктер: {len(developers)} дана")

        # 2. Бар ЖК атауларын жинаймыз (қайталанбас үшін)
        existing_names = set(
            ResidentialComplex.objects.values_list('name', flat=True)
        )
        self.stdout.write(f"  БД-де бар ЖК: {len(existing_names)} дана")

        # 3. Қалаларды сүзу
        cities_to_process = {
            city: info
            for city, info in REGION_CITIES.items()
            if not only_city or city == only_city
        }
        if only_city and only_city not in cities_to_process:
            self.stdout.write(self.style.ERROR(
                f"'{only_city}' қаласы табылмады. "
                f"Қол жетімді: {', '.join(REGION_CITIES.keys())}"
            ))
            return

        total_planned = len(cities_to_process) * per_city
        self.stdout.write(
            f"  Қалалар: {len(cities_to_process)} | "
            f"Қала басына ЖК: {per_city} | "
            f"Жалпы: {total_planned} ЖК\n"
        )

        if dry:
            for city in cities_to_process:
                self.stdout.write(f"  [dry-run] {city}: {per_city} ЖК жасалар еді")
            self.stdout.write(self.style.WARNING(
                f"\n--dry-run: {total_planned} ЖК жасалар еді. Жазылмады."
            ))
            return

        # 4. Генерация
        total_rc    = 0
        total_apts  = 0
        total_com   = 0

        for city, info in cities_to_process.items():
            name_pool = list(info['name_pool'])
            random.shuffle(name_pool)

            created_this_city = 0
            pool_idx = 0

            while created_this_city < per_city:
                # Атау пулынан алу
                if pool_idx < len(name_pool):
                    base = name_pool[pool_idx]
                    pool_idx += 1
                else:
                    # Пул таусылса — өңіршелер жасаймыз
                    suffixes = ["Плюс", "Нео", "Про", "Гранд", "Премиум",
                                "Элит", "Парк", "Скай", "Хилл", "Авеню"]
                    base = f"{city} {random.choice(suffixes)} {created_this_city + 1}"

                name = unique_name(base, city, existing_names)

                district = random.choice(info['districts'])
                street   = random.choice(info['streets'])
                address  = f"{street} {random.randint(1, 250)}"
                lat, lon = rand_coords(city)
                status   = random.choice(STATUSES)

                # Блоктар: 2–8
                n_blocks = random.randint(2, 8)
                max_fl   = random.randint(5, 25)

                floors_per = [random.randint(max(4, max_fl - 6), max_fl)
                              for _ in range(n_blocks)]
                entrances  = [random.randint(1, 4) for _ in range(n_blocks)]
                apf_per    = [random.randint(2, 4)  for _ in range(n_blocks)]
                apts_per   = [floors_per[i] * entrances[i] * apf_per[i]
                              for i in range(n_blocks)]
                total_apts_rc = sum(apts_per)

                # Застройщикті рандом таңдаймыз
                dev = random.choice(developers)

                rc = ResidentialComplex.objects.create(
                    developer=dev,
                    name=name,
                    description=(
                        f"{name} — {city} қаласындағы заманауи тұрғын үй кешені. "
                        f"{district} ауданы, {address}."
                    ),
                    address=address,
                    city=city,
                    district=district,
                    status=status,
                    deadline=rand_deadline() if status != 'ready' else None,
                    total_floors=max_fl,
                    total_apartments=total_apts_rc,
                    latitude=lat,
                    longitude=lon,
                )

                # Блоктар
                block_objs = Block.objects.bulk_create([
                    Block(
                        complex=rc,
                        number=i + 1,
                        name=f"Блок {i + 1}",
                        floors=floors_per[i],
                        entrances=entrances[i],
                        total_apartments=apts_per[i],
                    )
                    for i in range(n_blocks)
                ])

                # Пәтерлер
                apt_batch = []
                for idx, block in enumerate(block_objs):
                    for floor in range(1, floors_per[idx] + 1):
                        for _ in range(entrances[idx]):
                            for _ in range(apf_per[idx]):
                                atype  = random.choices(APT_TYPES, weights=APT_WEIGHTS)[0]
                                area   = rand_area(atype)
                                price  = rand_price(area, city)
                                status_apt = random.choices(APT_STATS, weights=APT_ST_W)[0]
                                apt_batch.append(Apartment(
                                    complex=rc,
                                    block=block,
                                    apartment_type=atype,
                                    floor=floor,
                                    area=area,
                                    price=price,
                                    status=status_apt,
                                ))
                                if len(apt_batch) >= self.BATCH:
                                    Apartment.objects.bulk_create(apt_batch)
                                    total_apts += len(apt_batch)
                                    apt_batch = []

                if apt_batch:
                    Apartment.objects.bulk_create(apt_batch)
                    total_apts += len(apt_batch)

                # Коммерциялық үй-жайлар
                coef = CITY_PRICE_COEF.get(city, 0.55)
                com_batch = []
                for block in block_objs:
                    n_spaces = random.randint(1, min(4, max(1, block.entrances)))
                    for _ in range(n_spaces):
                        size_cat = random.choices(SIZE_CATS, weights=SIZE_PROBS)[0]
                        a_min, a_max = SIZE_AREAS[size_cat]
                        area = round(random.uniform(a_min, a_max), 1)

                        price_psm = random.randint(400_000, 700_000)
                        com_price = Decimal(str(round(area * price_psm * coef, -3)))

                        monthly_rent = None
                        if random.random() < 0.90:
                            rent_psm     = random.randint(8_000, 18_000)
                            monthly_rent = Decimal(str(round(area * rent_psm * coef, -3)))

                        com_batch.append(CommercialSpace(
                            complex=rc,
                            block=block,
                            area=area,
                            price=com_price,
                            monthly_rent=monthly_rent,
                            status=random.choices(
                                ['free', 'booked', 'sold'],
                                weights=[60, 25, 15],
                            )[0],
                            floor=1,
                            size_category=size_cat,
                            description=(
                                f"{rc.name} ЖК-ның 1-қабатындағы коммерциялық үй-жай. "
                                f"Ауданы {area} м², {district}, {city}."
                            ),
                        ))

                CommercialSpace.objects.bulk_create(com_batch)
                total_com += len(com_batch)

                existing_names.add(name)
                created_this_city += 1
                total_rc += 1

            self.stdout.write(
                f"  ✓ {city:<16} — {created_this_city} ЖК | "
                f"застройщик: {dev.company_name}"
            )

        self.stdout.write(self.style.SUCCESS(
            f"\n✓ Дайын!\n"
            f"  Жаңа ЖК:              {total_rc:>6,}\n"
            f"  Жаңа пәтерлер:        {total_apts:>6,}\n"
            f"  Коммерциялық үй-жайлар: {total_com:>6,}"
        ))
