"""
Vues pour l'application de gestion des formations
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, authenticate
from django.contrib import messages
from django.db.models import Q, Count, Sum
from django.http import HttpResponse, JsonResponse
from django.utils import timezone
from datetime import datetime, timedelta
from decimal import Decimal

from .models import (
    Directeur, Responsable, Employe, Formation, 
    DemandeFormation, Direction, InscriptionFormation
)
from .forms import (
    LoginForm, DemandeFormationForm, FormationForm, 
    EmployeForm, DirecteurProfilForm, CommentaireDemandeForm
)
from .utils import generer_pdf_resultat_final


# ==================== AUTHENTIFICATION ====================

def login_view(request):
    """Vue de connexion"""
    if request.user.is_authenticated:
        return redirect('redirect_after_login')
    
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                login(request, user)
                messages.success(request, f'Bienvenue {user.get_full_name() or user.username} !')
                return redirect('redirect_after_login')
            else:
                messages.error(request, 'Identifiants incorrects')
    else:
        form = LoginForm()
    
    return render(request, 'auth/login.html', {'form': form})


@login_required
def redirect_after_login(request):
    """Redirection selon le rôle de l'utilisateur"""
    user = request.user
    
    # Administrateur → Admin Django
    if user.is_superuser:
        return redirect('/admin/')
    
    # Directeur → Dashboard Directeur
    try:
        directeur = user.directeur_profile
        return redirect('directeur_dashboard')
    except Directeur.DoesNotExist:
        pass
    
    # Responsable → Dashboard Responsable
    try:
        responsable = user.responsable_profile
        return redirect('responsable_dashboard')
    except Responsable.DoesNotExist:
        pass
    
    # Utilisateur sans rôle spécifique
    messages.warning(request, 'Aucun profil associé à votre compte')
    return redirect('login')


def logout_view(request):
    """Vue de déconnexion personnalisée"""
    from django.contrib.auth import logout as auth_logout
    
    # Déconnecter l'utilisateur
    auth_logout(request)
    
    # Afficher un message de succès
    messages.success(request, 'Vous avez été déconnecté avec succès')
    
    # Rediriger directement vers la page de login
    return redirect('login')






# ==================== DASHBOARD DIRECTEUR ====================

@login_required
def directeur_dashboard(request):
    """Dashboard du directeur"""
    try:
        directeur = request.user.directeur_profile
    except Directeur.DoesNotExist:
        messages.error(request, 'Accès refusé : profil directeur introuvable')
        return redirect('login')
    
    # Statistiques
    mes_demandes = DemandeFormation.objects.filter(directeur=directeur)
    nb_demandes = mes_demandes.count()
    nb_acceptees = mes_demandes.filter(statut='acceptee').count()
    nb_refusees = mes_demandes.filter(statut='refusee').count()
    nb_en_attente = mes_demandes.filter(statut__in=['envoyee', 'en_attente']).count()
    
    # Budget total des demandes acceptées
    budget_total = 0
    for demande in mes_demandes.filter(statut='acceptee'):
        budget_total += demande.get_budget_total()
    
    # Employés de ma direction
    nb_employes = Employe.objects.filter(direction=directeur.direction, actif=True).count()
    
    # Dernières demandes
    dernieres_demandes = mes_demandes.order_by('-date_demande')[:5]
    
    context = {
        'directeur': directeur,
        'nb_demandes': nb_demandes,
        'nb_acceptees': nb_acceptees,
        'nb_refusees': nb_refusees,
        'nb_en_attente': nb_en_attente,
        'budget_total': budget_total,
        'nb_employes': nb_employes,
        'dernieres_demandes': dernieres_demandes,
        'peut_faire_demande': not directeur.a_deja_demande(),
    }
    
    return render(request, 'directeur/dashboard.html', context)


@login_required
def directeur_profil(request):
    """Profil du directeur"""
    try:
        directeur = request.user.directeur_profile
    except Directeur.DoesNotExist:
        messages.error(request, 'Accès refusé')
        return redirect('login')
    
    if request.method == 'POST':
        form = DirecteurProfilForm(request.POST, request.FILES, instance=directeur)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profil mis à jour avec succès')
            return redirect('directeur_profil')
    else:
        form = DirecteurProfilForm(instance=directeur)
    
    context = {
        'directeur': directeur,
        'form': form,
    }
    
    return render(request, 'directeur/profil.html', context)


