"""
Modèles de données pour l'application de gestion des formations
"""
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError
import os


class Direction(models.Model):
    """Directions/Départements de l'entreprise"""
    nom = models.CharField(max_length=200, unique=True)
    description = models.TextField(blank=True, null=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['nom']
        verbose_name = 'Direction'
        verbose_name_plural = 'Directions'
    
    def __str__(self):
        return self.nom


class Directeur(models.Model):
    """Profil Directeur lié à un utilisateur"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='directeur_profile')
    direction = models.ForeignKey(Direction, on_delete=models.SET_NULL, null=True, related_name='directeurs')
    telephone = models.CharField(max_length=20, blank=True, null=True)
    date_nomination = models.DateField(blank=True, null=True)
    photo = models.ImageField(upload_to='photos_directeurs/', blank=True, null=True)
    
    class Meta:
        ordering = ['user__last_name']
        verbose_name = 'Directeur'
        verbose_name_plural = 'Directeurs'
    
    def __str__(self):
        return f"{self.user.get_full_name()} - {self.direction}"
    
    def a_deja_demande(self):
        """Vérifie si le directeur a déjà soumis une demande"""
        return self.demandes.exists()


class Responsable(models.Model):
    """Profil Responsable de formation lié à un utilisateur"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='responsable_profile')
    telephone = models.CharField(max_length=20, blank=True, null=True)
    specialite = models.CharField(max_length=200, blank=True, null=True)
    photo = models.ImageField(upload_to='photos_responsables/', blank=True, null=True)
    
    class Meta:
        ordering = ['user__last_name']
        verbose_name = 'Responsable de Formation'
        verbose_name_plural = 'Responsables de Formation'
    
    def __str__(self):
        return f"{self.user.get_full_name()} - Responsable Formation"


class Employe(models.Model):
    """Employés de l'entreprise"""
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    telephone = models.CharField(max_length=20, blank=True, null=True)
    direction = models.ForeignKey(Direction, on_delete=models.CASCADE, related_name='employes')
    poste = models.CharField(max_length=200)
    date_embauche = models.DateField()
    photo = models.ImageField(upload_to='photos_employes/', blank=True, null=True)
    actif = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['nom', 'prenom']
        verbose_name = 'Employé'
        verbose_name_plural = 'Employés'
    
    def __str__(self):
        return f"{self.nom} {self.prenom} - {self.direction}"
    
    def get_full_name(self):
        return f"{self.prenom} {self.nom}"


class Formation(models.Model):
    """Formations disponibles"""
    titre = models.CharField(max_length=300)
    description = models.TextField()
    duree_jours = models.IntegerField(validators=[MinValueValidator(1)])
    budget_unitaire = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        validators=[MinValueValidator(0)]
    )
    organisme = models.CharField(max_length=200)
    lieu = models.CharField(max_length=200)
    date_debut = models.DateField()
    date_fin = models.DateField()
    capacite_max = models.IntegerField(validators=[MinValueValidator(1)])
    domaine = models.CharField(max_length=200)
    actif = models.BooleanField(default=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-date_creation']
        verbose_name = 'Formation'
        verbose_name_plural = 'Formations'
    
    def __str__(self):
        return f"{self.titre} - {self.organisme}"
    
    def clean(self):
        if self.date_fin and self.date_debut and self.date_fin < self.date_debut:
            raise ValidationError("La date de fin doit être postérieure à la date de début")
    
    def get_budget_total(self):
        """Calcule le budget total si des employés sont inscrits"""
        nb_employes = self.employes_inscrits.count()
        return self.budget_unitaire * nb_employes


class DemandeFormation(models.Model):
    """Demandes de formation soumises par les directeurs"""
    
    STATUT_CHOICES = [
        ('envoyee', 'Envoyée'),
        ('en_cours', 'En cours de traitement'),
        ('acceptee', 'Acceptée'),
        ('refusee', 'Refusée'),
        ('en_attente', 'En attente'),
    ]
    
    directeur = models.ForeignKey(Directeur, on_delete=models.CASCADE, related_name='demandes')
    formations = models.ManyToManyField(Formation, related_name='demandes')
    employes = models.ManyToManyField(Employe, related_name='demandes_formation')
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='envoyee')
    commentaire_directeur = models.TextField(blank=True, null=True)
    commentaire_responsable = models.TextField(blank=True, null=True)
    date_demande = models.DateTimeField(auto_now_add=True)
    date_traitement = models.DateTimeField(blank=True, null=True)
    traite_par = models.ForeignKey(
        Responsable, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True,
        related_name='demandes_traitees'
    )
    
    class Meta:
        ordering = ['-date_demande']
        verbose_name = 'Demande de Formation'
        verbose_name_plural = 'Demandes de Formation'
    
    def __str__(self):
        return f"Demande de {self.directeur.user.get_full_name()} - {self.statut}"
    
    def clean(self):
        """Validation des règles métier"""
        # Vérifier le nombre de formations (max 3)
        if self.pk and self.formations.count() > 3:
            raise ValidationError("Une demande ne peut contenir plus de 3 formations")
        
        # Vérifier le nombre d'employés (2 à 10)
        if self.pk:
            nb_employes = self.employes.count()
            if nb_employes < 2:
                raise ValidationError("Une demande doit contenir au moins 2 employés")
            if nb_employes > 10:
                raise ValidationError("Une demande ne peut contenir plus de 10 employés")
    
    def get_budget_total(self):
        """Calcule le budget total de la demande"""
        total = 0
        nb_employes = self.employes.count()
        for formation in self.formations.all():
            total += formation.budget_unitaire * nb_employes
        return total
    
    def get_nb_formations(self):
        return self.formations.count()
    
    def get_nb_employes(self):
        return self.employes.count()
    
    def est_modifiable(self):
        """Une demande n'est modifiable que si elle est envoyée ou en attente"""
        return self.statut in ['envoyee', 'en_attente']


class InscriptionFormation(models.Model):
    """Table de liaison entre employés et formations (historique)"""
    employe = models.ForeignKey(Employe, on_delete=models.CASCADE, related_name='inscriptions')
    formation = models.ForeignKey(Formation, on_delete=models.CASCADE, related_name='employes_inscrits')
    demande = models.ForeignKey(
        DemandeFormation, 
        on_delete=models.CASCADE, 
        related_name='inscriptions',
        null=True,
        blank=True
    )
    date_inscription = models.DateTimeField(auto_now_add=True)
    statut_participation = models.CharField(
        max_length=20,
        choices=[
            ('inscrit', 'Inscrit'),
            ('presente', 'Présent'),
            ('absent', 'Absent'),
            ('annule', 'Annulé'),
        ],
        default='inscrit'
    )
    note_obtenue = models.DecimalField(
        max_digits=5, 
        decimal_places=2, 
        blank=True, 
        null=True,
        validators=[MinValueValidator(0), MaxValueValidator(20)]
    )
    commentaire = models.TextField(blank=True, null=True)
    
    class Meta:
        ordering = ['-date_inscription']
        unique_together = ['employe', 'formation']
        verbose_name = 'Inscription Formation'
        verbose_name_plural = 'Inscriptions Formation'
    
    def __str__(self):
        return f"{self.employe.get_full_name()} - {self.formation.titre}"