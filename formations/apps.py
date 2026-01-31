"""
Configuration de l'application formations
"""
from django.apps import AppConfig


class FormationsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'formations'
    verbose_name = 'Gestion des Formations'
    
    def ready(self):
        """
        Code à exécuter quand l'application est prête
        """
        # Import des signals si nécessaire
        # import formations.signals
        pass