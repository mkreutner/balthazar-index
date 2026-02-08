from celery import shared_task
from .models import Matching, Product, Competitor, Setting
import httpx
import random
import time
from django.utils import timezone

@shared_task(name="sync_all_matchings")
def sync_all_matchings():
    """
    Tâche principale de synchronisation. 
    Récupère les produits dont le matching est ancien et lance la recherche.
    """
    # Récupération de la durée de validité depuis la table Setting
    validity_setting = Setting.objects.filter(code='MATCHING_VALIDITY_DAYS').first()
    days = int(validity_setting.value) if validity_setting else 3
    
    # On cherche les matchings expirés ou en échec
    threshold_date = timezone.now() - timezone.timedelta(days=days)
    pending_matchings = Matching.objects.filter(
        models.Q(updated_at__lt=threshold_date) | models.Q(status='FAILED'),
        is_active=True
    )[:50] # On limite à 50 par passe pour rester discret

    for matching in pending_matchings:
        # On délègue à une sous-tâche pour chaque produit (parallélisation possible)
        scrape_product_task.delay(matching.id)

@shared_task
def scrape_product_task(matching_id):
    """
    Effectue le scraping réel pour un produit donné chez un concurrent.
    """
    matching = Matching.objects.get(id=matching_id)
    # Logique de ton ancien script adaptée aux modèles Django...
    # Update matching.price_included_tax, matching.status, etc.
    matching.save()