from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.utils.html import format_html
from django.db.models import Count, Sum, Avg
from django.urls import reverse
from django.utils.safestring import mark_safe

from .models import (
    ResidentialComplex, Block, Photo, Apartment,
    SocialProgram, Application, MortgageCalculation,
    Review, Favorite, PriceHistory,
)


# ══════════════════════════════════════════════════════════════
#  КАСТОМНЫЙ ЗАГОЛОВОК АДМИНКИ
# ══════════════════════════════════════════════════════════════

admin.site.site_header  = "JK Platform — Әкімші панелі"
admin.site.site_title   = "JK Admin"
admin.site.index_title  = "Басқару панелі"


# ══════════════════════════════════════════════════════════════
#  INLINE-классы
# ══════════════════════════════════════════════════════════════

class BlockInline(admin.TabularInline):
    model = Block
    extra = 0
    fields = ('number', 'name', 'floors', 'entrances', 'total_apartments')
    show_change_link = True


class PhotoInline(admin.TabularInline):
    model = Photo
    extra = 0
    fields = ('image', 'is_main', 'preview')
    readonly_fields = ('preview',)

    def preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" height="60" style="border-radius:6px"/>', obj.image.url)
        return "—"
    preview.short_description = "Алдын ала қарау"


class ApartmentInline(admin.TabularInline):
    model = Apartment
    extra = 0
    fields = ('apartment_type', 'floor', 'area', 'price', 'status')
    show_change_link = True
    max_num = 20  # инлайн тек 20 көрсетеді, себебі миллион бар


class PriceHistoryInline(admin.TabularInline):
    model = PriceHistory
    extra = 0
    fields = ('price', 'date')
    ordering = ('-date',)


# ══════════════════════════════════════════════════════════════
#  ResidentialComplex
# ══════════════════════════════════════════════════════════════

@admin.register(ResidentialComplex)
class ResidentialComplexAdmin(admin.ModelAdmin):
    list_display  = (
        'name', 'developer_name', 'city', 'district',
        'status_badge', 'total_apartments', 'blocks_count',
        'avg_price_display', 'deadline', 'created_at',
    )
    list_filter   = ('status', 'city', 'developer__company_name')
    search_fields = ('name', 'city', 'district', 'address',
                     'developer__company_name')
    readonly_fields = ('created_at', 'stats_panel')
    ordering      = ('-created_at',)
    list_per_page = 50

    fieldsets = (
        ('Негізгі ақпарат', {
            'fields': ('developer', 'name', 'description', 'status', 'deadline')
        }),
        ('Мекенжай', {
            'fields': ('address', 'city', 'district', 'latitude', 'longitude')
        }),
        ('Сипаттамалар', {
            'fields': ('total_floors', 'total_apartments')
        }),
        ('Статистика', {
            'fields': ('stats_panel',),
            'classes': ('collapse',),
        }),
        ('Қосылған күні', {
            'fields': ('created_at',),
        }),
    )

    inlines = [PhotoInline, BlockInline]

    def developer_name(self, obj):
        return obj.developer.company_name
    developer_name.short_description = "Застройщик"
    developer_name.admin_order_field = 'developer__company_name'

    def status_badge(self, obj):
        colors = {
            'building': '#f59e0b',
            'ready':    '#10b981',
            'planned':  '#6366f1',
        }
        color = colors.get(obj.status, '#6b7280')
        return format_html(
            '<span style="background:{};color:#fff;padding:2px 10px;'
            'border-radius:12px;font-size:12px">{}</span>',
            color, obj.get_status_display()
        )
    status_badge.short_description = "Мәртебе"

    def blocks_count(self, obj):
        return obj.blocks.count()
    blocks_count.short_description = "Блоктар"

    def avg_price_display(self, obj):
        avg = obj.apartments.aggregate(a=Avg('price'))['a']
        if avg:
            return f"{int(avg):,} ₸"
        return "—"
    avg_price_display.short_description = "Орт. баға"

    def stats_panel(self, obj):
        if not obj.pk:
            return "—"
        apts     = obj.apartments.count()
        free     = obj.apartments.filter(status='free').count()
        booked   = obj.apartments.filter(status='booked').count()
        sold     = obj.apartments.filter(status='sold').count()
        reviews  = obj.reviews.count()
        avg_rat  = obj.reviews.aggregate(a=Avg('rating'))['a']
        fav      = obj.favorited_by.count()
        return format_html(
            """
            <table style="border-collapse:collapse;font-size:13px">
              <tr><td style="padding:4px 12px;color:#6b7280">Барлық пәтер:</td>
                  <td><b>{}</b></td></tr>
              <tr><td style="padding:4px 12px;color:#10b981">Бос:</td>
                  <td><b>{}</b></td></tr>
              <tr><td style="padding:4px 12px;color:#f59e0b">Брондалған:</td>
                  <td><b>{}</b></td></tr>
              <tr><td style="padding:4px 12px;color:#ef4444">Сатылған:</td>
                  <td><b>{}</b></td></tr>
              <tr><td style="padding:4px 12px;color:#6366f1">Пікірлер:</td>
                  <td><b>{}</b> (орт. {}/5)</td></tr>
              <tr><td style="padding:4px 12px;color:#ec4899">Таңдаулылар:</td>
                  <td><b>{}</b></td></tr>
            </table>
            """,
            apts, free, booked, sold,
            reviews, f"{avg_rat:.1f}" if avg_rat else "—",
            fav,
        )
    stats_panel.short_description = "Статистика"

    actions = ['mark_ready', 'mark_building']

    def mark_ready(self, request, queryset):
        queryset.update(status='ready')
        self.message_user(request, f"{queryset.count()} ЖК 'Тапсырылды' деп белгіленді.")
    mark_ready.short_description = "✅ Тапсырылды деп белгіле"

    def mark_building(self, request, queryset):
        queryset.update(status='building')
        self.message_user(request, f"{queryset.count()} ЖК 'Салынуда' деп белгіленді.")
    mark_building.short_description = "🏗️ Салынуда деп белгіле"


