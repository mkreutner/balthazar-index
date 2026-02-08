FROM python:3.14.3-trixie

# Arguments pour matcher l'utilisateur local
ARG USERNAME=developer
ARG USER_UID=1000
ARG USER_GID=1000

ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1
# On définit HOME sur /code pour que tout s'y installe
ENV HOME=/code

WORKDIR /code

# Installation des dépendances système
RUN apt-get update && apt-get install -y \
    libpq-dev gcc sudo curl \
    && apt-get clean

# Création de l'utilisateur avec /code comme HOME
RUN groupadd --gid $USER_GID $USERNAME \
    && useradd --uid $USER_UID --gid $USER_GID -d /code -s /bin/bash $USERNAME \
    && echo "$USERNAME ALL=(ALL) NOPASSWD: ALL" > /etc/sudoers.d/$USERNAME \
    && chmod 0440 /etc/sudoers.d/$USERNAME

# On donne la propriété du dossier /code à l'utilisateur AVANT de basculer
RUN chown -R $USER_UID:$USER_GID /code
RUN mkdir -p /code/media/brands/logos \
    && mkdir -p /code/media/competitors/logos \
    && chown -R $USER_UID:$USER_GID /code/media

# Installation des packages python
COPY --chown=$USER_UID:$USER_GID requirements.txt /code/
RUN pip install --no-cache-dir -r requirements.txt

# Ajout du chemin des scripts pip installés avec --user au PATH
ENV PATH="/code/.local/bin:${PATH}"

USER $USERNAME

# Le COPY final respecte aussi les droits
COPY --chown=$USER_UID:$USER_GID . /code/