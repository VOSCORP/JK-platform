import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'jk_platform.settings')
django.setup()

from users.models import CustomUser, DeveloperProfile
from complexes.models import ResidentialComplex

# Дұрыс логиндер (load_data.py-дан)
CORRECT_USERNAMES = [
    'bazisa', 'bigroup', 'qazaqstroy', 'sabagroup', 'exclusive',
    'elitstroy', 'novec', 'corpbek', 'dialgroup', 'rams',
    'kazsmу', 'everest', 'svoydom', 'sensata'
]

# Қате логиндер (dev_1_bazisa, dev_2_bigroup т.б.)
bad_users = CustomUser.objects.filter(role='developer').exclude(username__in=CORRECT_USERNAMES)
print(f"Қате застройщиктер: {bad_users.count()}")

for user in bad_users:
    try:
        profile = user.developer_profile
        company = profile.company_name

        # Дұрыс профильді тап
        correct_profile = DeveloperProfile.objects.filter(
            company_name=company,
            user__username__in=CORRECT_USERNAMES
        ).first()

        if correct_profile:
            # Барлық ЖК-ларды дұрыс профильге ауыстыр
            moved = ResidentialComplex.objects.filter(developer=profile).update(developer=correct_profile)
            print(f"  {company}: {moved} ЖК ауыстырылды → {correct_profile.user.username}")
            profile.delete()
            user.delete()
        else:
            print(f"  {company}: дұрыс профиль табылмады, өшірілмеді")
    except Exception as e:
        print(f"  Қате: {e}")

print("\n✅ Дубликаттар өшірілді!")
print(f"Қалған застройщиктер: {DeveloperProfile.objects.count()}")