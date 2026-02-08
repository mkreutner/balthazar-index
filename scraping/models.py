from django.db import models
from django.contrib.auth.models import User
from django.utils.translation import gettext_lazy as _

class TimeStampedModel(models.Model):
    """
    Classe abstraite pour gérer les métadonnées de création et modification.
    """
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name="%(class)s_created")
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name="%(class)s_updated")

    class Meta:
        abstract = True

class Competitor(TimeStampedModel):
    """
    Représente un site concurrent (ex: Panajou, IPLN).
    """
    name = models.CharField(max_length=100, unique=True)
    base_url = models.URLField(help_text="URL racine du site concurrent")
    logo = models.ImageField(upload_to="competitors/logos/", null=True, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class Brand(TimeStampedModel):
    """
    Marque des produits (ex: Canon, Nikon, Sony).
    """
    name = models.CharField(max_length=100, unique=True)
    logo = models.ImageField(upload_to="brands/logos/", null=True, blank=True)
    website_url = models.URLField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class Product(TimeStampedModel):
    """
    Référentiel produit interne.
    """
    internal_code = models.CharField(max_length=50, unique=True, help_text="Référence interne")
    ean = models.CharField(max_length=13, unique=True, db_index=True)
    name = models.CharField(max_length=255)
    description = models.TextField(null=True, blank=True)
    extended_description = models.TextField(null=True, blank=True)
    brand = models.ForeignKey(Brand, on_delete=models.PROTECT, related_name="products")
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.ean} - {self.name}"

class Matching(TimeStampedModel):
    """
    Lien entre un produit interne et sa fiche sur un site concurrent.
    """
    class ValidationState(models.TextChoices):
        PENDING = 'PENDING', _('En attente')
        AUTO_MATCHED = 'AUTO_MATCHED', _('Matché automatiquement')
        VALIDATED = 'VALIDATED', _('Validé par humain')
        REJECTED = 'REJECTED', _('Rejeté / Erreur')

    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name="matchings")
    competitor = models.ForeignKey(Competitor, on_delete=models.CASCADE, related_name="matchings")
    competitor_url = models.URLField(max_length=500, null=True, blank=True)
    
    # Données de prix (HT et TTC)
    price_excluded_tax = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    price_included_tax = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    # Indicateurs d'offre et stock
    is_special_offer = models.BooleanField(default=False)
    stock_count = models.IntegerField(default=0, help_text="0 si inconnu ou épuisé")
    
    # Statuts de réapprovisionnement (0: inconnu, 1: non, 2: oui)
    is_restocking = models.IntegerField(default=0)
    is_supplier_stockout = models.IntegerField(default=0)
    
    # Coûts logistiques
    delivery_cost = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    additional_cost = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    
    # Métadonnées du matching
    is_auto_matched = models.BooleanField(default=True)
    validation_state = models.CharField(
        max_length=20, 
        choices=ValidationState.choices, 
        default=ValidationState.PENDING
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ('product', 'competitor')

class PriceHistory(models.Model):
    """
    Historisation des prix pour analyse temporelle.
    """
    matching = models.ForeignKey(Matching, on_delete=models.CASCADE, related_name="history")
    price_ttc = models.DecimalField(max_digits=10, decimal_places=2)
    scraped_at = models.DateTimeField(auto_now_add=True)

class Setting(models.Model):
    """
    Configuration dynamique du système.
    """
    code = models.CharField(max_length=50, unique=True)
    value = models.CharField(max_length=255)
    description = models.TextField(null=True, blank=True)

    def __str__(self):
        return self.code