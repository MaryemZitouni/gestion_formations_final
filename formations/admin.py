"""
Configuration de l'interface d'administration Django
"""
from django.contrib import admin
from django.utils.html import format_html
from .models import (
    Direction, Directeur, Responsable, Employe,
    Formation, DemandeFormation, InscriptionFormation
)


@admin.register(Direction)
class DirectionAdmin(admin.ModelAdmin):
    list_display = ['nom', 'nb_employes', 'nb_directeurs', 'date_creation']
    search_fields = ['nom', 'description']
    list_filter = ['date_creation']
    ordering = ['nom']
    
    def nb_employes(self, obj):
        return obj.employes.filter(actif=True).count()
    nb_employes.short_description = 'Employés actifs'
    
    def nb_directeurs(self, obj):
        return obj.directeurs.count()
    nb_directeurs.short_description = 'Directeurs'


@admin.register(Directeur)
class DirecteurAdmin(admin.ModelAdmin):
    list_display = ['user_full_name', 'direction', 'telephone', 'date_nomination', 'photo_preview']
    list_filter = ['direction', 'date_nomination']
    search_fields = ['user__first_name', 'user__last_name', 'user__email', 'telephone']
    raw_id_fields = ['user']
    autocomplete_fields = ['direction']
    
    fieldsets = (
        ('Utilisateur', {
            'fields': ('user',)
        }),
        ('Informations professionnelles', {
            'fields': ('direction', 'date_nomination', 'telephone')
        }),
        ('Photo', {
            'fields': ('photo',)
        }),
    )
    
    def user_full_name(self, obj):
        return obj.user.get_full_name() or obj.user.username
    user_full_name.short_description = 'Nom complet'
    user_full_name.admin_order_field = 'user__last_name'
    
    def photo_preview(self, obj):
        if obj.photo:
            return format_html('<img src="{}" width="50" height="50" style="border-radius: 50%;" />', obj.photo.url)
        return "Pas de photo"
    photo_preview.short_description = 'Photo'


@admin.register(Responsable)
class ResponsableAdmin(admin.ModelAdmin):
    list_display = ['user_full_name', 'specialite', 'telephone', 'photo_preview']
    search_fields = ['user__first_name', 'user__last_name', 'user__email', 'specialite', 'telephone']
    raw_id_fields = ['user']
    
    fieldsets = (
        ('Utilisateur', {
            'fields': ('user',)
        }),
        ('Informations professionnelles', {
            'fields': ('specialite', 'telephone')
        }),
        ('Photo', {
            'fields': ('photo',)
        }),
    )
    
    def user_full_name(self, obj):
        return obj.user.get_full_name() or obj.user.username
    user_full_name.short_description = 'Nom complet'
    user_full_name.admin_order_field = 'user__last_name'
    
    def photo_preview(self, obj):
        if obj.photo:
            return format_html('<img src="{}" width="50" height="50" style="border-radius: 50%;" />', obj.photo.url)
        return "Pas de photo"
    photo_preview.short_description = 'Photo'


@admin.register(Employe)
class EmployeAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'email', 'direction', 'poste', 'date_embauche', 'actif_badge', 'photo_preview']
    list_filter = ['direction', 'actif', 'date_embauche']
    search_fields = ['nom', 'prenom', 'email', 'poste']
    date_hierarchy = 'date_embauche'
    autocomplete_fields = ['direction']
    list_per_page = 25
    
    fieldsets = (
        ('Informations personnelles', {
            'fields': ('nom', 'prenom', 'email', 'telephone', 'photo')
        }),
        ('Informations professionnelles', {
            'fields': ('direction', 'poste', 'date_embauche', 'actif')
        }),
    )
    
    def full_name(self, obj):
        return obj.get_full_name()
    full_name.short_description = 'Nom complet'
    full_name.admin_order_field = 'nom'
    
    from django.utils.html import format_html

    def actif_badge(self, obj):
        if obj.actif:
            return format_html('<span style="color: green; font-weight: bold;">{}</span>', '✓ Actif')
        return format_html('<span style="color: red; font-weight: bold;">{}</span>', '✗ Inactif')

    
    def photo_preview(self, obj):
        if obj.photo:
            return format_html('<img src="{}" width="50" height="50" style="border-radius: 50%;" />', obj.photo.url)
        return "Pas de photo"
    photo_preview.short_description = 'Photo'


