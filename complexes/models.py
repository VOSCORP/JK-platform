from django.db import models
from users.models import CustomUser, DeveloperProfile


class ResidentialComplex(models.Model):
    STATUS_CHOICES = (
        ('building', 'Салынуда'),
        ('ready', 'Тапсырылды'),
        ('planned', 'Жоспарда'),
    )
    developer = models.ForeignKey(DeveloperProfile, on_delete=models.CASCADE, related_name='complexes')
    name = models.CharField(max_length=200)
    description = models.TextField()
    address = models.CharField(max_length=300)
    city = models.CharField(max_length=100)
    district = models.CharField(max_length=100)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='building')
    deadline = models.DateField(null=True, blank=True)
    total_floors = models.IntegerField()
    total_apartments = models.IntegerField()
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class Block(models.Model):
    complex = models.ForeignKey(ResidentialComplex, on_delete=models.CASCADE, related_name='blocks')
    number = models.IntegerField()
    name = models.CharField(max_length=50, blank=True)
    floors = models.IntegerField()
    entrances = models.IntegerField(default=2)
    total_apartments = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.complex.name} — {self.number}-блок"


class Photo(models.Model):
    complex = models.ForeignKey(ResidentialComplex, on_delete=models.CASCADE, related_name='photos')
    image = models.ImageField(upload_to='complex_photos/')
    is_main = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.complex.name} - фото"


class Apartment(models.Model):
    STATUS_CHOICES = (
        ('free', 'Бос'),
        ('booked', 'Брондалған'),
        ('sold', 'Сатылған'),
    )
    TYPE_CHOICES = (
        ('studio', 'Студия'),
        ('1', '1 бөлмелі'),
        ('2', '2 бөлмелі'),
        ('3', '3 бөлмелі'),
        ('4+', '4+ бөлмелі'),
    )
    complex = models.ForeignKey(ResidentialComplex, on_delete=models.CASCADE, related_name='apartments')
    block = models.ForeignKey(Block, on_delete=models.CASCADE, related_name='apartments', null=True)
    apartment_type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    floor = models.IntegerField()
    area = models.FloatField()
    price = models.DecimalField(max_digits=15, decimal_places=2)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='free')
    plan_image = models.ImageField(upload_to='plans/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.complex.name} {self.block.number if self.block else ''}-блок — {self.get_apartment_type_display()}, {self.area} м²"


class CommercialSpace(models.Model):
    STATUS_CHOICES = (
        ('free', 'Бос'),
        ('booked', 'Брондалған'),
        ('sold', 'Сатылған'),
        ('rented', 'Жалға берілген'),
    )
    BUSINESS_SIZE_CHOICES = (
        ('tiny', 'Өте кішкентай (15-30 м²)'),
        ('small', 'Кішкентай (30-60 м²)'),
        ('medium', 'Орташа (60-120 м²)'),
        ('large', 'Үлкен (120-250 м²)'),
        ('xlarge', 'Өте үлкен (250+ м²)'),
    )
    complex = models.ForeignKey(ResidentialComplex, on_delete=models.CASCADE, related_name='commercial_spaces')
    block = models.ForeignKey(Block, on_delete=models.CASCADE, related_name='commercial_spaces', null=True)
    area = models.FloatField()
    price = models.DecimalField(max_digits=15, decimal_places=2)
    monthly_rent = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='free')
    floor = models.IntegerField(default=1)
    size_category = models.CharField(max_length=10, choices=BUSINESS_SIZE_CHOICES)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.complex.name} — коммерциялық {self.area} м²"


BUSINESS_TYPES = (
    ('pvz',         'ПВЗ (Ozon/Wildberries/JanaPost/Teez/СДЭК)'),
    ('grocery',     'Азық-түлік дүкені'),
    ('weapons',     'Қару-жарақ дүкені'),
    ('autoservice', 'СТО / Автосервис'),
    ('nightclub',   'Түнгі клуб'),
    ('paintball',   'Пейнтбол клубы'),
    ('restaurant',  'Мейрамхана'),
    ('fastfood',    'Донер / Самса нүктесі'),
    ('office',      'Офис / Коворкинг'),
    ('sales',       'Сату бөлімі'),
    ('bank',        'Банк'),
    ('clinic',      'Емхана / Стоматология / Клиника'),
    ('stationery',  'Канцелярия'),
    ('gaming',      'Ойын клубы'),
    ('hostel',      'Хостел'),
)

# Бизнес түріне қарай қажетті орын
BUSINESS_SIZE_MAP = {
    'pvz':         'tiny',
    'grocery':     'medium',
    'weapons':     'small',
    'autoservice': 'large',
    'nightclub':   'xlarge',
    'paintball':   'xlarge',
    'restaurant':  'large',
    'fastfood':    'tiny',
    'office':      'medium',
    'sales':       'small',
    'bank':        'large',
    'clinic':      'large',
    'stationery':  'small',
    'gaming':      'medium',
    'hostel':      'xlarge',
}