# ══════════════════════════════════════════════════════════════
#  Block
# ══════════════════════════════════════════════════════════════

@admin.register(Block)
class BlockAdmin(admin.ModelAdmin):
    list_display  = ('__str__', 'complex', 'number', 'floors',
                     'entrances', 'total_apartments', 'actual_apartments')
    list_filter   = ('complex__city', 'complex__status')
    search_fields = ('complex__name', 'name')
    list_per_page = 100

    inlines = [ApartmentInline]

    def actual_apartments(self, obj):
        return obj.apartments.count()
    actual_apartments.short_description = "Нақты пәтер саны"


# ══════════════════════════════════════════════════════════════
#  Apartment
# ══════════════════════════════════════════════════════════════

@admin.register(Apartment)
class ApartmentAdmin(admin.ModelAdmin):
    list_display  = (
        'id', 'complex_link', 'block', 'apartment_type',
        'floor', 'area', 'price_display', 'status_badge', 'created_at',
    )
    list_filter   = (
        'status', 'apartment_type',
        'complex__city', 'complex__status',
    )
    search_fields = ('complex__name', 'block__name')
    readonly_fields = ('created_at',)
    list_per_page = 100
    ordering      = ('-created_at',)

    inlines = [PriceHistoryInline]

    fieldsets = (
        ('Пәтер', {
            'fields': ('complex', 'block', 'apartment_type', 'floor', 'area', 'plan_image')
        }),
        ('Баға және мәртебе', {
            'fields': ('price', 'status')
        }),
        ('Қосылған күні', {
            'fields': ('created_at',)
        }),
    )

    def complex_link(self, obj):
        url = reverse('admin:complexes_residentialcomplex_change', args=[obj.complex.pk])
        return format_html('<a href="{}">{}</a>', url, obj.complex.name)
    complex_link.short_description = "ЖК"

    def price_display(self, obj):
        return f"{int(obj.price):,} ₸"
    price_display.short_description = "Баға"
    price_display.admin_order_field = 'price'

    def status_badge(self, obj):
        colors = {'free': '#10b981', 'booked': '#f59e0b', 'sold': '#ef4444'}
        color = colors.get(obj.status, '#6b7280')
        return format_html(
            '<span style="background:{};color:#fff;padding:2px 10px;'
            'border-radius:12px;font-size:12px">{}</span>',
            color, obj.get_status_display()
        )
    status_badge.short_description = "Мәртебе"

    actions = ['mark_free', 'mark_booked', 'mark_sold']

    def mark_free(self, request, queryset):
        queryset.update(status='free')
        self.message_user(request, f"{queryset.count()} пәтер 'Бос' деп белгіленді.")
    mark_free.short_description = "🟢 Бос деп белгіле"

    def mark_booked(self, request, queryset):
        queryset.update(status='booked')
        self.message_user(request, f"{queryset.count()} пәтер 'Брондалған' деп белгіленді.")
    mark_booked.short_description = "🟡 Брондалған деп белгіле"

    def mark_sold(self, request, queryset):
        queryset.update(status='sold')
        self.message_user(request, f"{queryset.count()} пәтер 'Сатылған' деп белгіленді.")
    mark_sold.short_description = "🔴 Сатылған деп белгіле"


