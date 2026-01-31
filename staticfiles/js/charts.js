/**
 * Charts Configuration - Style Fincheck avec Chart.js
 * Configuration des graphiques pour le dashboard
 */

// ================================================
// CONFIGURATION GLOBALE CHART.JS
// ================================================

Chart.defaults.font.family = "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif";
Chart.defaults.font.size = 13;
Chart.defaults.color = '#718096';

// ================================================
// COULEURS FINCHECK
// ================================================

const COLORS = {
    blue: '#5A67D8',
    green: '#48BB78',
    pink: '#F687B3',
    purple: '#9F7AEA',
    orange: '#F6AD55',
    cyan: '#4FD1C5',
    blueGradient: {
        start: 'rgba(90, 103, 216, 0.2)',
        end: 'rgba(90, 103, 216, 0.0)'
    }
};

// ================================================
// HELPER: GRADIENT BACKGROUND
// ================================================

function createGradient(ctx, area, colorStart, colorEnd) {
    const gradient = ctx.createLinearGradient(0, area.bottom, 0, area.top);
    gradient.addColorStop(0, colorEnd);
    gradient.addColorStop(1, colorStart);
    return gradient;
}

// ================================================
// LINE CHART CONFIGURATION
// ================================================

function initLineChart(canvasId, data) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;
    
    const chart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: data.labels,
            datasets: [{
                label: data.label || 'Données',
                data: data.values,
                borderColor: COLORS.blue,
                backgroundColor: function(context) {
                    const chart = context.chart;
                    const {ctx, chartArea} = chart;
                    if (!chartArea) return null;
                    return createGradient(ctx, chartArea, 
                        COLORS.blueGradient.start, 
                        COLORS.blueGradient.end
                    );
                },
                tension: 0.4,
                fill: true,
                pointRadius: 6,
                pointHoverRadius: 8,
                pointBackgroundColor: COLORS.blue,
                pointBorderColor: '#fff',
                pointBorderWidth: 2,
                pointHoverBackgroundColor: COLORS.blue,
                pointHoverBorderColor: '#fff',
                pointHoverBorderWidth: 3,
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            interaction: {
                intersect: false,
                mode: 'index'
            },
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    backgroundColor: '#2D3748',
                    titleColor: '#fff',
                    bodyColor: '#fff',
                    padding: 12,
                    cornerRadius: 8,
                    titleFont: {
                        size: 14,
                        weight: '600'
                    },
                    bodyFont: {
                        size: 16,
                        weight: '700'
                    },
                    displayColors: false,
                    callbacks: {
                        label: function(context) {
                            return context.parsed.y.toLocaleString('fr-FR');
                        }
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    grid: {
                        color: 'rgba(203, 213, 224, 0.3)',
                        drawBorder: false
                    },
                    ticks: {
                        color: '#718096',
                        padding: 10,
                        callback: function(value) {
                            return value.toLocaleString('fr-FR');
                        }
                    }
                },
                x: {
                    grid: {
                        display: false,
                        drawBorder: false
                    },
                    ticks: {
                        color: '#718096',
                        padding: 10
                    }
                }
            }
        }
    });
    
    return chart;
}

// ================================================
// DOUGHNUT CHART CONFIGURATION
// ================================================

function initDoughnutChart(canvasId, data) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;
    
    const chart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: data.labels,
            datasets: [{
                data: data.values,
                backgroundColor: data.colors || [
                    COLORS.blue,
                    COLORS.green,
                    COLORS.pink,
                    COLORS.orange
                ],
                borderWidth: 0,
                hoverOffset: 8
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            cutout: '75%',
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    backgroundColor: '#2D3748',
                    titleColor: '#fff',
                    bodyColor: '#fff',
                    padding: 12,
                    cornerRadius: 8,
                    titleFont: {
                        size: 14,
                        weight: '600'
                    },
                    bodyFont: {
                        size: 16,
                        weight: '700'
                    },
                    displayColors: true,
                    boxWidth: 12,
                    boxHeight: 12,
                    boxPadding: 6,
                    callbacks: {
                        label: function(context) {
                            const label = context.label || '';
                            const value = context.parsed || 0;
                            const total = context.dataset.data.reduce((a, b) => a + b, 0);
                            const percentage = ((value / total) * 100).toFixed(1);
                            return `${label}: ${value} (${percentage}%)`;
                        }
                    }
                }
            }
        }
    });
    
    return chart;
}

// ================================================
// BAR CHART CONFIGURATION
// ================================================

function initBarChart(canvasId, data) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;
    
    const chart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: data.labels,
            datasets: [{
                label: data.label || 'Données',
                data: data.values,
                backgroundColor: COLORS.blue,
                borderRadius: 8,
                maxBarThickness: 40
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    backgroundColor: '#2D3748',
                    padding: 12,
                    cornerRadius: 8,
                    titleFont: {
                        size: 14,
                        weight: '600'
                    },
                    bodyFont: {
                        size: 16,
                        weight: '700'
                    }
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    grid: {
                        color: 'rgba(203, 213, 224, 0.3)',
                        drawBorder: false
                    },
                    ticks: {
                        color: '#718096',
                        padding: 10
                    }
                },
                x: {
                    grid: {
                        display: false,
                        drawBorder: false
                    },
                    ticks: {
                        color: '#718096',
                        padding: 10
                    }
                }
            }
        }
    });
    
    return chart;
}

// ================================================
// ANIMATIONS
// ================================================

function animateChart(chart) {
    chart.update('active');
}

// ================================================
// EXPORT FUNCTIONS
// ================================================

window.chartHelpers = {
    initLineChart,
    initDoughnutChart,
    initBarChart,
    animateChart,
    COLORS
};