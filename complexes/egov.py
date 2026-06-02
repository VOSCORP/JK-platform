import random

SOCIAL_PROGRAMS = [
    'Бақытты Ана', 'Отан Қорғаушы', 'Қазақстанның Болашағы',
    '7-20-25', 'Баспана Хит', 'Жас Отбасы', 'Мәңгілік Ел',
    'Ардагер', 'Денсаулық', 'Білім', None, None, None,
]

LAST_NAMES_M = [
    'Сейтқалиев', 'Нұрланов', 'Әбдірахманов', 'Қасымов', 'Жақсыбеков',
    'Мұхамедов', 'Байғалиев', 'Тоқтаров', 'Әлімов', 'Дүйсебаев',
    'Сұлтанов', 'Ержанов', 'Қонаров', 'Омаров', 'Тәжібаев',
    'Ибрагимов', 'Болатов', 'Сабыров', 'Рахымов', 'Қарабаев',
    'Жұмабеков', 'Мамытов', 'Досмұхамбетов', 'Сейілов', 'Байжанов',
    'Нұрмағамбетов', 'Қожаев', 'Асқаров', 'Тілеуов', 'Бердібеков',
    'Шәкіров', 'Мұратов', 'Әлібеков', 'Дәуренов', 'Қалиев',
    'Жүнісов', 'Сарсенов', 'Тоқаев', 'Бисенов', 'Әшімов',
    'Нұрғалиев', 'Жолдасов', 'Серікбаев', 'Қабылов', 'Рүстемов',
    'Сүлейменов', 'Бақтыбеков', 'Қасенов', 'Әмірбеков', 'Жақыпов',
]

LAST_NAMES_F = [
    'Сейтқалиева', 'Нұрланова', 'Әбдірахманова', 'Қасымова', 'Жақсыбекова',
    'Мұхамедова', 'Байғалиева', 'Тоқтарова', 'Әлімова', 'Дүйсебаева',
    'Сұлтанова', 'Ержанова', 'Қонарова', 'Омарова', 'Тәжібаева',
    'Ибрагимова', 'Болатова', 'Сабырова', 'Рахымова', 'Қарабаева',
    'Жұмабекова', 'Мамытова', 'Досмұхамбетова', 'Сейілова', 'Байжанова',
    'Нұрмағамбетова', 'Қожаева', 'Асқарова', 'Тілеуова', 'Бердібекова',
    'Шәкірова', 'Мұратова', 'Әлібекова', 'Дәуренова', 'Қалиева',
    'Жүнісова', 'Сарсенова', 'Тоқаева', 'Бисенова', 'Әшімова',
    'Нұрғалиева', 'Жолдасова', 'Серікбаева', 'Қабылова', 'Рүстемова',
    'Сүлейменова', 'Бақтыбекова', 'Қасенова', 'Әмірбекова', 'Жақыпова',
]

FIRST_NAMES_M = [
    'Арман', 'Нұрлан', 'Дәурен', 'Бекзат', 'Ерлан',
    'Асқар', 'Тимур', 'Жасұлан', 'Алмас', 'Қайрат',
    'Серік', 'Мұрат', 'Азамат', 'Болат', 'Санжар',
    'Руслан', 'Данияр', 'Алибек', 'Нұржан', 'Ержан',
    'Бауыржан', 'Темірлан', 'Әділ', 'Мейрам', 'Жандос',
    'Саят', 'Ринат', 'Абай', 'Сұңқар', 'Тоғрұл',
    'Еркебұлан', 'Нәби', 'Мансұр', 'Әсет', 'Қуаныш',
    'Талғат', 'Сейіт', 'Нартай', 'Берік', 'Жақып',
    'Олжас', 'Рашид', 'Ұлан', 'Мади', 'Амір',
    'Зейнолла', 'Тұрар', 'Әмір', 'Ислам', 'Дінмұхамед',
]

FIRST_NAMES_F = [
    'Айгерім', 'Дина', 'Зарина', 'Мадина', 'Әсел',
    'Гүлнар', 'Сәуле', 'Назгүл', 'Айнұр', 'Жұлдыз',
    'Меруерт', 'Алия', 'Камила', 'Ақерке', 'Бақытгүл',
    'Нұргүл', 'Айдана', 'Сымбат', 'Ақмарал', 'Гүлжан',
    'Рәушан', 'Зухра', 'Ләйлә', 'Ұлбосын', 'Толқын',
    'Перизат', 'Назым', 'Ақбота', 'Әлия', 'Күнсұлу',
    'Жанар', 'Балжан', 'Тамара', 'Венера', 'Гүлбаршын',
    'Айслу', 'Нәзира', 'Рүкия', 'Ботакөз', 'Қарлығаш',
    'Шолпан', 'Мөлдір', 'Дәметкен', 'Гүлмира', 'Айжан',
    'Нұрия', 'Зәуре', 'Мариям', 'Әйгерім', 'Ақжол',
]

