"""
Formulaires pour l'application de gestion des formations
"""
from django import forms
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from .models import (
    DemandeFormation, Formation, Employe, 
    Directeur, Direction
)


class LoginForm(forms.Form):
    """Formulaire de connexion"""
    username = forms.CharField(
        label='Nom d\'utilisateur',
        max_length=150,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Entrez votre nom d\'utilisateur',
            'autocomplete': 'username',
        })
    )
    password = forms.CharField(
        label='Mot de passe',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Entrez votre mot de passe',
            'autocomplete': 'current-password',
        })
    )


class DirecteurProfilForm(forms.ModelForm):
    """Formulaire de modification du profil directeur"""
    class Meta:
        model = Directeur
        fields = ['telephone', 'date_nomination', 'photo']
        widgets = {
            'telephone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+216 XX XXX XXX',
            }),
            'date_nomination': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
            'photo': forms.FileInput(attrs={
                'class': 'form-control',
            }),
        }


class DemandeFormationForm(forms.ModelForm):
    """Formulaire de demande de formation"""
    
    class Meta:
        model = DemandeFormation
        fields = ['formations', 'employes', 'commentaire_directeur']
        widgets = {
            'formations': forms.CheckboxSelectMultiple(attrs={
                'class': 'formation-checkbox',
            }),
            'employes': forms.CheckboxSelectMultiple(attrs={
                'class': 'employe-checkbox',
            }),
            'commentaire_directeur': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Ajoutez un commentaire sur votre demande...',
            }),
        }
        labels = {
            'formations': 'Sélectionnez les formations (Maximum 3)',
            'employes': 'Sélectionnez les employés (Entre 2 et 10)',
            'commentaire_directeur': 'Commentaire additionnel',
        }
    
    def __init__(self, *args, **kwargs):
        self.directeur = kwargs.pop('directeur', None)
        super().__init__(*args, **kwargs)
        
        # Limiter les employés à la direction du directeur
        if self.directeur:
            self.fields['employes'].queryset = Employe.objects.filter(
                direction=self.directeur.direction,
                actif=True
            )
        
        # Formations actives uniquement
        self.fields['formations'].queryset = Formation.objects.filter(actif=True)
    
    def clean_formations(self):
        """Validation : maximum 3 formations"""
        formations = self.cleaned_data.get('formations')
        if formations and formations.count() > 3:
            raise ValidationError('Vous ne pouvez sélectionner que 3 formations maximum.')
        if formations and formations.count() < 1:
            raise ValidationError('Vous devez sélectionner au moins 1 formation.')
        return formations
    
    def clean_employes(self):
        """Validation : entre 2 et 10 employés"""
        employes = self.cleaned_data.get('employes')
        if employes:
            count = employes.count()
            if count < 2:
                raise ValidationError('Vous devez sélectionner au moins 2 employés.')
            if count > 10:
                raise ValidationError('Vous ne pouvez sélectionner que 10 employés maximum.')
        return employes


class FormationForm(forms.ModelForm):
    """Formulaire de création/modification de formation"""
    
    class Meta:
        model = Formation
        fields = [
            'titre', 'description', 'duree_jours', 'budget_unitaire',
            'organisme', 'lieu', 'date_debut', 'date_fin',
            'capacite_max', 'domaine', 'actif'
        ]
        widgets = {
            'titre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Titre de la formation',
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Description détaillée de la formation',
            }),
            'duree_jours': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'placeholder': 'Durée en jours',
            }),
            'budget_unitaire': forms.NumberInput(attrs={
                'class': 'form-control',
                'step': '0.01',
                'min': '0',
                'placeholder': 'Budget par participant (TND)',
            }),
            'organisme': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Organisme de formation',
            }),
            'lieu': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Lieu de la formation',
            }),
            'date_debut': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
            'date_fin': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
            'capacite_max': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': '1',
                'placeholder': 'Capacité maximale',
            }),
            'domaine': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Domaine (ex: Management, IT, Finance)',
            }),
            'actif': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }
        labels = {
            'titre': 'Titre de la formation',
            'description': 'Description',
            'duree_jours': 'Durée (jours)',
            'budget_unitaire': 'Budget unitaire (TND)',
            'organisme': 'Organisme',
            'lieu': 'Lieu',
            'date_debut': 'Date de début',
            'date_fin': 'Date de fin',
            'capacite_max': 'Capacité maximale',
            'domaine': 'Domaine',
            'actif': 'Formation active',
        }
    
    def clean(self):
        cleaned_data = super().clean()
        date_debut = cleaned_data.get('date_debut')
        date_fin = cleaned_data.get('date_fin')
        
        if date_debut and date_fin and date_fin < date_debut:
            raise ValidationError('La date de fin doit être postérieure à la date de début.')
        
        return cleaned_data


class EmployeForm(forms.ModelForm):
    """Formulaire de création/modification d'employé"""
    
    class Meta:
        model = Employe
        fields = [
            'nom', 'prenom', 'email', 'telephone',
            'direction', 'poste', 'date_embauche', 'photo', 'actif'
        ]
        widgets = {
            'nom': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nom de famille',
            }),
            'prenom': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Prénom',
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'email@example.com',
            }),
            'telephone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': '+216 XX XXX XXX',
            }),
            'direction': forms.Select(attrs={
                'class': 'form-control',
            }),
            'poste': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Poste occupé',
            }),
            'date_embauche': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date',
            }),
            'photo': forms.FileInput(attrs={
                'class': 'form-control',
            }),
            'actif': forms.CheckboxInput(attrs={
                'class': 'form-check-input',
            }),
        }
        labels = {
            'nom': 'Nom',
            'prenom': 'Prénom',
            'email': 'Email',
            'telephone': 'Téléphone',
            'direction': 'Direction',
            'poste': 'Poste',
            'date_embauche': 'Date d\'embauche',
            'photo': 'Photo',
            'actif': 'Actif',
        }


class CommentaireDemandeForm(forms.ModelForm):
    """Formulaire pour ajouter un commentaire à une demande"""
    
    class Meta:
        model = DemandeFormation
        fields = ['commentaire_responsable']
        widgets = {
            'commentaire_responsable': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Ajoutez votre commentaire sur cette demande...',
            }),
        }
        labels = {
            'commentaire_responsable': 'Commentaire du responsable',
        }