"""
Script pour créer des données de test
ATTENTION: Ce script supprime toutes les données existantes !
Exécuter avec: python manage.py shell < create_test_data.py
"""

import os
import django
from datetime import datetime, timedelta
from decimal import Decimal

# Configuration Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'gestion_formations.settings')
django.setup()

from django.contrib.auth.models import User
from formations.models import (
    Direction, Directeur, Responsable, Employe,
    Formation, DemandeFormation, InscriptionFormation
)

print("=" * 80)
print("CRÉATION DES DONNÉES DE TEST")
print("=" * 80)

# ATTENTION: Supprimer toutes les données existantes (sauf superuser)
print("\n[1/8] Nettoyage des données existantes...")

# Supprimer les données dans l'ordre inverse des dépendances
InscriptionFormation.objects.all().delete()
DemandeFormation.objects.all().delete()
Formation.objects.all().delete()
Employe.objects.all().delete()
Responsable.objects.all().delete()
Directeur.objects.all().delete()
Direction.objects.all().delete()

# Supprimer les utilisateurs (sauf superuser)
User.objects.filter(is_superuser=False).delete()

print("✓ Données nettoyées")

# =============================================================================
# CRÉATION DES UTILISATEURS
# =============================================================================

print("\n[2/8] Création des utilisateurs...")

# Créer un superadmin si n'existe pas
if not User.objects.filter(username='admin').exists():
    admin = User.objects.create_superuser(
        username='admin',
        email='admin@formations.tn',
        password='admin123',
        first_name='Admin',
        last_name='Principal'
    )
    print(f"✓ Superadmin créé: admin / admin123")
else:
    admin = User.objects.get(username='admin')
    print(f"✓ Superadmin existant: admin")

# Créer les responsables
responsable1_user = User.objects.create_user(
    username='responsable1',
    email='resp1@formations.tn',
    password='resp123',
    first_name='Ahmed',
    last_name='Ben Ali'
)

responsable2_user = User.objects.create_user(
    username='responsable2',
    email='resp2@formations.tn',
    password='resp123',
    first_name='Salma',
    last_name='Trabelsi'
)

print(f"✓ Responsables créés: responsable1, responsable2 / resp123")

# Créer les directeurs
directeur1_user = User.objects.create_user(
    username='directeur1',
    email='dir1@formations.tn',
    password='dir123',
    first_name='Mohamed',
    last_name='Gharbi'
)

directeur2_user = User.objects.create_user(
    username='directeur2',
    email='dir2@formations.tn',
    password='dir123',
    first_name='Leila',
    last_name='Mansour'
)

directeur3_user = User.objects.create_user(
    username='directeur3',
    email='dir3@formations.tn',
    password='dir123',
    first_name='Karim',
    last_name='Bouazizi'
)

print(f"✓ Directeurs créés: directeur1, directeur2, directeur3 / dir123")

# =============================================================================
# CRÉATION DES DIRECTIONS
# =============================================================================

print("\n[3/8] Création des directions...")

directions_data = [
    {
        'nom': 'Direction des Ressources Humaines',
        'description': 'Gestion du personnel, recrutement, formation et développement des compétences'
    },
    {
        'nom': 'Direction Financière',
        'description': 'Gestion comptable, budgétaire et financière de l\'entreprise'
    },
    {
        'nom': 'Direction Informatique',
        'description': 'Gestion du système d\'information, infrastructure IT et développement'
    },
    {
        'nom': 'Direction Commerciale',
        'description': 'Développement commercial, ventes et relation client'
    },
    {
        'nom': 'Direction Marketing',
        'description': 'Stratégie marketing, communication et études de marché'
    }
]

directions = []
for dir_data in directions_data:
    direction = Direction.objects.create(**dir_data)
    directions.append(direction)
    print(f"  - {direction.nom}")

print(f"✓ {len(directions)} directions créées")

# =============================================================================
# CRÉATION DES PROFILS RESPONSABLES
# =============================================================================

print("\n[4/8] Création des profils responsables...")

responsable1 = Responsable.objects.create(
    user=responsable1_user,
    telephone='+216 71 123 456',
    specialite='Gestion de la Formation Continue'
)

responsable2 = Responsable.objects.create(
    user=responsable2_user,
    telephone='+216 71 123 457',
    specialite='Développement des Compétences'
)

print(f"✓ 2 profils responsables créés")

# =============================================================================
# CRÉATION DES PROFILS DIRECTEURS
# =============================================================================

print("\n[5/8] Création des profils directeurs...")

directeur1 = Directeur.objects.create(
    user=directeur1_user,
    direction=directions[0],  # RH
    telephone='+216 71 234 567',
    date_nomination=datetime(2020, 1, 15).date()
)

