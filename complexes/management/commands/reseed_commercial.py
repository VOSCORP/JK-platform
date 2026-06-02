"""
Management command: reseed_commercial.py

Тек коммерциялық үй-жайларды қайта жасайды.
Барлық ЖК, Apartment, User деректері сақталады.

Запуск:
    python manage.py reseed_commercial
    python manage.py reseed_commercial --dry-run
"""

import random
from decimal import Decimal

from django.core.management.base import BaseCommand

from complexes.models import ResidentialComplex, Block, CommercialSpace


# Медеу ауданы — қымбат аудан
PREMIUM_DISTRICTS = {'Медеу'}

# Қалаға байланысты макс баға
CITY_MAX_PRICE = {
    'Алматы':    20_000_000,
    'Астана':    18_000_000,
    'Атырау':    15_000_000,
    'Шымкент':   10_000_000,
    'Қарағанды': 9_000_000,
    'Ақтобе':    8_000_000,
    'Павлодар':  7_500_000,
    'Өскемен':   7_500_000,
    'Тараз':     7_000_000,
    'Семей':     7_000_000,
    'Орал':      6_500_000,
    'Қостанай':  6_500_000,
    'Қызылорда': 6_000_000,
    'Петропавл': 6_000_000,
}

SIZE_AREAS = {
    'tiny':   (15,  30),
    'small':  (30,  60),
    'medium': (60,  120),
    'large':  (120, 250),
    'xlarge': (250, 450),
}
SIZE_WEIGHTS = ['tiny', 'small', 'medium', 'large', 'xlarge']
SIZE_PROBS   = [0.25, 0.30, 0.25, 0.15, 0.05]
STATUS_CHOICES = ['free', 'free', 'free', 'booked', 'sold']


def make_space(rc, block):
    is_medeu = (rc.city == 'Алматы' and rc.district in PREMIUM_DISTRICTS)
    city_max = CITY_MAX_PRICE.get(rc.city, 8_000_000)

    size_cat = random.choices(SIZE_WEIGHTS, weights=SIZE_PROBS)[0]
    area_min, area_max = SIZE_AREAS[size_cat]
    area = round(random.uniform(area_min, area_max), 1)

    if is_medeu:
        price_per_sqm = random.randint(400_000, 1_000_000)
        raw_price = area * price_per_sqm
        raw_price = max(20_000_000, min(raw_price, 250_000_000))
    else:
        price_per_sqm = random.randint(80_000, 350_000)
        raw_price = area * price_per_sqm
        raw_price = min(raw_price, city_max)
        raw_price = max(raw_price, 3_000_000)

    price = Decimal(str(round(raw_price, -3)))

    monthly_rent = None
    if random.random() < 0.6:
        rent_per_sqm = random.randint(15_000, 40_000) if is_medeu else random.randint(3_000, 10_000)
        monthly_rent = Decimal(str(round(area * rent_per_sqm, -3)))

    return CommercialSpace(
        complex=rc,
        block=block,
        area=area,
        price=price,
        monthly_rent=monthly_rent,
        status=random.choice(STATUS_CHOICES),
        floor=1,
        size_category=size_cat,
        description=(
            f"{rc.name} ЖК-ның 1-қабатындағы коммерциялық үй-жай. "
            f"Ауданы {area} м², {rc.district} ауданы, {rc.city}."
        ),
    )


class Command(BaseCommand):
    help = 'Барлық CommercialSpace жойып, қайта жасайды (ЖК/Apartment/User сақталады)'

    def add_arguments(self, parser):
        parser.add_argument('--dry-run', action='store_true', help='Жазбай тек санды көрсет')

    def handle(self, *args, **options):
        dry = options['dry_run']

        old_count = CommercialSpace.objects.count()
        self.stdout.write(f'Бұрынғы CommercialSpace саны: {old_count:,}')

        if dry:
            complexes = ResidentialComplex.objects.prefetch_related('blocks').all()
            est = sum(
                sum(random.randint(1, min(4, max(1, b.entrances))) for b in rc.blocks.all())
                for rc in complexes
            )
            self.stdout.write(self.style.WARNING(f'--dry-run: шамамен {est:,} жасалар еді. Жазылмады.'))
            return

        # 1. Барлық коммерцияларды жою
        self.stdout.write('Ескі CommercialSpace жойылуда...')
        CommercialSpace.objects.all().delete()
        self.stdout.write(self.style.WARNING('  Жойылды.'))

        # 2. Жаңаларын жасау
        complexes = ResidentialComplex.objects.prefetch_related('blocks').all()
        total_rc = complexes.count()
        self.stdout.write(f'ЖК саны: {total_rc:,} — коммерциялық үй-жайлар жасалуда...')

        batch = []
        total = 0
        BATCH_SIZE = 500

        for i, rc in enumerate(complexes, 1):
            for block in rc.blocks.all():
                n = random.randint(1, min(4, max(1, block.entrances)))
                for _ in range(n):
                    batch.append(make_space(rc, block))

                if len(batch) >= BATCH_SIZE:
                    CommercialSpace.objects.bulk_create(batch)
                    total += len(batch)
                    batch = []

            if i % 50 == 0 or i == total_rc:
                self.stdout.write(f'  [{i}/{total_rc}] Жасалды: {total + len(batch):,}')

        if batch:
            CommercialSpace.objects.bulk_create(batch)
            total += len(batch)

        self.stdout.write(self.style.SUCCESS(
            f'\n✓ Дайын! Жаңа CommercialSpace: {total:,}'
        ))
