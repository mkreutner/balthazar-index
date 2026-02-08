from django.contrib import admin
from django.utils.html import format_html
from import_export.admin import ImportExportModelAdmin
from .models import Brand, Competitor, Product, Matching, PriceHistory, Setting

# --- Formatage des logos pour l'affichage ---
def display_logo(obj):
    if obj.logo:
        return format_html('<img src="{}" style="width: 45px; height: auto; border-radius: 4px;" />', obj.logo.url)
    return "Aucun logo"
display_logo.short_description = 'Logo'

@admin.register(Brand)
class BrandAdmin(ImportExportModelAdmin):
    list_display = (display_logo, 'name', 'is_active', 'updated_at')
    list_filter = ('is_active',)
    search_fields = ('name',)

@admin.register(Competitor)
class CompetitorAdmin(ImportExportModelAdmin):
    list_display = (display_logo, 'name', 'base_url', 'is_active')
    list_filter = ('is_active',)
    search_fields = ('name',)

@admin.register(Product)
class ProductAdmin(ImportExportModelAdmin):
    list_display = ('ean', 'internal_code', 'brand', 'name', 'is_active')
    list_filter = ('brand', 'is_active')
    search_fields = ('ean', 'name', 'internal_code')
    # Permet d'éditer la marque directement dans la liste
    list_editable = ('is_active',)

@admin.register(Matching)
class MatchingAdmin(ImportExportModelAdmin):
    list_display = ('product', 'competitor', 'price_included_tax', 'stock_count', 'validation_state')
    list_filter = ('competitor', 'validation_state', 'is_special_offer')
    search_fields = ('product__name', 'product__ean', 'competitor__name')
    readonly_fields = ('price_excluded_tax', 'price_included_tax')
    
    # Organisation par sections dans l'édition
    fieldsets = (
        ('Relation', {'fields': ('product', 'competitor', 'competitor_url')}),
        ('Prix & Stock', {'fields': ('price_excluded_tax', 'price_included_tax', 'is_special_offer', 'stock_count')}),
        ('Statut', {'fields': ('validation_state', 'is_active', 'is_auto_matched')}),
    )

@admin.register(PriceHistory)
class PriceHistoryAdmin(admin.ModelAdmin):
    list_display = ('matching', 'price_ttc', 'scraped_at')
    list_filter = ('scraped_at',)
    # On ne veut généralement pas modifier l'historique
    def has_add_permission(self, request): return False

@admin.register(Setting)
class SettingAdmin(admin.ModelAdmin):
    list_display = ('code', 'value', 'description')