directeur2 = Directeur.objects.create(
    user=directeur2_user,
    direction=directions[1],  # Finance
    telephone='+216 71 234 568',
    date_nomination=datetime(2019, 6, 1).date()
)

directeur3 = Directeur.objects.create(
    user=directeur3_user,
    direction=directions[2],  # IT
    telephone='+216 71 234 569',
    date_nomination=datetime(2021, 3, 10).date()
)

print(f"✓ 3 profils directeurs créés")

# =============================================================================
# CRÉATION DES EMPLOYÉS
# =============================================================================

print("\n[6/8] Création des employés...")

employes_data = [
    # Direction RH
    {'nom': 'Bouaziz', 'prenom': 'Sami', 'email': 'sami.bouaziz@company.tn', 'direction': directions[0], 'poste': 'Responsable Recrutement', 'telephone': '+216 98 111 222'},
    {'nom': 'Jebali', 'prenom': 'Nadia', 'email': 'nadia.jebali@company.tn', 'direction': directions[0], 'poste': 'Gestionnaire RH', 'telephone': '+216 98 111 223'},
    {'nom': 'Hamdi', 'prenom': 'Youssef', 'email': 'youssef.hamdi@company.tn', 'direction': directions[0], 'poste': 'Assistant RH', 'telephone': '+216 98 111 224'},
    {'nom': 'Maaloul', 'prenom': 'Fatma', 'email': 'fatma.maaloul@company.tn', 'direction': directions[0], 'poste': 'Chargée Formation', 'telephone': '+216 98 111 225'},
    
    # Direction Finance
    {'nom': 'Trabelsi', 'prenom': 'Hichem', 'email': 'hichem.trabelsi@company.tn', 'direction': directions[1], 'poste': 'Chef Comptable', 'telephone': '+216 98 222 333'},
    {'nom': 'Agrebi', 'prenom': 'Sonia', 'email': 'sonia.agrebi@company.tn', 'direction': directions[1], 'poste': 'Contrôleur de Gestion', 'telephone': '+216 98 222 334'},
    {'nom': 'Elloumi', 'prenom': 'Anis', 'email': 'anis.elloumi@company.tn', 'direction': directions[1], 'poste': 'Analyste Financier', 'telephone': '+216 98 222 335'},
    {'nom': 'Chaabane', 'prenom': 'Rim', 'email': 'rim.chaabane@company.tn', 'direction': directions[1], 'poste': 'Auditeur Interne', 'telephone': '+216 98 222 336'},
    
    # Direction IT
    {'nom': 'Mejri', 'prenom': 'Mehdi', 'email': 'mehdi.mejri@company.tn', 'direction': directions[2], 'poste': 'Développeur Full Stack', 'telephone': '+216 98 333 444'},
    {'nom': 'Karoui', 'prenom': 'Ines', 'email': 'ines.karoui@company.tn', 'direction': directions[2], 'poste': 'Architecte SI', 'telephone': '+216 98 333 445'},
    {'nom': 'Sellami', 'prenom': 'Riadh', 'email': 'riadh.sellami@company.tn', 'direction': directions[2], 'poste': 'Admin Système', 'telephone': '+216 98 333 446'},
    {'nom': 'Haouala', 'prenom': 'Amira', 'email': 'amira.haouala@company.tn', 'direction': directions[2], 'poste': 'Data Analyst', 'telephone': '+216 98 333 447'},
    
    # Direction Commerciale
    {'nom': 'Abdelli', 'prenom': 'Tarek', 'email': 'tarek.abdelli@company.tn', 'direction': directions[3], 'poste': 'Commercial Senior', 'telephone': '+216 98 444 555'},
    {'nom': 'Chakroun', 'prenom': 'Samia', 'email': 'samia.chakroun@company.tn', 'direction': directions[3], 'poste': 'Responsable Ventes', 'telephone': '+216 98 444 556'},
    {'nom': 'Dridi', 'prenom': 'Omar', 'email': 'omar.dridi@company.tn', 'direction': directions[3], 'poste': 'Business Developer', 'telephone': '+216 98 444 557'},
    
    # Direction Marketing
    {'nom': 'Belaid', 'prenom': 'Sarah', 'email': 'sarah.belaid@company.tn', 'direction': directions[4], 'poste': 'Chef de Produit', 'telephone': '+216 98 555 666'},
    {'nom': 'Khelifi', 'prenom': 'Walid', 'email': 'walid.khelifi@company.tn', 'direction': directions[4], 'poste': 'Community Manager', 'telephone': '+216 98 555 667'},
    {'nom': 'Jammoussi', 'prenom': 'Lina', 'email': 'lina.jammoussi@company.tn', 'direction': directions[4], 'poste': 'Responsable Communication', 'telephone': '+216 98 555 668'},
]