# ПВЗ үшін жеңілдік пайызы
BUSINESS_DISCOUNTS = {
    'pvz': 15,
}


class CommercialApplication(models.Model):
    TYPE_CHOICES = (
        ('buy', 'Сатып алу'),
        ('rent', 'Жалға алу'),
    )
    STATUS_CHOICES = (
        ('pending', 'Қарастырылуда'),
        ('approved', 'Бекітілді'),
        ('rejected', 'Қабылданбады'),
        ('completed', 'Аяқталды'),
    )
    user = models.ForeignKey('users.CustomUser', on_delete=models.CASCADE, related_name='commercial_applications')
    space = models.ForeignKey(CommercialSpace, on_delete=models.CASCADE, related_name='applications')
    business_type = models.CharField(max_length=20, choices=BUSINESS_TYPES)
    application_type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    business_name = models.CharField(max_length=200)
    bin_iin = models.CharField(max_length=12, help_text='Бизнес БИН немесе ИИН')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    comment = models.TextField(blank=True)
    discount_percent = models.IntegerField(default=0)
    final_price = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} — {self.business_name} ({self.get_business_type_display()})"

# class SocialProgram(models.Model):
#     name = models.CharField(max_length=200)
#     description = models.TextField()
#     max_price = models.DecimalField(max_digits=15, decimal_places=2)
#     min_down_payment = models.IntegerField(help_text="Бастапқы жарна пайызы")
#     interest_rate = models.FloatField(help_text="Сыйақы мөлшерлемесі %")
#     max_term = models.IntegerField(help_text="Максималды мерзім (жыл)")
#
#     def __str__(self):
#         return self.name


class SocialProgram(models.Model):
    TYPE_CHOICES = (
        ('discount', 'Жеңілдікті ипотека'),
        ('free', 'Тегін баспана'),
        ('partial', 'Ішінара өтеу'),
    )
    name = models.CharField(max_length=200)
    description = models.TextField()
    program_type = models.CharField(max_length=10, choices=TYPE_CHOICES, default='discount')
    max_price = models.DecimalField(max_digits=15, decimal_places=2)
    min_down_payment = models.IntegerField(help_text="Бастапқы жарна пайызы")
    interest_rate = models.FloatField(help_text="Сыйақы мөлшерлемесі %")
    max_term = models.IntegerField(help_text="Максималды мерзім (жыл)")
    state_covers_percent = models.IntegerField(default=0, help_text="Мемлекет өтейтін пайыз")
    # Шарттар
    for_single_mothers = models.BooleanField(default=False)
    for_military = models.BooleanField(default=False)
    for_students = models.BooleanField(default=False)
    for_veterans = models.BooleanField(default=False)
    for_large_families = models.BooleanField(default=False)
    for_medical = models.BooleanField(default=False)
    for_teachers = models.BooleanField(default=False)
    min_children = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class Application(models.Model):
    TYPE_CHOICES = (
        ('full', 'Толық төлем'),
        ('mortgage', 'Ипотека'),
        ('social', 'Әлеуметтік бағдарлама'),
    )
    STATUS_CHOICES = (
        ('pending', 'Қарастырылуда'),
        ('approved', 'Бекітілді'),
        ('rejected', 'Қабылданбады'),
        ('completed', 'Аяқталды'),
    )
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='applications')
    apartment = models.ForeignKey(Apartment, on_delete=models.CASCADE, related_name='applications')
    application_type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    social_program = models.ForeignKey(SocialProgram, on_delete=models.SET_NULL, null=True, blank=True)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} — {self.apartment}"


class MortgageCalculation(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='mortgage_calculations')
    apartment = models.ForeignKey(Apartment, on_delete=models.CASCADE)
    down_payment = models.DecimalField(max_digits=15, decimal_places=2)
    term_years = models.IntegerField()
    interest_rate = models.FloatField()
    monthly_payment = models.DecimalField(max_digits=15, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} — ипотека есебі"


class Review(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='reviews')
    complex = models.ForeignKey(ResidentialComplex, on_delete=models.CASCADE, related_name='reviews')
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)])
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} — {self.complex.name} ({self.rating}★)"


class Favorite(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name='favorites')
    complex = models.ForeignKey(ResidentialComplex, on_delete=models.CASCADE, related_name='favorited_by')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'complex')

    def __str__(self):
        return f"{self.user.username} — {self.complex.name}"


class PriceHistory(models.Model):
    apartment = models.ForeignKey(Apartment, on_delete=models.CASCADE, related_name='price_history')
    price = models.DecimalField(max_digits=15, decimal_places=2)
    date = models.DateField()

    def __str__(self):
        return f"{self.apartment} — {self.price}"