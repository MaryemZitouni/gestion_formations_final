/**
 * Dashboard JavaScript - Style Fincheck
 * Gère les interactions et animations du dashboard
 */

document.addEventListener('DOMContentLoaded', function() {
    
    // ================================================
    // ANIMATIONS DES CARTES AU CHARGEMENT
    // ================================================
    
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };
    
    const observer = new IntersectionObserver(function(entries) {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('visible');
                observer.unobserve(entry.target);
            }
        });
    }, observerOptions);
    
    document.querySelectorAll('.stat-card, .dashboard-card').forEach(card => {
        observer.observe(card);
    });
    
    
    // ================================================
    // COMPTEURS ANIMÉS
    // ================================================
    
    function animateCounter(element) {
        const target = parseInt(element.textContent.replace(/[^0-9]/g, ''));
        const duration = 1500;
        const increment = target / (duration / 16);
        let current = 0;
        
        const timer = setInterval(() => {
            current += increment;
            if (current >= target) {
                element.textContent = target.toLocaleString('fr-FR');
                clearInterval(timer);
            } else {
                element.textContent = Math.floor(current).toLocaleString('fr-FR');
            }
        }, 16);
    }
    
    // Animer les valeurs des stats au chargement
    document.querySelectorAll('.stat-value').forEach(element => {
        animateCounter(element);
    });
    
    
    // ================================================
    // TABS DANS TRANSACTION HISTORY
    // ================================================
    
    const tabButtons = document.querySelectorAll('.tab-btn');
    
    tabButtons.forEach(button => {
        button.addEventListener('click', function() {
            // Retirer active de tous les boutons
            tabButtons.forEach(btn => btn.classList.remove('active'));
            
            // Ajouter active au bouton cliqué
            this.classList.add('active');
            
            // Filtrer le contenu (à implémenter selon vos besoins)
            const filter = this.textContent.toLowerCase();
            filterTransactions(filter);
        });
    });
    
    function filterTransactions(filter) {
        const rows = document.querySelectorAll('.transaction-table tbody tr');
        
        rows.forEach(row => {
            // Logique de filtrage à personnaliser
            if (filter === 'récentes') {
                row.style.display = '';
            } else if (filter === 'anciennes') {
                // Masquer les 3 premières lignes par exemple
                const index = Array.from(rows).indexOf(row);
                row.style.display = index < 3 ? 'none' : '';
            }
        });
    }
    
    
    // ================================================
    // SEARCH GLOBAL DANS HEADER
    // ================================================
    
    const globalSearch = document.getElementById('global-search');
    
    if (globalSearch) {
        globalSearch.addEventListener('input', function(e) {
            const searchTerm = e.target.value.toLowerCase();
            
            // Rechercher dans les transactions
            const transactionRows = document.querySelectorAll('.transaction-table tbody tr');
            
            transactionRows.forEach(row => {
                const text = row.textContent.toLowerCase();
                row.style.display = text.includes(searchTerm) ? '' : 'none';
            });
        });
    }
    
    
    // ================================================
    // SMOOTH SCROLL POUR LES LIENS
    // ================================================
    
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
    
    
    // ================================================
    // TOOLTIPS
    // ================================================
    
    function showTooltip(element, message) {
        const tooltip = document.createElement('div');
        tooltip.className = 'custom-tooltip';
        tooltip.textContent = message;
        document.body.appendChild(tooltip);
        
        const rect = element.getBoundingClientRect();
        tooltip.style.left = rect.left + (rect.width / 2) - (tooltip.offsetWidth / 2) + 'px';
        tooltip.style.top = rect.top - tooltip.offsetHeight - 10 + 'px';
        
        setTimeout(() => {
            tooltip.classList.add('show');
        }, 10);
        
        setTimeout(() => {
            tooltip.classList.remove('show');
            setTimeout(() => tooltip.remove(), 300);
        }, 2000);
    }
    
    
    // ================================================
    // LOADING STATES POUR BOUTONS
    // ================================================
    
    document.querySelectorAll('form').forEach(form => {
        form.addEventListener('submit', function(e) {
            const submitBtn = this.querySelector('[type="submit"]');
            if (submitBtn && !submitBtn.classList.contains('loading')) {
                submitBtn.classList.add('loading');
                submitBtn.disabled = true;
            }
        });
    });
    
    
    // ================================================
    // CONFIRMATION AVANT SUPPRESSION
    // ================================================
    
    document.querySelectorAll('.btn-delete').forEach(btn => {
        btn.addEventListener('click', function(e) {
            if (!confirm('Êtes-vous sûr de vouloir supprimer cet élément ?')) {
                e.preventDefault();
            }
        });
    });
    
    
    // ================================================
    // AUTO-HIDE ALERTS APRÈS 5 SECONDES
    // ================================================
    
    setTimeout(() => {
        document.querySelectorAll('.alert').forEach(alert => {
            alert.style.opacity = '0';
            alert.style.transform = 'translateY(-20px)';
            setTimeout(() => alert.remove(), 300);
        });
    }, 5000);
    
    
    // ================================================
    // REFRESH DATA (OPTIONNEL)
    // ================================================
    
    function refreshDashboardData() {
        // Implémenter le refresh via AJAX si nécessaire
        console.log('Refreshing dashboard data...');
    }
    
    // Refresh automatique toutes les 5 minutes
    setInterval(refreshDashboardData, 300000);
    
    
    // ================================================
    // RESPONSIVE SIDEBAR TOGGLE (MOBILE)
    // ================================================
    
    const sidebarToggle = document.querySelector('.sidebar-toggle');
    const sidebar = document.querySelector('.sidebar');
    
    if (sidebarToggle) {
        sidebarToggle.addEventListener('click', function() {
            sidebar.classList.toggle('active');
        });
    }
    
    // Fermer sidebar au clic en dehors (mobile)
    document.addEventListener('click', function(e) {
        if (window.innerWidth <= 768) {
            if (!sidebar.contains(e.target) && !e.target.classList.contains('sidebar-toggle')) {
                sidebar.classList.remove('active');
            }
        }
    });
    
    
    // ================================================
    // PRINT FUNCTIONALITY
    // ================================================
    
    window.printDashboard = function() {
        window.print();
    };
    
    
    // ================================================
    // EXPORT TO PDF (À IMPLÉMENTER AVEC BACKEND)
    // ================================================
    
    window.exportToPDF = function() {
        // Rediriger vers l'endpoint d'export PDF
        window.location.href = '/responsable/export-pdf/';
    };
    
});


// ================================================
// UTILITY FUNCTIONS
// ================================================

function formatCurrency(amount) {
    return new Intl.NumberFormat('fr-TN', {
        style: 'currency',
        currency: 'TND'
    }).format(amount);
}

function formatDate(date) {
    return new Intl.DateTimeFormat('fr-FR', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
    }).format(new Date(date));
}

function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}