employes = []
base_date = datetime(2018, 1, 1).date()
for i, emp_data in enumerate(employes_data):
    emp_data['date_embauche'] = base_date + timedelta(days=i*30)
    emp_data['actif'] = True
    employe = Employe.objects.create(**emp_data)
    employes.append(employe)

print(f"✓ {len(employes)} employés créés")

# =============================================================================
# CRÉATION DES FORMATIONS
# =============================================================================

print("\n[7/8] Création des formations...")

formations_data = [
    {
        'titre': 'Leadership et Management d\'Équipe',
        'description': 'Formation approfondie sur les techniques de leadership moderne, gestion d\'équipe et développement du potentiel humain.',
        'duree_jours': 5,
        'budget_unitaire': Decimal('2500.00'),
        'organisme': 'Institut de Formation Professionnelle',
        'lieu': 'Tunis, Lac 2',
        'date_debut': datetime.now().date() + timedelta(days=30),
        'date_fin': datetime.now().date() + timedelta(days=35),
        'capacite_max': 20,
        'domaine': 'Management',
        'actif': True
    },
    {
        'titre': 'Comptabilité Analytique et Contrôle de Gestion',
        'description': 'Maîtrise des outils de comptabilité analytique, tableaux de bord et indicateurs de performance.',
        'duree_jours': 4,
        'budget_unitaire': Decimal('2200.00'),
        'organisme': 'Centre de Formation Continue',
        'lieu': 'Sousse',
        'date_debut': datetime.now().date() + timedelta(days=45),
        'date_fin': datetime.now().date() + timedelta(days=49),
        'capacite_max': 15,
        'domaine': 'Finance',
        'actif': True
    },
    {
        'titre': 'Développement Web Full Stack (React & Django)',
        'description': 'Formation intensive sur le développement d\'applications web modernes avec React et Django.',
        'duree_jours': 10,
        'budget_unitaire': Decimal('3500.00'),
        'organisme': 'TechHub Academy',
        'lieu': 'Tunis, Berges du Lac',
        'date_debut': datetime.now().date() + timedelta(days=60),
        'date_fin': datetime.now().date() + timedelta(days=70),
        'capacite_max': 12,
        'domaine': 'Informatique',
        'actif': True
    },
    {
        'titre': 'Techniques de Vente et Négociation Commerciale',
        'description': 'Perfectionnement des techniques de vente, négociation et closing avec des clients B2B et B2C.',
        'duree_jours': 3,
        'budget_unitaire': Decimal('1800.00'),
        'organisme': 'Sales Excellence Center',
        'lieu': 'Sfax',
        'date_debut': datetime.now().date() + timedelta(days=40),
        'date_fin': datetime.now().date() + timedelta(days=43),
        'capacite_max': 25,
        'domaine': 'Commerce',
        'actif': True
    },
    {
        'titre': 'Marketing Digital et Social Media',
        'description': 'Stratégies digitales, SEO/SEA, content marketing et gestion des réseaux sociaux.',
        'duree_jours': 5,
        'budget_unitaire': Decimal('2000.00'),
        'organisme': 'Digital Marketing Institute',
        'lieu': 'Tunis, Centre Ville',
        'date_debut': datetime.now().date() + timedelta(days=50),
        'date_fin': datetime.now().date() + timedelta(days=55),
        'capacite_max': 20,
        'domaine': 'Marketing',
        'actif': True
    },
    {
        'titre': 'Gestion de Projet Agile (Scrum & Kanban)',
        'description': 'Méthodologies agiles pour la gestion de projets IT et innovation.',
        'duree_jours': 3,
        'budget_unitaire': Decimal('1500.00'),
        'organisme': 'Agile Coaching Tunisia',
        'lieu': 'Tunis, Lac 2',
        'date_debut': datetime.now().date() + timedelta(days=35),
        'date_fin': datetime.now().date() + timedelta(days=38),
        'capacite_max': 18,
        'domaine': 'Gestion de Projet',
        'actif': True
    },
    {
        'titre': 'Intelligence Artificielle et Machine Learning',
        'description': 'Introduction à l\'IA, Machine Learning, Deep Learning et applications pratiques.',
        'duree_jours': 8,
        'budget_unitaire': Decimal('4000.00'),
        'organisme': 'AI Research Center',
        'lieu': 'Tunis, Technopole',
        'date_debut': datetime.now().date() + timedelta(days=70),
        'date_fin': datetime.now().date() + timedelta(days=78),
        'capacite_max': 10,
        'domaine': 'Informatique',
        'actif': True
    },
    {
        'titre': 'Audit Interne et Contrôle des Risques',
        'description': 'Techniques d\'audit, gestion des risques et conformité réglementaire.',
        'duree_jours': 4,
        'budget_unitaire': Decimal('2300.00'),
        'organisme': 'Institut des Auditeurs Internes',
        'lieu': 'Tunis',
        'date_debut': datetime.now().date() + timedelta(days=55),
        'date_fin': datetime.now().date() + timedelta(days=59),
        'capacite_max': 15,
        'domaine': 'Finance',
        'actif': True
    }
]

