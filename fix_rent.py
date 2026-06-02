import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'jk_platform.settings')
django.setup()

from decimal import Decimal
import random
from complexes.models import CommercialSpace

spaces = CommercialSpace.objects.filter(monthly_rent__isnull=True)
print(f"Жалға бағасы жоқ: {spaces.count()} үй-жай")

updated = []
for space in spaces:
    rent_per_sqm = random.randint(8000, 18000)
    coef = 1.0  # Алматы
    monthly_rent = Decimal(str(round(float(space.area) * rent_per_sqm * coef, -3)))
    space.monthly_rent = monthly_rent
    updated.append(space)

CommercialSpace.objects.bulk_update(updated, ['monthly_rent'], batch_size=5000)
print(f"✅ {len(updated)} үй-жайға жалға бағасы қосылды!")