# ══════════════════════════════════════════════════════════════
#  SocialProgram
# ══════════════════════════════════════════════════════════════

@admin.register(SocialProgram)
class SocialProgramAdmin(admin.ModelAdmin):
    list_display  = (
        'name', 'program_type', 'interest_rate', 'min_down_payment',
        'state_covers_percent', 'max_term', 'conditions_badges', 'is_active',
    )
    list_filter   = ('program_type', 'is_active', 'for_single_mothers',
                     'for_military', 'for_students', 'for_large_families')
    search_fields = ('name', 'description')
    list_editable = ('is_active',)

    fieldsets = (
        ('Негізгі', {
            'fields': ('name', 'description', 'program_type', 'is_active')
        }),
        ('Қаржылық шарттар', {
            'fields': ('max_price', 'min_down_payment', 'interest_rate',
                       'max_term', 'state_covers_percent')
        }),
        ('Алушылар шарттары', {
            'fields': ('for_single_mothers', 'for_military', 'for_students',
                       'for_veterans', 'for_large_families', 'for_medical',
                       'for_teachers', 'min_children'),
            'classes': ('collapse',),
        }),
    )

    def conditions_badges(self, obj):
        badges = []
        if obj.for_single_mothers: badges.append('👩 Жалғызбасты ана')
        if obj.for_military:       badges.append('🎖️ Әскери')
        if obj.for_students:       badges.append('🎓 Студент')
        if obj.for_large_families: badges.append('👨‍👩‍👧‍👦 Көп балалы')
        if obj.for_medical:        badges.append('⚕️ Медик')
        if obj.for_teachers:       badges.append('📚 Мұғалім')
        if obj.for_veterans:       badges.append('🏅 Ветеран')
        return format_html(
            '<span style="font-size:12px">{}</span>',
            ' | '.join(badges) if badges else '—'
        )
    conditions_badges.short_description = "Шарттар"


# ══════════════════════════════════════════════════════════════
#  Application
# ══════════════════════════════════════════════════════════════

@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display  = (
        'id', 'user_link', 'apartment_link', 'application_type',
        'social_program', 'status_badge', 'created_at',
    )
    list_filter   = ('status', 'application_type', 'social_program',
                     'apartment__complex__city')
    search_fields = ('user__username', 'user__first_name', 'user__last_name',
                     'apartment__complex__name')
    readonly_fields = ('created_at',)
    ordering      = ('-created_at',)
    list_per_page = 50

    fieldsets = (
        ('Өтінім', {
            'fields': ('user', 'apartment', 'application_type', 'social_program')
        }),
        ('Мәртебе', {
            'fields': ('status', 'comment')
        }),
        ('Күні', {
            'fields': ('created_at',)
        }),
    )

    def user_link(self, obj):
        url = reverse('admin:users_customuser_change', args=[obj.user.pk])
        return format_html('<a href="{}">{}</a>', url, obj.user.get_full_name() or obj.user.username)
    user_link.short_description = "Пайдаланушы"

    def apartment_link(self, obj):
        url = reverse('admin:complexes_apartment_change', args=[obj.apartment.pk])
        return format_html('<a href="{}">{}</a>', url, str(obj.apartment)[:50])
    apartment_link.short_description = "Пәтер"

    def status_badge(self, obj):
        colors = {
            'pending':   '#f59e0b',
            'approved':  '#10b981',
            'rejected':  '#ef4444',
            'completed': '#6366f1',
        }
        color = colors.get(obj.status, '#6b7280')
        return format_html(
            '<span style="background:{};color:#fff;padding:2px 10px;'
            'border-radius:12px;font-size:12px">{}</span>',
            color, obj.get_status_display()
        )
    status_badge.short_description = "Мәртебе"

    actions = ['approve_applications', 'reject_applications', 'complete_applications']

    def approve_applications(self, request, queryset):
        queryset.update(status='approved')
        self.message_user(request, f"{queryset.count()} өтінім бекітілді.")
    approve_applications.short_description = "✅ Бекіту"

    def reject_applications(self, request, queryset):
        queryset.update(status='rejected')
        self.message_user(request, f"{queryset.count()} өтінім қабылданбады.")
    reject_applications.short_description = "❌ Қабылдамау"

    def complete_applications(self, request, queryset):
        queryset.update(status='completed')
        self.message_user(request, f"{queryset.count()} өтінім аяқталды.")
    complete_applications.short_description = "🏁 Аяқталды деп белгіле"