PATRONYMICS_M = [
    'Арманұлы', 'Нұрланұлы', 'Дәуренұлы', 'Бекзатұлы', 'Ерланұлы',
    'Асқарұлы', 'Тимурұлы', 'Жасұланұлы', 'Алмасұлы', 'Қайратұлы',
    'Серікұлы', 'Мұратұлы', 'Азаматұлы', 'Болатұлы', 'Санжарұлы',
    'Русланұлы', 'Данияpұлы', 'Алибекұлы', 'Нұржанұлы', 'Ержанұлы',
    'Бауыржанұлы', 'Темірланұлы', 'Әділұлы', 'Мейрамұлы', 'Жандосұлы',
    'Саятұлы', 'Ринатұлы', 'Абайұлы', 'Сұңқарұлы', 'Тоғрұлұлы',
    'Еркебұланұлы', 'Нәбиұлы', 'Мансұрұлы', 'Әсетұлы', 'Қуаныштұлы',
    'Талғатұлы', 'Сейітұлы', 'Нартайұлы', 'Берікұлы', 'Жақыпұлы',
    'Олжасұлы', 'Рашидұлы', 'Ұланұлы', 'Мадиұлы', 'Амірұлы',
    'Зейнолланұлы', 'Тұрарұлы', 'Әмірұлы', 'Исламұлы', 'Дінмұхамедұлы',
]

PATRONYMICS_F = [
    'Арманқызы', 'Нұрланқызы', 'Дәуренқызы', 'Бекзатқызы', 'Ерланқызы',
    'Асқарқызы', 'Тимурқызы', 'Жасұланқызы', 'Алмасқызы', 'Қайратқызы',
    'Серікқызы', 'Мұратқызы', 'Азаматқызы', 'Болатқызы', 'Санжарқызы',
    'Русланқызы', 'Данияpқызы', 'Алибекқызы', 'Нұржанқызы', 'Ержанқызы',
    'Бауыржанқызы', 'Темірланқызы', 'Әділқызы', 'Мейрамқызы', 'Жандосқызы',
    'Саятқызы', 'Ринатқызы', 'Абайқызы', 'Сұңқарқызы', 'Тоғрұлқызы',
    'Еркебұланқызы', 'Нәбиқызы', 'Мансұрқызы', 'Әсетқызы', 'Қуаныштқызы',
    'Талғатқызы', 'Сейітқызы', 'Нартайқызы', 'Берікқызы', 'Жақыпқызы',
    'Олжасқызы', 'Рашидқызы', 'Ұланқызы', 'Мадиқызы', 'Амірқызы',
    'Зейнолланқызы', 'Тұрарқызы', 'Әмірқызы', 'Исламқызы', 'Дінмұхамедқызы',
]

EMPLOYERS = [
    'ТОО «КазМұнайГаз»', 'АҚ «Қазақтелеком»', 'ТОО «Самұрық-Қазына»',
    'Мектеп №45', 'Қалалық аурухана №3', 'ЖШС «Технологиялар»',
    'АҚ «БТА Банк»', 'ТОО «Құрылыс Сервис»', 'АҚ «Halyk Bank»',
    'ТОО «Kaspi»', 'Университет', 'Полиция департаменті',
    'Әскери бөлім №1234', 'Медициналық орталық', 'ЖШС «Нұр Құрылыс»',
    'АҚ «Қазпошта»', 'ТОО «Алматы Энергия»', 'Балабақша №77',
    'ЖШС «IT Solutions»', 'АҚ «Air Astana»', 'ТОО «Агро Казахстан»',
    'Заң кеңсесі', 'Жеке кәсіпкер', 'Дизайн студиясы',
    'ТОО «Строй Групп»', 'АҚ «Forte Bank»', 'Мемлекеттік мекеме',
]