@login_required
def directeur_nouvelle_demande(request):
    """Création d'une nouvelle demande de formation"""
    try:
        directeur = request.user.directeur_profile
    except Directeur.DoesNotExist:
        messages.error(request, 'Accès refusé')
        return redirect('login')
    
    # Vérifier si le directeur a déjà fait une demande
    if directeur.a_deja_demande():
        messages.warning(request, 'Vous avez déjà soumis une demande de formation')
        return redirect('directeur_mes_demandes')
    
    if request.method == 'POST':
        form = DemandeFormationForm(request.POST, directeur=directeur)
        if form.is_valid():
            demande = form.save(commit=False)
            demande.directeur = directeur
            demande.save()
            
            # Ajouter les formations et employés
            form.save_m2m()
            
            messages.success(request, 'Demande de formation soumise avec succès')
            return redirect('directeur_mes_demandes')
    else:
        form = DemandeFormationForm(directeur=directeur)
    
    context = {
        'directeur': directeur,
        'form': form,
    }
    
    return render(request, 'directeur/nouvelle_demande.html', context)


@login_required
def directeur_mes_demandes(request):
    """Liste des demandes du directeur"""
    try:
        directeur = request.user.directeur_profile
    except Directeur.DoesNotExist:
        messages.error(request, 'Accès refusé')
        return redirect('login')
    
    # Recherche
    search_query = request.GET.get('search', '')
    demandes = DemandeFormation.objects.filter(directeur=directeur)
    
    if search_query:
        demandes = demandes.filter(
            Q(formations__titre__icontains=search_query) |
            Q(statut__icontains=search_query) |
            Q(employes__nom__icontains=search_query) |
            Q(employes__prenom__icontains=search_query)
        ).distinct()
    
    context = {
        'directeur': directeur,
        'demandes': demandes,
        'search_query': search_query,
    }
    
    return render(request, 'directeur/mes_demandes.html', context)


@login_required
def directeur_detail_demande(request, demande_id):
    """Détail d'une demande"""
    try:
        directeur = request.user.directeur_profile
    except Directeur.DoesNotExist:
        messages.error(request, 'Accès refusé')
        return redirect('login')
    
    demande = get_object_or_404(DemandeFormation, id=demande_id, directeur=directeur)
    
    context = {
        'directeur': directeur,
        'demande': demande,
    }
    
    return render(request, 'directeur/detail_demande.html', context)


# ==================== DASHBOARD RESPONSABLE ====================

@login_required
def responsable_dashboard(request):
    """Dashboard du responsable de formation"""
    try:
        responsable = request.user.responsable_profile
    except Responsable.DoesNotExist:
        messages.error(request, 'Accès refusé : profil responsable introuvable')
        return redirect('login')
    
    # Statistiques générales
    total_demandes = DemandeFormation.objects.count()
    demandes_envoyees = DemandeFormation.objects.filter(statut='envoyee').count()
    demandes_en_cours = DemandeFormation.objects.filter(statut='en_cours').count()
    demandes_traitees = DemandeFormation.objects.filter(statut__in=['acceptee', 'refusee']).count()
    demandes_en_attente = DemandeFormation.objects.filter(statut='en_attente').count()
    
    # Formations
    total_formations = Formation.objects.filter(actif=True).count()
    formations_a_venir = Formation.objects.filter(actif=True, date_debut__gte=timezone.now()).count()
    
    # Employés
    total_employes = Employe.objects.filter(actif=True).count()
    
    # Budget total
    budget_total = 0
    for demande in DemandeFormation.objects.filter(statut='acceptee'):
        budget_total += demande.get_budget_total()
    
    # Dernières demandes
    dernieres_demandes = DemandeFormation.objects.order_by('-date_demande')[:5]
    
    # Graphique des demandes par statut
    stats_statuts = DemandeFormation.objects.values('statut').annotate(
        count=Count('id')
    ).order_by('-count')
    
    context = {
        'responsable': responsable,
        'total_demandes': total_demandes,
        'demandes_envoyees': demandes_envoyees,
        'demandes_en_cours': demandes_en_cours,
        'demandes_traitees': demandes_traitees,
        'demandes_en_attente': demandes_en_attente,
        'total_formations': total_formations,
        'formations_a_venir': formations_a_venir,
        'total_employes': total_employes,
        'budget_total': budget_total,
        'dernieres_demandes': dernieres_demandes,
        'stats_statuts': stats_statuts,
    }
    
    return render(request, 'responsable/dashboard.html', context)


# ==================== GESTION FORMATIONS ====================

@login_required
def responsable_formations_list(request):
    """Liste des formations"""
    try:
        responsable = request.user.responsable_profile
    except Responsable.DoesNotExist:
        messages.error(request, 'Accès refusé')
        return redirect('login')
    
    # Recherche et filtres
    search_query = request.GET.get('search', '')
    formations = Formation.objects.all()
    
    if search_query:
        formations = formations.filter(
            Q(titre__icontains=search_query) |
            Q(organisme__icontains=search_query) |
            Q(domaine__icontains=search_query) |
            Q(lieu__icontains=search_query)
        )
    
    context = {
        'responsable': responsable,
        'formations': formations,
        'search_query': search_query,
    }
    
    return render(request, 'responsable/formations_list.html', context)


