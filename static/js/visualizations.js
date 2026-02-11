// Visualizations and Interactive Features
// Chart.js would be loaded via CDN in templates

document.addEventListener('DOMContentLoaded', function() {
    console.log('Visualization module loaded');
    
    // Initialize any charts that exist on the page
    initializeCharts();
});

function initializeCharts() {
    // Topic Distribution Chart
    const topicCanvas = document.getElementById('topicChart');
    if (topicCanvas && typeof Chart !== 'undefined') {
        createTopicChart();
    }
    
    // Emotion  Chart
    const emotionCanvas = document.getElementById('emotionChart');
    if (emotionCanvas && typeof Chart !== 'undefined') {
        createEmotionChart();
    }
    
    // Credibility Breakdown Chart
    const credibilityCanvas = document.getElementById('credibilityChart');
    if (credibilityCanvas && typeof Chart !== 'undefined') {
        createCredibilityChart();
    }
}

function createTopicChart() {
    const canvas = document.getElementById('topicChart');
    const data = JSON.parse(canvas.dataset.topics || '{}');
    
    const labels = Object.keys(data);
    const values = Object.values(data);
    
    new Chart(canvas, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: values,
                backgroundColor: [
                    '#6366f1', '#8b5cf6', '#ec4899', '#10b981',
                    '#f59e0b', '#3b82f6', '#ef4444', '#84cc16'
                ],
                borderWidth: 2,
                borderColor: '#1e293b'
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        color: '#cbd5e1',
                        font: {
                            family: 'Inter',
                            size: 12
                        }
                    }
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return context.label + ': ' + (context.parsed * 100).toFixed(1) + '%';
                        }
                    }
                }
            }
        }
    });
}

function createEmotionChart() {
    const canvas = document.getElementById('emotionChart');
    const data = JSON.parse(canvas.dataset.emotions || '[]');
    
    const labels = data.map(e => e.emotion);
    const values = data.map(e => e.score);
    const colors = data.map(e => e.color);
    
    new Chart(canvas, {
        type: 'radar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Emotion Intensity',
                data: values,
                backgroundColor: 'rgba(99, 102, 241, 0.2)',
                borderColor: '#6366f1',
                borderWidth: 2,
                pointBackgroundColor: colors,
                pointBorderColor: '#fff',
                pointHoverBackgroundColor: '#fff',
                pointHoverBorderColor: colors
            }]
        },
        options: {
            responsive: true,
            scales: {
                r: {
                    min: 0,
                    max: 1,
                    ticks: {
                        color: '#94a3b8',
                        backdropColor: 'transparent'
                    },
                    grid: {
                        color: 'rgba(148, 163, 184, 0.1)'
                    },
                    pointLabels: {
                        color: '#cbd5e1'
                    }
                }
            },
            plugins: {
                legend: {
                    labels: {
                        color: '#cbd5e1'
                    }
                }
            }
        }
    });
}

function createCredibilityChart() {
    const canvas = document.getElementById('credibilityChart');
    const data = JSON.parse(canvas.dataset.scores || '{}');
    
    const labels = Object.keys(data);
    const values = Object.values(data);
    
    new Chart(canvas, {
        type: 'bar',
        data: {
            labels: labels.map(l => l.replace('_', ' ').toUpperCase()),
            datasets: [{
                label: 'Score',
                data: values,
                backgroundColor: [
                    '#6366f1', '#8b5cf6', '#10b981', '#f59e0b', '#3b82f6'
                ],
                borderRadius: 8,
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            indexAxis: 'y',
            scales: {
                x: {
                    min: 0,
                    max: 100,
                    ticks: {
                        color: '#94a3b8'
                    },
                    grid: {
                        color: 'rgba(148, 163, 184, 0.1)'
                    }
                },
                y: {
                    ticks: {
                        color: '#cbd5e1'
                    },
                    grid: {
                        display: false
                    }
                }
            },
            plugins: {
                legend: {
                    display: false
                },
                tooltip: {
                    callbacks: {
                        label: function(context) {
                            return context.parsed.x.toFixed(1) + '/100';
                        }
                    }
                }
            }
        }
    });
}

// Smooth scroll to section
function scrollToSection(sectionId) {
    const element = document.getElementById(sectionId);
    if (element) {
        element.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
}

// Copy text to clipboard
function copyText(text) {
    navigator.clipboard.writeText(text).then(() => {
        showToast('Copied to clipboard!', 'success');
    }).catch(() => {
        showToast('Failed to copy', 'error');
    });
}

// Show toast notification
function showToast(message, type = 'info') {
    const toast = document.createElement('div');
    toast.className = `toast-notification toast-${type}`;
    toast.textContent = message;
    toast.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        padding: 1rem 1.5rem;
        background: ${type === 'success' ? '#10b981' : type === 'error' ? '#ef4444' : '#3b82f6'};
        color: white;
        border-radius: 0.5rem;
        box-shadow: 0 4px 16px rgba(0,0,0,0.3);
        z-index: 10000;
        animation: slideIn 0.3s ease-out;
    `;
    
    document.body.appendChild(toast);
    
    setTimeout(() => {
        toast.style.animation = 'fadeOut 0.3s ease-out';
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}
