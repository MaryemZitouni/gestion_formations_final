"""
Utilitaires pour l'application formations
Génération de PDF notamment
"""
from django.http import HttpResponse
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from datetime import datetime
from .models import DemandeFormation, Formation, InscriptionFormation


def generer_pdf_resultat_final():
    """
    Génère un PDF avec toutes les formations validées
    """
    # Créer la réponse HTTP
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="resultat_formations_{datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf"'
    
    # Créer le document PDF
    doc = SimpleDocTemplate(response, pagesize=A4)
    elements = []
    
    # Styles
    styles = getSampleStyleSheet()
    
    # Style personnalisé pour le titre
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#2D3748'),
        spaceAfter=30,
        alignment=TA_CENTER,
        fontName='Helvetica-Bold'
    )
    
    # Style pour les sous-titres
    subtitle_style = ParagraphStyle(
        'CustomSubtitle',
        parent=styles['Heading2'],
        fontSize=16,
        textColor=colors.HexColor('#5A67D8'),
        spaceAfter=20,
        spaceBefore=20,
        fontName='Helvetica-Bold'
    )
    
    # Style pour le texte normal
    normal_style = ParagraphStyle(
        'CustomNormal',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.HexColor('#4A5568'),
        spaceAfter=12
    )
    
    # Titre principal
    title = Paragraph("RAPPORT FINAL DES FORMATIONS", title_style)
    elements.append(title)
    
    # Date du rapport
    date_rapport = Paragraph(
        f"Date du rapport : {datetime.now().strftime('%d/%m/%Y à %H:%M')}",
        normal_style
    )
    elements.append(date_rapport)
    elements.append(Spacer(1, 0.3*inch))
    
    # ===== SECTION 1: RÉSUMÉ =====
    elements.append(Paragraph("1. RÉSUMÉ GÉNÉRAL", subtitle_style))
    
    # Statistiques générales
    demandes_acceptees = DemandeFormation.objects.filter(statut='acceptee')
    total_demandes = demandes_acceptees.count()
    total_formations = Formation.objects.filter(employes_inscrits__isnull=False).distinct().count()
    total_budget = sum(demande.get_budget_total() for demande in demandes_acceptees)
    
    resume_data = [
        ['Indicateur', 'Valeur'],
        ['Nombre de demandes acceptées', str(total_demandes)],
        ['Nombre de formations planifiées', str(total_formations)],
        ['Budget total alloué', f"{total_budget:,.2f} TND"],
    ]
    
    resume_table = Table(resume_data, colWidths=[3.5*inch, 2*inch])
    resume_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#5A67D8')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 11),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#F7FAFC')),
        ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#E2E8F0')),
        ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
        ('FONTSIZE', (0, 1), (-1, -1), 10),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F7FAFC')]),
        ('TOPPADDING', (0, 1), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 8),
    ]))
    
    elements.append(resume_table)
    elements.append(Spacer(1, 0.4*inch))
    
    # ===== SECTION 2: DÉTAIL DES DEMANDES ACCEPTÉES =====
    elements.append(Paragraph("2. DÉTAIL DES DEMANDES ACCEPTÉES", subtitle_style))
    
    for idx, demande in enumerate(demandes_acceptees, 1):
        # Titre de la demande
        demande_title = Paragraph(
            f"<b>Demande #{idx} - {demande.directeur.user.get_full_name()}</b>",
            ParagraphStyle(
                'DemandeTitre',
                parent=normal_style,
                fontSize=12,
                textColor=colors.HexColor('#2D3748'),
                fontName='Helvetica-Bold',
                spaceAfter=10
            )
        )
        elements.append(demande_title)
        
        # Informations de la demande
        demande_info = [
            ['Direction', demande.directeur.direction.nom],
            ['Date de demande', demande.date_demande.strftime('%d/%m/%Y')],
            ['Date de traitement', demande.date_traitement.strftime('%d/%m/%Y') if demande.date_traitement else 'N/A'],
            ['Nombre de formations', str(demande.get_nb_formations())],
            ['Nombre d\'employés', str(demande.get_nb_employes())],
            ['Budget total', f"{demande.get_budget_total():,.2f} TND"],
        ]
        
        demande_table = Table(demande_info, colWidths=[2*inch, 3.5*inch])
        demande_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#EDF2F7')),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E0')),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ]))
        
        elements.append(demande_table)
        elements.append(Spacer(1, 0.15*inch))
        
        # Formations de cette demande
        elements.append(Paragraph("<b>Formations incluses :</b>", normal_style))
        
        formations_data = [['Titre', 'Dates', 'Budget unitaire']]
        for formation in demande.formations.all():
            formations_data.append([
                formation.titre,
                f"{formation.date_debut.strftime('%d/%m/%Y')} - {formation.date_fin.strftime('%d/%m/%Y')}",
                f"{formation.budget_unitaire:,.2f} TND"
            ])
        
        formations_table = Table(formations_data, colWidths=[2.5*inch, 1.8*inch, 1.2*inch])
        formations_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#48BB78')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 9),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E0')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F7FAFC')]),
            ('TOPPADDING', (0, 0), (-1, -1), 5),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
        ]))
        
        elements.append(formations_table)
        elements.append(Spacer(1, 0.3*inch))
    
    # Saut de page avant la section suivante
    elements.append(PageBreak())
    
    # ===== SECTION 3: LISTE COMPLÈTE DES FORMATIONS =====
    elements.append(Paragraph("3. LISTE COMPLÈTE DES FORMATIONS PLANIFIÉES", subtitle_style))
    
    formations_validees = Formation.objects.filter(
        employes_inscrits__isnull=False
    ).distinct()
    
    for formation in formations_validees:
        # Titre de la formation
        formation_title = Paragraph(
            f"<b>{formation.titre}</b>",
            ParagraphStyle(
                'FormationTitre',
                parent=normal_style,
                fontSize=12,
                textColor=colors.HexColor('#5A67D8'),
                fontName='Helvetica-Bold',
                spaceAfter=8
            )
        )
        elements.append(formation_title)
        
        # Détails de la formation
        formation_details = [
            ['Organisme', formation.organisme],
            ['Domaine', formation.domaine],
            ['Lieu', formation.lieu],
            ['Dates', f"{formation.date_debut.strftime('%d/%m/%Y')} - {formation.date_fin.strftime('%d/%m/%Y')}"],
            ['Durée', f"{formation.duree_jours} jours"],
            ['Budget unitaire', f"{formation.budget_unitaire:,.2f} TND"],
            ['Participants inscrits', str(formation.employes_inscrits.count())],
            ['Budget total', f"{formation.get_budget_total():,.2f} TND"],
        ]
        
        formation_table = Table(formation_details, colWidths=[2*inch, 3.5*inch])
        formation_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#EBF4FF')),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E0')),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('LEFTPADDING', (0, 0), (-1, -1), 8),
        ]))
        
        elements.append(formation_table)
        elements.append(Spacer(1, 0.15*inch))
        
        # Liste des participants
        inscriptions = formation.employes_inscrits.all()
        if inscriptions.exists():
            elements.append(Paragraph("<b>Participants :</b>", normal_style))
            
            participants_data = [['Nom', 'Direction', 'Poste']]
            for inscription in inscriptions:
                employe = inscription.employe
                participants_data.append([
                    employe.get_full_name(),
                    employe.direction.nom,
                    employe.poste
                ])
            
            participants_table = Table(participants_data, colWidths=[2*inch, 2*inch, 1.5*inch])
            participants_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#F687B3')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 9),
                ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                ('FONTSIZE', (0, 1), (-1, -1), 8),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E0')),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F7FAFC')]),
                ('TOPPADDING', (0, 0), (-1, -1), 5),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
            ]))
            
            elements.append(participants_table)
        
        elements.append(Spacer(1, 0.3*inch))
    
    # ===== FOOTER =====
    elements.append(Spacer(1, 0.5*inch))
    footer_text = Paragraph(
        f"<i>Document généré automatiquement le {datetime.now().strftime('%d/%m/%Y à %H:%M:%S')}</i>",
        ParagraphStyle(
            'Footer',
            parent=normal_style,
            fontSize=8,
            textColor=colors.HexColor('#A0AEC0'),
            alignment=TA_CENTER
        )
    )
    elements.append(footer_text)
    
    # Construire le PDF
    doc.build(elements)
    
    return response