formations = []
for form_data in formations_data:
    formation = Formation.objects.create(**form_data)
    formations.append(formation)
    print(f"  - {formation.titre}")

print(f"✓ {len(formations)} formations créées")

# =============================================================================
# CRÉATION DES DEMANDES DE FORMATION
# =============================================================================

print("\n[8/8] Création des demandes de formation...")

# Demande 1 - Directeur RH (directeur1) - ACCEPTÉE
demande1 = DemandeFormation.objects.create(
    directeur=directeur1,
    statut='acceptee',
    commentaire_directeur='Nous souhaitons renforcer les compétences managériales de notre équipe RH.',
    commentaire_responsable='Demande approuvée. Excellente initiative pour le développement des compétences.',
    traite_par=responsable1,
    date_traitement=datetime.now()
)
demande1.formations.add(formations[0], formations[5])  # Leadership et Gestion de Projet
demande1.employes.add(employes[0], employes[1], employes[2], employes[3])  # 4 employés RH
print(f"  - Demande #{demande1.id} créée (Directeur RH) - ACCEPTÉE")

# Créer les inscriptions pour demande1
for employe in demande1.employes.all():
    for formation in demande1.formations.all():
        InscriptionFormation.objects.create(
            employe=employe,
            formation=formation,
            demande=demande1,
            statut_participation='inscrit'
        )

# Demande 2 - Directeur Finance (directeur2) - EN COURS
demande2 = DemandeFormation.objects.create(
    directeur=directeur2,
    statut='en_cours',
    commentaire_directeur='Formation nécessaire pour améliorer nos processus de contrôle et d\'audit.',
    commentaire_responsable='Demande en cours d\'analyse. Vérification du budget disponible.',
    traite_par=responsable2
)
demande2.formations.add(formations[1], formations[7])  # Comptabilité Analytique et Audit
demande2.employes.add(employes[4], employes[5], employes[6])  # 3 employés Finance
print(f"  - Demande #{demande2.id} créée (Directeur Finance) - EN COURS")

# Demande 3 - Directeur IT (directeur3) - ENVOYÉE
demande3 = DemandeFormation.objects.create(
    directeur=directeur3,
    statut='envoyee',
    commentaire_directeur='Besoin urgent de formation sur les nouvelles technologies pour notre équipe de développement.'
)
demande3.formations.add(formations[2], formations[6])  # Dev Full Stack et IA
demande3.employes.add(employes[8], employes[9], employes[10], employes[11])  # 4 employés IT
print(f"  - Demande #{demande3.id} créée (Directeur IT) - ENVOYÉE")

print(f"✓ 3 demandes de formation créées")

# =============================================================================
# RÉSUMÉ
# =============================================================================

print("\n" + "=" * 80)
print("RÉSUMÉ DES DONNÉES CRÉÉES")
print("=" * 80)
print(f"✓ Directions: {Direction.objects.count()}")
print(f"✓ Employés: {Employe.objects.count()}")
print(f"✓ Formations: {Formation.objects.count()}")
print(f"✓ Directeurs: {Directeur.objects.count()}")
print(f"✓ Responsables: {Responsable.objects.count()}")
print(f"✓ Demandes: {DemandeFormation.objects.count()}")
print(f"✓ Inscriptions: {InscriptionFormation.objects.count()}")

print("\n" + "=" * 80)
print("COMPTES DE CONNEXION")
print("=" * 80)
print("\n🔐 ADMINISTRATEUR:")
print("   Username: admin")
print("   Password: admin123")
print("   URL: http://localhost:8000/admin/")

print("\n👨‍💼 RESPONSABLES DE FORMATION:")
print("   Username: responsable1 | Password: resp123")
print("   Username: responsable2 | Password: resp123")

print("\n👔 DIRECTEURS:")
print("   Username: directeur1 | Password: dir123  (Direction RH)")
print("   Username: directeur2 | Password: dir123  (Direction Finance)")
print("   Username: directeur3 | Password: dir123  (Direction IT)")

print("\n" + "=" * 80)
print("✅ DONNÉES DE TEST CRÉÉES AVEC SUCCÈS!")
print("=" * 80)
print("\n🚀 Vous pouvez maintenant lancer le serveur avec:")
print("   python manage.py runserver")
print("\n📱 Accès à l'application:")
print("   http://localhost:8000/")
print("=" * 80)