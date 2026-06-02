from django.contrib.auth.models import AbstractUser
from django.db import models

class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('buyer', 'Сатып алушы'),
        ('developer', 'Застройщик'),
        ('admin', 'Әкімші'),
    )
    GENDER_CHOICES = (
        ('M', 'Ер'),
        ('F', 'Әйел'),
    )
    middle_name = models.CharField(max_length=100, blank=True, default='')
    no_middle_name = models.BooleanField(default=False)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='buyer')
    phone = models.CharField(max_length=20, blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    iin = models.CharField(max_length=12, blank=True, unique=True, null=True)
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, blank=True)
    birth_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def is_buyer(self):
        return self.role == 'buyer'

    def is_developer(self):
        return self.role == 'developer'

    def is_admin(self):
        return self.role == 'admin'

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"


class DeveloperProfile(models.Model):
    user = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='developer_profile')
    company_name = models.CharField(max_length=200)
    bin_number = models.CharField(max_length=12, unique=True)  # БИН
    description = models.TextField(blank=True)
    logo = models.ImageField(upload_to='logos/', blank=True, null=True)
    website = models.URLField(blank=True)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.company_name