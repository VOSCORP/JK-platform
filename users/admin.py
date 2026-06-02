from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.html import format_html
from django.db.models import Count

from .models import CustomUser, DeveloperProfile


# ══════════════════════════════════════════════════════════════
#  DeveloperProfile Inline
# ══════════════════════════════════════════════════════════════

class DeveloperProfileInline(admin.StackedInline):
    model = DeveloperProfile
    can_delete = False
    verbose_name = "Застройщик профилі"
    fields = ('company_name', 'bin_number', 'description',
              'logo', 'website', 'is_verified')


# ══════════════════════════════════════════════════════════════
#  CustomUser
# ══════════════════════════════════════════════════════════════

@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = (
        'username', 'full_name', 'iin', 'role_badge', 'phone',
        'email', 'is_active', 'is_staff', 'created_at',
    )
    list_filter   = ('role', 'is_active', 'is_staff')
    search_fields = ('username', 'first_name', 'last_name', 'email', 'phone')
    ordering      = ('-created_at',)
    list_per_page = 50
    list_editable = ('is_active',)

    fieldsets = UserAdmin.fieldsets + (
        ('Қосымша', {
            'fields': ('role', 'phone', 'avatar', 'iin', 'gender', 'birth_date', 'middle_name', 'no_middle_name')
        }),
    )

    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Қосымша', {
            'fields': ('role', 'phone', 'email', 'iin', 'gender', 'birth_date', 'middle_name', 'no_middle_name')
        }),
    )

    inlines = []

    def get_inlines(self, request, obj=None):
        if obj and obj.role == 'developer':
            return [DeveloperProfileInline]
        return []

    def full_name(self, obj):
        return obj.get_full_name() or '—'
    full_name.short_description = "Аты-жөні"

    def role_badge(self, obj):
        colors = {
            'buyer':     '#6366f1',
            'developer': '#10b981',
            'admin':     '#ef4444',
        }
        color = colors.get(obj.role, '#6b7280')
        return format_html(
            '<span style="background:{};color:#fff;padding:2px 10px;'
            'border-radius:12px;font-size:12px">{}</span>',
            color, obj.get_role_display()
        )
    role_badge.short_description = "Рөл"

    actions = ['make_buyer', 'make_developer', 'activate_users', 'deactivate_users']

    def make_buyer(self, request, queryset):
        queryset.update(role='buyer')
        self.message_user(request, f"{queryset.count()} пайдаланушы 'Сатып алушы' болды.")
    make_buyer.short_description = "🛒 Сатып алушы рөлін бер"

    def make_developer(self, request, queryset):
        queryset.update(role='developer')
        self.message_user(request, f"{queryset.count()} пайдаланушы 'Застройщик' болды.")
    make_developer.short_description = "🏗️ Застройщик рөлін бер"

    def activate_users(self, request, queryset):
        queryset.update(is_active=True)
        self.message_user(request, f"{queryset.count()} пайдаланушы белсендірілді.")
    activate_users.short_description = "✅ Белсендіру"

    def deactivate_users(self, request, queryset):
        queryset.update(is_active=False)
        self.message_user(request, f"{queryset.count()} пайдаланушы өшірілді.")
    deactivate_users.short_description = "🚫 Өшіру"


# ══════════════════════════════════════════════════════════════
#  DeveloperProfile
# ══════════════════════════════════════════════════════════════

@admin.register(DeveloperProfile)
class DeveloperProfileAdmin(admin.ModelAdmin):
    list_display  = (
        'company_name', 'bin_number', 'user',
        'complexes_count', 'is_verified', 'logo_preview', 'created_at',
    )
    list_filter   = ('is_verified',)
    search_fields = ('company_name', 'bin_number', 'user__username')
    list_editable = ('is_verified',)
    readonly_fields = ('created_at', 'logo_preview')
    ordering      = ('-created_at',)

    fieldsets = (
        ('Компания', {
            'fields': ('user', 'company_name', 'bin_number', 'description',
                       'logo', 'logo_preview', 'website', 'is_verified')
        }),
        ('Қосылған күні', {
            'fields': ('created_at',)
        }),
    )

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
            _complexes_count=Count('complexes')
        )

    def complexes_count(self, obj):
        return obj._complexes_count
    complexes_count.short_description = "ЖК саны"
    complexes_count.admin_order_field = '_complexes_count'

    def logo_preview(self, obj):
        if obj.logo:
            return format_html(
                '<img src="{}" height="60" style="border-radius:8px"/>',
                obj.logo.url
            )
        return "—"
    logo_preview.short_description = "Логотип"

    actions = ['verify_developers', 'unverify_developers']

    def verify_developers(self, request, queryset):
        queryset.update(is_verified=True)
        self.message_user(request, f"{queryset.count()} застройщик верификацияланды.")
    verify_developers.short_description = "✅ Верификациялау"

    def unverify_developers(self, request, queryset):
        queryset.update(is_verified=False)
        self.message_user(request, f"{queryset.count()} застройщиктің верификациясы алынды.")
    unverify_developers.short_description = "❌ Верификацияны алу"