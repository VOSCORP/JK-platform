import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'jk_platform.settings')
django.setup()

from complexes.models import SocialProgram

updates = [
    ('7-20-25',                  'discount', 7.0,  20, 25, 0),
    ('Баспана Хит',              'discount', 8.5,  20, 20, 0),
    ('Нұрлы жер',                'discount', 12.0, 30, 15, 0),
    ('Бақытты Ана',              'free',     0.0,  0,  0,  100),
    ('Отан Қорғаушы',            'free',     0.0,  0,  0,  100),
    ('Қазақстанның Болашағы',    'partial',  7.0,  10, 25, 50),
    ('Жас Отбасы',               'discount', 6.0,  10, 25, 0),
    ('Мәңгілік Ел',              'discount', 5.5,  10, 25, 0),
    ('Ардагер',                  'partial',  0.0,  0,  20, 70),
    ('Ауыл Баспанасы',           'discount', 2.0,  10, 20, 0),
    ('Цифрлы Қазақстан',         'free',     0.0,  0,  0,  100),
    ('Денсаулық',                'discount', 9.5,  10, 25, 0),
    ('Білім',                    'discount', 11.0, 10, 25, 0),
    ('Жасыл Ел',                 'discount', 13.5, 15, 25, 0),
    ('Зейнеткер',                'discount', 4.0,  5,  15, 0),
]

for name, ptype, rate, down, term, covers in updates:
    try:
        p = SocialProgram.objects.get(name=name)
        p.program_type = ptype
        p.interest_rate = rate
        p.min_down_payment = down
        p.max_term = term
        p.state_covers_percent = covers
        p.save()
        print(f"✅ {name} — {rate}% | өтеу: {covers}%")
    except SocialProgram.DoesNotExist:
        print(f"❌ {name} табылмады")

print("\n🎉 Бағдарламалар жаңартылды!")