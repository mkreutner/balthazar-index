set shell := ["bash", "-c"]

# Variables pour les droits (récupère ton UID/GID actuel)
UID := `id -u`
GID := `id -g`

# Construit l'image Docker avec les bons droits
build:
    docker compose build --build-arg USER_UID={{UID}} --build-arg USER_GID={{GID}}

# Initialise le projet (À ne lancer qu'une fois au début)
bootstrap: build
    docker compose run --rm web django-admin startproject core .
    docker compose run --rm web python manage.py startapp scraping
    @echo "✅ Projet créé ! Propriétaire : {{UID}}:{{GID}}"

# Lance les containers en arrière-plan
up:
    docker compose up -d

# Arrête les containers
down:
    docker compose down

status: 
    docker compose ps -a

# Applique les migrations
migrate:
    docker compose exec web python manage.py makemigrations
    docker compose exec web python manage.py migrate

# Crée l'admin (Interactive)
superuser:
    docker compose exec web python manage.py createsuperuser

# Logs en temps réel
logs:
    docker compose logs -f web

# Nettoyage complet (attention, supprime la DB)
reset:
    docker compose down -v
    sudo rm -rf .cache .local __pycache__
    just build
    just up