def get_egov_data(iin: str, user=None) -> dict:
    seed = int(iin[:8]) if iin.isdigit() and len(iin) == 12 else hash(iin)
    rng = random.Random(seed)

    # Жынысты профильден аламыз, болмаса ИИН-нен анықтаймыз
    if user and user.gender:
        gender = user.gender  # 'M' or 'F'
    else:
        gender = 'M' if (iin.isdigit() and len(iin) == 12 and int(iin[6]) % 2 == 1) else 'F' if (iin.isdigit() and len(iin) == 12) else rng.choice(['M', 'F'])

    first_name = rng.choice(FIRST_NAMES_M if gender == 'M' else FIRST_NAMES_F)
    last_name = rng.choice(LAST_NAMES_M if gender == 'M' else LAST_NAMES_F)
    middle_name = rng.choice(PATRONYMICS_M if gender == 'M' else PATRONYMICS_F)

    # Фамилияны жынысқа қарай өзгерту
    if gender == 'F':
        if last_name.endswith('ов'):
            last_name = last_name[:-2] + 'ова'
        elif last_name.endswith('ев'):
            last_name = last_name[:-2] + 'ева'
        elif last_name.endswith('ин'):
            last_name = last_name[:-2] + 'ина'

    birth_year = rng.randint(1970, 2003)
    birth_month = rng.randint(1, 12)
    birth_day = rng.randint(1, 28)
    age = 2026 - birth_year

    is_married = rng.random() < 0.55
    children_count = rng.randint(0, 5) if is_married else rng.randint(0, 2)
    has_ip = rng.random() < 0.2
    employer = rng.choice(EMPLOYERS) if not has_ip else 'Жеке кәсіпкер (ИП)'

    spouse = None
    if is_married:
        spouse_gender = 'F' if gender == 'M' else 'M'
        spouse_name = rng.choice(FIRST_NAMES_F if spouse_gender == 'F' else FIRST_NAMES_M)
        spouse_last = rng.choice(LAST_NAMES_F if spouse_gender == 'F' else LAST_NAMES_M)
        spouse = {
            'first_name': spouse_name,
            'last_name': spouse_last,
            'iin': str(rng.randint(100000000000, 999999999999)),
        }

    social_program = rng.choice(SOCIAL_PROGRAMS)

    is_single_mother = (gender == 'F' and not is_married and children_count > 0)
    is_military = rng.random() < 0.08
    is_student = age < 26 and rng.random() < 0.4
    is_veteran = age > 50 and rng.random() < 0.1
    is_large_family = children_count >= 4

    if is_single_mother:
        social_program = 'Бақытты Ана'
    elif is_military:
        social_program = 'Отан Қорғаушы'
    elif is_student:
        social_program = 'Қазақстанның Болашағы'
    elif is_veteran:
        social_program = 'Ардагер'
    elif is_large_family:
        social_program = 'Мәңгілік Ел'

    # Профильден нақты деректер (ФИО, туған күн, жынысы, тел)
    real_last_name   = (user.last_name   or last_name)   if user else last_name
    real_first_name  = (user.first_name  or first_name)  if user else first_name
    real_middle_name = (user.middle_name or middle_name) if user else middle_name

    if user and user.birth_date:
        real_birth_date = user.birth_date.strftime('%d.%m.%Y')
        real_age = 2026 - user.birth_date.year
    else:
        real_birth_date = f'{birth_day:02d}.{birth_month:02d}.{birth_year}'
        real_age = age

    real_gender = ('Ер' if user.gender == 'M' else 'Әйел') if (user and user.gender) else ('Ер' if gender == 'M' else 'Әйел')
    real_phone  = (user.phone or f'+7{rng.randint(700, 778)}{rng.randint(1000000, 9999999)}') if user else f'+7{rng.randint(700, 778)}{rng.randint(1000000, 9999999)}'

    return {
        'success': True,
        'iin': iin,
        'last_name': real_last_name,
        'first_name': real_first_name,
        'middle_name': real_middle_name,
        'birth_date': real_birth_date,
        'age': real_age,
        'gender': real_gender,
        'phone': real_phone,
        'employer': employer,
        'has_ip': has_ip,
        'is_married': is_married,
        'spouse': spouse,
        'children_count': children_count,
        'social_program': social_program,
        'is_single_mother': is_single_mother,
        'is_military': is_military,
        'is_student': is_student,
        'is_veteran': is_veteran,
        'is_large_family': is_large_family,
        'registration_address': 'Алматы қ., ' + rng.choice([
            'Бостандық ауданы', 'Медеу ауданы', 'Алмалы ауданы',
            'Ауэзов ауданы', 'Наурызбай ауданы', 'Алатау ауданы',
            'Жетісу ауданы', 'Түрксіб ауданы',
        ]),
    }