@admin.register(Formation)
class FormationAdmin(admin.ModelAdmin):
    list_display = ['titre', 'organisme', 'domaine', 'dates_formation', 'budget_unitaire', 'capacite_max', 'actif_badge']
    list_filter = ['domaine', 'organisme', 'actif', 'date_debut']
    search_fields = ['titre', 'description', 'organisme', 'lieu', 'domaine']
    date_hierarchy = 'date_debut'
    list_per_page = 20
    
    fieldsets = (
        ('Informations générales', {
            'fields': ('titre', 'description', 'domaine', 'organisme')
        }),
        ('Dates et lieu', {
            'fields': ('date_debut', 'date_fin', 'duree_jours', 'lieu')
        }),
        ('Budget et capacité', {
            'fields': ('budget_unitaire', 'capacite_max')
        }),
        ('Statut', {
            'fields': ('actif',)
        }),
    )
    
    def dates_formation(self, obj):
        return f"{obj.date_debut.strftime('%d/%m/%Y')} - {obj.date_fin.strftime('%d/%m/%Y')}"
    dates_formation.short_description = 'Dates'
    
    def actif_badge(self, obj):
        if obj.actif:
            return format_html('<span style="color: green; font-weight: bold;">✓ Active</span>')
        return format_html('<span style="color: red; font-weight: bold;">✗ Inactive</span>')
    actif_badge.short_description = 'Statut'


@admin.register(DemandeFormation)
class DemandeFormationAdmin(admin.ModelAdmin):
    list_display = ['id', 'directeur_name', 'direction_name', 'nb_formations', 'nb_employes', 'statut_badge', 'date_demande']
    list_filter = ['statut', 'date_demande', 'directeur__direction']
    search_fields = ['directeur__user__first_name', 'directeur__user__last_name', 'commentaire_directeur']
    date_hierarchy = 'date_demande'
    raw_id_fields = ['directeur', 'traite_par']
    filter_horizontal = ['formations', 'employes']
    list_per_page = 20
    
    fieldsets = (
        ('Demandeur', {
            'fields': ('directeur',)
        }),
        ('Formations et employés', {
            'fields': ('formations', 'employes')
        }),
        ('Commentaires', {
            'fields': ('commentaire_directeur', 'commentaire_responsable')
        }),
        ('Traitement', {
            'fields': ('statut', 'traite_par', 'date_traitement')
        }),
    )
    
    readonly_fields = ['date_demande']
    
    def directeur_name(self, obj):
        return obj.directeur.user.get_full_name()
    directeur_name.short_description = 'Directeur'
    directeur_name.admin_order_field = 'directeur__user__last_name'
    
    def direction_name(self, obj):
        return obj.directeur.direction.nom
    direction_name.short_description = 'Direction'
    
    def nb_formations(self, obj):
        return obj.formations.count()
    nb_formations.short_description = 'Formations'
    
    def nb_employes(self, obj):
        return obj.employes.count()
    nb_employes.short_description = 'Employés'
    
    def statut_badge(self, obj):
        colors_map = {
            'envoyee': '#4299E1',
            'en_cours': '#F6AD55',
            'acceptee': '#48BB78',
            'refusee': '#FC8181',
            'en_attente': '#FAF089',
        }
        color = colors_map.get(obj.statut, '#A0AEC0')
        return format_html(
            '<span style="background: {}; color: white; padding: 4px 12px; border-radius: 12px; font-weight: bold;">{}</span>',
            color,
            obj.get_statut_display()
        )
    statut_badge.short_description = 'Statut'


@admin.register(InscriptionFormation)
class InscriptionFormationAdmin(admin.ModelAdmin):
    list_display = ['employe_name', 'formation_titre', 'demande_info', 'statut_badge', 'note_obtenue', 'date_inscription']
    list_filter = ['statut_participation', 'formation', 'date_inscription']
    search_fields = ['employe__nom', 'employe__prenom', 'formation__titre']
    date_hierarchy = 'date_inscription'
    raw_id_fields = ['employe', 'formation', 'demande']
    list_per_page = 25
    
    fieldsets = (
        ('Inscription', {
            'fields': ('employe', 'formation', 'demande')
        }),
        ('Participation', {
            'fields': ('statut_participation', 'note_obtenue', 'commentaire')
        }),
    )
    
    readonly_fields = ['date_inscription']
    
    def employe_name(self, obj):
        return obj.employe.get_full_name()
    employe_name.short_description = 'Employé'
    employe_name.admin_order_field = 'employe__nom'
    
    def formation_titre(self, obj):
        return obj.formation.titre
    formation_titre.short_description = 'Formation'
    formation_titre.admin_order_field = 'formation__titre'
    
    def demande_info(self, obj):
        if obj.demande:
            return f"Demande #{obj.demande.id}"
        return "—"
    demande_info.short_description = 'Demande'
    
    def statut_badge(self, obj):
        colors_map = {
            'inscrit': '#4299E1',
            'presente': '#48BB78',
            'absent': '#FC8181',
            'annule': '#A0AEC0',
        }
        color = colors_map.get(obj.statut_participation, '#A0AEC0')
        return format_html(
            '<span style="background: {}; color: white; padding: 4px 12px; border-radius: 12px; font-weight: bold;">{}</span>',
            color,
            obj.get_statut_participation_display()
        )
    statut_badge.short_description = 'Statut'


# Personnalisation du site admin
admin.site.site_header = "Administration - Gestion des Formations"
admin.site.site_title = "Gestion des Formations"
admin.site.index_title = "Tableau de bord administrateur"