# ══════════════════════════════════════════════════════════════
#  MortgageCalculation
# ══════════════════════════════════════════════════════════════

@admin.register(MortgageCalculation)
class MortgageCalculationAdmin(admin.ModelAdmin):
    list_display  = (
        'id', 'user', 'apartment', 'down_payment_display',
        'term_years', 'interest_rate', 'monthly_payment_display', 'created_at',
    )
    list_filter   = ('term_years', 'apartment__complex__city')
    search_fields = ('user__username', 'apartment__complex__name')
    readonly_fields = ('created_at',)
    ordering      = ('-created_at',)
    list_per_page = 50

    def down_payment_display(self, obj):
        return f"{int(obj.down_payment):,} ₸"
    down_payment_display.short_description = "Бастапқы жарна"

    def monthly_payment_display(self, obj):
        return f"{int(obj.monthly_payment):,} ₸/ай"
    monthly_payment_display.short_description = "Ай сайынғы төлем"


# ══════════════════════════════════════════════════════════════
#  Review
# ══════════════════════════════════════════════════════════════

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display  = ('id', 'user', 'complex', 'stars', 'short_text', 'created_at')
    list_filter   = ('rating', 'complex__city')
    search_fields = ('user__username', 'complex__name', 'text')
    readonly_fields = ('created_at',)
    ordering      = ('-created_at',)

    def stars(self, obj):
        return '⭐' * obj.rating
    stars.short_description = "Рейтинг"

    def short_text(self, obj):
        return obj.text[:80] + '...' if len(obj.text) > 80 else obj.text
    short_text.short_description = "Мәтін"


# ══════════════════════════════════════════════════════════════
#  Favorite
# ══════════════════════════════════════════════════════════════

@admin.register(Favorite)
class FavoriteAdmin(admin.ModelAdmin):
    list_display  = ('id', 'user', 'complex', 'created_at')
    list_filter   = ('complex__city',)
    search_fields = ('user__username', 'complex__name')
    readonly_fields = ('created_at',)
    ordering      = ('-created_at',)


# ══════════════════════════════════════════════════════════════
#  Photo
# ══════════════════════════════════════════════════════════════

@admin.register(Photo)
class PhotoAdmin(admin.ModelAdmin):
    list_display  = ('id', 'complex', 'is_main', 'preview')
    list_filter   = ('is_main',)
    search_fields = ('complex__name',)

    def preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" height="50" style="border-radius:6px"/>', obj.image.url)
        return "—"
    preview.short_description = "Сурет"


# ══════════════════════════════════════════════════════════════
#  PriceHistory
# ══════════════════════════════════════════════════════════════

@admin.register(PriceHistory)
class PriceHistoryAdmin(admin.ModelAdmin):
    list_display  = ('id', 'apartment', 'price_display', 'date')
    list_filter   = ('date',)
    search_fields = ('apartment__complex__name',)
    ordering      = ('-date',)

    def price_display(self, obj):
        return f"{int(obj.price):,} ₸"
    price_display.short_description = "Баға"