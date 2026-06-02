import random


CREDIT_HISTORY_LEVELS = [
    ('excellent', 'Өте жақсы', 85, 100),
    ('good', 'Жақсы', 65, 84),
    ('average', 'Орташа', 45, 64),
    ('bad', 'Нашар', 20, 44),
    ('none', 'Тарих жоқ', 0, 19),
]

BANKS = [
    ('kaspi', 'Kaspi Bank', 16.5),
    ('halyk', 'Halyk Bank', 14.0),
    ('jusan', 'Jusan Bank', 15.5),
    ('forte', 'ForteBank', 15.0),
    ('bcc', 'Bank CenterCredit', 14.5),
    ('otbasy', 'Отбасы банк', 5.0),
]


def get_kaspi_data(iin: str) -> dict:
    """
    ИИН бойынша Kaspi Bank базасынан деректер алу (имитация)
    """
    seed = int(iin[:9]) if iin.isdigit() and len(iin) == 12 else hash(iin) + 1
    rng = random.Random(seed + 42)

    # Кредит скоры
    score = rng.randint(0, 100)

    # Деңгей анықтау
    credit_level = 'none'
    credit_label = 'Тарих жоқ'
    for level, label, min_s, max_s in CREDIT_HISTORY_LEVELS:
        if min_s <= score <= max_s:
            credit_level = level
            credit_label = label
            break

    # Ай сайынғы табыс
    income_ranges = {
        'excellent': (500000, 2000000),
        'good': (300000, 800000),
        'average': (150000, 400000),
        'bad': (80000, 200000),
        'none': (60000, 150000),
    }
    min_inc, max_inc = income_ranges[credit_level]
    monthly_income = rng.randint(min_inc, max_inc)

    # Активті несиелер
    active_loans = rng.randint(0, 3) if credit_level in ('good', 'average') else rng.randint(0, 1)
    active_loans_amount = rng.randint(0, 5000000) * active_loans

    # Максималды ипотека сомасы (табыстың 40%-ы)
    max_monthly_payment = int(monthly_income * 0.4)

    # Ипотека мақұлдануы
    can_get_mortgage = score >= 45 and monthly_income >= 100000

    # Ұсынылатын банктер
    recommended_banks = []
    for bank_id, bank_name, rate in BANKS:
        if credit_level == 'excellent' or (credit_level == 'good' and bank_id != 'kaspi'):
            recommended_banks.append({
                'id': bank_id,
                'name': bank_name,
                'rate': rate,
            })
        elif credit_level == 'average' and bank_id in ('otbasy', 'halyk'):
            recommended_banks.append({
                'id': bank_id,
                'name': bank_name,
                'rate': rate + 2,
            })

    if not recommended_banks:
        recommended_banks = [{'id': 'otbasy', 'name': 'Отбасы банк', 'rate': 5.0}]

    return {
        'success': True,
        'iin': iin,
        'credit_score': score,
        'credit_level': credit_level,
        'credit_label': credit_label,
        'monthly_income': monthly_income,
        'active_loans': active_loans,
        'active_loans_amount': active_loans_amount,
        'max_monthly_payment': max_monthly_payment,
        'can_get_mortgage': can_get_mortgage,
        'recommended_banks': recommended_banks,
        'last_updated': '26.05.2026',
    }


def calculate_mortgage(price, down_payment, term_years, interest_rate):
    """
    Ипотека ай сайынғы төлемін есептеу
    """
    principal = float(price) - float(down_payment)
    if principal <= 0:
        return 0
    monthly_rate = float(interest_rate) / 100 / 12
    n = int(term_years) * 12
    if monthly_rate == 0:
        return round(principal / n, 2)
    monthly = principal * (monthly_rate * (1 + monthly_rate) ** n) / ((1 + monthly_rate) ** n - 1)
    return round(monthly, 2)