@login_required
def responsable_formation_create(request):
    """Créer une nouvelle formation"""
    try:
        responsable = request.user.responsable_profile
    except Responsable.DoesNotExist:
        messages.error(request, 'Accès refusé')
        return redirect('login')
    
    if request.method == 'POST':
        form = FormationForm(request.POST)
        if form.is_valid():
            formation = form.save()
            messages.success(request, f'Formation "{formation.titre}" créée avec succès')
            return redirect('responsable_formations_list')
    else:
        form = FormationForm()
    
    context = {
        'responsable': responsable,
        'form': form,
        'action': 'Créer',
    }
    
    return render(request, 'responsable/formation_form.html', context)


@login_required
def responsable_formation_edit(request, formation_id):
    """Modifier une formation"""
    try:
        responsable = request.user.responsable_profile
    except Responsable.DoesNotExist:
        messages.error(request, 'Accès refusé')
        return redirect('login')
    
    formation = get_object_or_404(Formation, id=formation_id)
    
    if request.method == 'POST':
        form = FormationForm(request.POST, instance=formation)
        if form.is_valid():
            formation = form.save()
            messages.success(request, f'Formation "{formation.titre}" modifiée avec succès')
            return redirect('responsable_formations_list')
    else:
        form = FormationForm(instance=formation)
    
    context = {
        'responsable': responsable,
        'form': form,
        'formation': formation,
        'action': 'Modifier',
    }
    
    return render(request, 'responsable/formation_form.html', context)


@login_required
def responsable_formation_delete(request, formation_id):
    """Supprimer une formation"""
    try:
        responsable = request.user.responsable_profile
    except Responsable.DoesNotExist:
        messages.error(request, 'Accès refusé')
        return redirect('login')
    
    formation = get_object_or_404(Formation, id=formation_id)
    
    if request.method == 'POST':
        titre = formation.titre
        formation.delete()
        messages.success(request, f'Formation "{titre}" supprimée avec succès')
        return redirect('responsable_formations_list')
    
    context = {
        'responsable': responsable,
        'formation': formation,
    }
    
    return render(request, 'responsable/formation_confirm_delete.html', context)


# ==================== GESTION EMPLOYÉS ====================

@login_required
def responsable_employes_list(request):
    """Liste des employés"""
    try:
        responsable = request.user.responsable_profile
    except Responsable.DoesNotExist:
        messages.error(request, 'Accès refusé')
        return redirect('login')
    
    # Recherche
    search_query = request.GET.get('search', '')
    employes = Employe.objects.filter(actif=True)
    
    if search_query:
        employes = employes.filter(
            Q(nom__icontains=search_query) |
            Q(prenom__icontains=search_query) |
            Q(email__icontains=search_query) |
            Q(poste__icontains=search_query) |
            Q(direction__nom__icontains=search_query)
        )
    
    context = {
        'responsable': responsable,
        'employes': employes,
        'search_query': search_query,
    }
    
    return render(request, 'responsable/employes_list.html', context)


@login_required
def responsable_employe_create(request):
    """Créer un nouvel employé"""
    try:
        responsable = request.user.responsable_profile
    except Responsable.DoesNotExist:
        messages.error(request, 'Accès refusé')
        return redirect('login')
    
    if request.method == 'POST':
        form = EmployeForm(request.POST, request.FILES)
        if form.is_valid():
            employe = form.save()
            messages.success(request, f'Employé "{employe.get_full_name()}" créé avec succès')
            return redirect('responsable_employes_list')
    else:
        form = EmployeForm()
    
    context = {
        'responsable': responsable,
        'form': form,
        'action': 'Créer',
    }
    
    return render(request, 'responsable/employe_form.html', context)


@login_required
def responsable_employe_edit(request, employe_id):
    """Modifier un employé"""
    try:
        responsable = request.user.responsable_profile
    except Responsable.DoesNotExist:
        messages.error(request, 'Accès refusé')
        return redirect('login')
    
    employe = get_object_or_404(Employe, id=employe_id)
    
    if request.method == 'POST':
        form = EmployeForm(request.POST, request.FILES, instance=employe)
        if form.is_valid():
            employe = form.save()
            messages.success(request, f'Employé "{employe.get_full_name()}" modifié avec succès')
            return redirect('responsable_employes_list')
    else:
        form = EmployeForm(instance=employe)
    
    context = {
        'responsable': responsable,
        'form': form,
        'employe': employe,
        'action': 'Modifier',
    }
    
    return render(request, 'responsable/employe_form.html', context)


