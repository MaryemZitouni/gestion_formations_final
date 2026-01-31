"""
URLs pour l'application formations
"""
from django.urls import path
from . import views

urlpatterns = [
    # Authentification
    path('', views.login_view, name='login'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),  # MODIFIÉ - Vue personnalisée
    path('redirect/', views.redirect_after_login, name='redirect_after_login'),
    
    # ========== DIRECTEUR ==========
    path('directeur/dashboard/', views.directeur_dashboard, name='directeur_dashboard'),
    path('directeur/profil/', views.directeur_profil, name='directeur_profil'),
    path('directeur/nouvelle-demande/', views.directeur_nouvelle_demande, name='directeur_nouvelle_demande'),
    path('directeur/mes-demandes/', views.directeur_mes_demandes, name='directeur_mes_demandes'),
    path('directeur/demande/<int:demande_id>/', views.directeur_detail_demande, name='directeur_detail_demande'),
    
    # ========== RESPONSABLE ==========
    # Dashboard
    path('responsable/dashboard/', views.responsable_dashboard, name='responsable_dashboard'),
    
    # Formations
    path('responsable/formations/', views.responsable_formations_list, name='responsable_formations_list'),
    path('responsable/formations/create/', views.responsable_formation_create, name='responsable_formation_create'),
    path('responsable/formations/<int:formation_id>/edit/', views.responsable_formation_edit, name='responsable_formation_edit'),
    path('responsable/formations/<int:formation_id>/delete/', views.responsable_formation_delete, name='responsable_formation_delete'),
    
    # Employés
    path('responsable/employes/', views.responsable_employes_list, name='responsable_employes_list'),
    path('responsable/employes/create/', views.responsable_employe_create, name='responsable_employe_create'),
    path('responsable/employes/<int:employe_id>/edit/', views.responsable_employe_edit, name='responsable_employe_edit'),
    path('responsable/employes/<int:employe_id>/delete/', views.responsable_employe_delete, name='responsable_employe_delete'),
    
    # Demandes
    path('responsable/demandes/', views.responsable_demandes_list, name='responsable_demandes_list'),
    path('responsable/demandes/<int:demande_id>/', views.responsable_demande_detail, name='responsable_demande_detail'),
    
    # Résultat final
    path('responsable/resultat-final/', views.responsable_resultat_final, name='responsable_resultat_final'),
    path('responsable/export-pdf/', views.responsable_export_pdf, name='responsable_export_pdf'),
]