@login_required
def responsable_employe_delete(request, employe_id):
    """Désactiver un employé"""
    try:
        responsable = request.user.responsable_profile
    except Responsable.DoesNotExist:
        messages.error(request, 'Accès refusé')
        return redirect('login')
    
    employe = get_object_or_404(Employe, id=employe_id)
    
    if request.method == 'POST':
        nom = employe.get_full_name()
        employe.actif = False
        employe.save()
        messages.success(request, f'Employé "{nom}" désactivé avec succès')
        return redirect('responsable_employes_list')
    
    context = {
        'responsable': responsable,
        'employe': employe,
    }
    
    return render(request, 'responsable/employe_confirm_delete.html', context)


# ==================== GESTION DEMANDES ====================

@login_required
def responsable_demandes_list(request):
    """Liste des demandes de formation"""
    try:
        responsable = request.user.responsable_profile
    except Responsable.DoesNotExist:
        messages.error(request, 'Accès refusé')
        return redirect('login')
    
    # Recherche et filtres
    search_query = request.GET.get('search', '')
    statut_filter = request.GET.get('statut', '')
    
    demandes = DemandeFormation.objects.all()
    
    if search_query:
        demandes = demandes.filter(
            Q(directeur__user__first_name__icontains=search_query) |
            Q(directeur__user__last_name__icontains=search_query) |
            Q(directeur__direction__nom__icontains=search_query) |
            Q(formations__titre__icontains=search_query)
        ).distinct()
    
    if statut_filter:
        demandes = demandes.filter(statut=statut_filter)
    
    context = {
        'responsable': responsable,
        'demandes': demandes,
        'search_query': search_query,
        'statut_filter': statut_filter,
        'statuts': DemandeFormation.STATUT_CHOICES,
    }
    
    return render(request, 'responsable/demandes_list.html', context)


@login_required
def responsable_demande_detail(request, demande_id):
    """Détail et traitement d'une demande"""
    try:
        responsable = request.user.responsable_profile
    except Responsable.DoesNotExist:
        messages.error(request, 'Accès refusé')
        return redirect('login')
    
    demande = get_object_or_404(DemandeFormation, id=demande_id)
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'accepter':
            demande.statut = 'acceptee'
            demande.traite_par = responsable
            demande.date_traitement = timezone.now()
            demande.save()
            
            # Créer les inscriptions
            for employe in demande.employes.all():
                for formation in demande.formations.all():
                    InscriptionFormation.objects.get_or_create(
                        employe=employe,
                        formation=formation,
                        demande=demande
                    )
            
            messages.success(request, 'Demande acceptée avec succès')
        
        elif action == 'refuser':
            demande.statut = 'refusee'
            demande.traite_par = responsable
            demande.date_traitement = timezone.now()
            demande.save()
            messages.success(request, 'Demande refusée')
        
        elif action == 'en_attente':
            demande.statut = 'en_attente'
            demande.save()
            messages.info(request, 'Demande mise en attente')
        
        elif action == 'en_cours':
            demande.statut = 'en_cours'
            demande.save()
            messages.info(request, 'Demande mise en cours de traitement')
        
        elif action == 'commentaire':
            form = CommentaireDemandeForm(request.POST, instance=demande)
            if form.is_valid():
                form.save()
                messages.success(request, 'Commentaire ajouté avec succès')
        
        return redirect('responsable_demande_detail', demande_id=demande.id)
    
    form = CommentaireDemandeForm(instance=demande)
    
    context = {
        'responsable': responsable,
        'demande': demande,
        'form': form,
    }
    
    return render(request, 'responsable/demande_detail.html', context)


# ==================== RÉSULTAT FINAL ====================

@login_required
def responsable_resultat_final(request):
    """Page de résultat final avec toutes les formations validées"""
    try:
        responsable = request.user.responsable_profile
    except Responsable.DoesNotExist:
        messages.error(request, 'Accès refusé')
        return redirect('login')
    
    # Demandes acceptées
    demandes_acceptees = DemandeFormation.objects.filter(statut='acceptee')
    
    # Formations avec inscriptions
    formations_validees = Formation.objects.filter(
        employes_inscrits__isnull=False
    ).distinct()
    
    # Budget total
    budget_total = 0
    for demande in demandes_acceptees:
        budget_total += demande.get_budget_total()
    
    context = {
        'responsable': responsable,
        'demandes_acceptees': demandes_acceptees,
        'formations_validees': formations_validees,
        'budget_total': budget_total,
    }
    
    return render(request, 'responsable/resultat_final.html', context)


@login_required
def responsable_export_pdf(request):
    """Export PDF du résultat final"""
    try:
        responsable = request.user.responsable_profile
    except Responsable.DoesNotExist:
        messages.error(request, 'Accès refusé')
        return redirect('login')
    
    # Générer le PDF
    response = generer_pdf_resultat_final()
    
    return response