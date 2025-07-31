// StartupHub Main JavaScript

// Global variables
let currentUser = null;
let notifications = [];

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
    setupEventListeners();
    checkAuthStatus();
});

// Initialize application
function initializeApp() {
    // Initialize tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Initialize popovers
    const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });

    // Add loading states to forms
    setupFormLoadingStates();
    
    // Setup search functionality
    setupSearch();
    
    // Setup notifications
    setupNotifications();
}

// Setup event listeners
function setupEventListeners() {
    // Navigation smooth scrolling
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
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

    // Form validation
    const forms = document.querySelectorAll('.needs-validation');
    forms.forEach(form => {
        form.addEventListener('submit', function(event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        });
    });

    // Auto-hide alerts
    setTimeout(() => {
        const alerts = document.querySelectorAll('.alert');
        alerts.forEach(alert => {
            if (alert.classList.contains('alert-dismissible')) {
                const bsAlert = new bootstrap.Alert(alert);
                bsAlert.close();
            }
        });
    }, 5000);

    // Setup infinite scroll
    setupInfiniteScroll();
    
    // Setup keyboard shortcuts
    setupKeyboardShortcuts();
}

// Check authentication status
async function checkAuthStatus() {
    try {
        const response = await fetch('/api/auth/status');
        if (response.ok) {
            currentUser = await response.json();
            updateUIForAuthenticatedUser();
        }
    } catch (error) {
        console.log('User not authenticated');
    }
}

// Update UI for authenticated user
function updateUIForAuthenticatedUser() {
    if (currentUser) {
        // Update navigation
        const userMenu = document.querySelector('.user-menu');
        if (userMenu) {
            userMenu.style.display = 'block';
        }
        
        // Load user-specific data
        loadUserNotifications();
        loadUserStats();
    }
}

// Setup form loading states
function setupFormLoadingStates() {
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function() {
            const submitBtn = form.querySelector('button[type="submit"]');
            if (submitBtn) {
                const originalText = submitBtn.innerHTML;
                submitBtn.disabled = true;
                submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Loading...';
                
                // Reset after 10 seconds as fallback
                setTimeout(() => {
                    submitBtn.disabled = false;
                    submitBtn.innerHTML = originalText;
                }, 10000);
            }
        });
    });
}

// Setup search functionality
function setupSearch() {
    const searchInputs = document.querySelectorAll('.search-input');
    searchInputs.forEach(input => {
        let searchTimeout;
        input.addEventListener('input', function() {
            clearTimeout(searchTimeout);
            searchTimeout = setTimeout(() => {
                performSearch(this.value, this.dataset.searchType);
            }, 300);
        });
    });
}

// Perform search
async function performSearch(query, type) {
    if (query.length < 2) return;
    
    try {
        const response = await fetch(`/api/search?q=${encodeURIComponent(query)}&type=${type}`);
        const results = await response.json();
        displaySearchResults(results, type);
    } catch (error) {
        console.error('Search error:', error);
    }
}

// Display search results
function displaySearchResults(results, type) {
    const resultsContainer = document.querySelector(`#${type}-search-results`);
    if (!resultsContainer) return;
    
    if (results.length === 0) {
        resultsContainer.innerHTML = '<p class="text-muted">No results found</p>';
        return;
    }
    
    let html = '';
    results.forEach(result => {
        html += createSearchResultCard(result, type);
    });
    
    resultsContainer.innerHTML = html;
}

// Create search result card
function createSearchResultCard(result, type) {
    switch (type) {
        case 'startups':
            return `
                <div class="card mb-3">
                    <div class="card-body">
                        <h6 class="card-title">${result.name}</h6>
                        <p class="card-text text-muted">${result.description.substring(0, 100)}...</p>
                        <div class="d-flex gap-2">
                            <span class="badge bg-primary">${result.industry}</span>
                            <span class="badge bg-secondary">${result.stage}</span>
                        </div>
                    </div>
                </div>
            `;
        case 'jobs':
            return `
                <div class="card mb-3">
                    <div class="card-body">
                        <h6 class="card-title">${result.title}</h6>
                        <p class="card-text text-muted">${result.startup.name}</p>
                        <span class="badge bg-success">${result.role_type}</span>
                    </div>
                </div>
            `;
        case 'users':
            return `
                <div class="card mb-3">
                    <div class="card-body">
                        <h6 class="card-title">${result.first_name} ${result.last_name}</h6>
                        <p class="card-text text-muted">${result.bio || 'No bio available'}</p>
                        <span class="badge bg-info">${result.user_type}</span>
                    </div>
                </div>
            `;
        default:
            return '';
    }
}

// Setup notifications
function setupNotifications() {
    // Request notification permission
    if ('Notification' in window && Notification.permission === 'default') {
        Notification.requestPermission();
    }
    
    // Setup notification polling
    if (currentUser) {
        setInterval(loadUserNotifications, 30000); // Poll every 30 seconds
    }
}

// Load user notifications
async function loadUserNotifications() {
    try {
        const response = await fetch('/api/notifications');
        if (response.ok) {
            notifications = await response.json();
            updateNotificationUI();
        }
    } catch (error) {
        console.error('Error loading notifications:', error);
    }
}

// Update notification UI
function updateNotificationUI() {
    const notificationBadge = document.querySelector('.notification-badge');
    const notificationList = document.querySelector('.notification-list');
    
    if (notificationBadge) {
        const unreadCount = notifications.filter(n => !n.read).length;
        notificationBadge.textContent = unreadCount;
        notificationBadge.style.display = unreadCount > 0 ? 'block' : 'none';
    }
    
    if (notificationList) {
        notificationList.innerHTML = notifications.map(notification => `
            <div class="notification-item ${notification.read ? '' : 'unread'}">
                <div class="notification-content">
                    <h6>${notification.title}</h6>
                    <p>${notification.message}</p>
                    <small class="text-muted">${formatDate(notification.created_at)}</small>
                </div>
            </div>
        `).join('');
    }
}

// Load user stats
async function loadUserStats() {
    try {
        const response = await fetch('/api/user/stats');
        if (response.ok) {
            const stats = await response.json();
            updateStatsUI(stats);
        }
    } catch (error) {
        console.error('Error loading user stats:', error);
    }
}

// Update stats UI
function updateStatsUI(stats) {
    Object.keys(stats).forEach(key => {
        const element = document.querySelector(`#${key}`);
        if (element) {
            element.textContent = stats[key];
        }
    });
}

// Setup infinite scroll
function setupInfiniteScroll() {
    const containers = document.querySelectorAll('.infinite-scroll');
    containers.forEach(container => {
        let loading = false;
        let page = 1;
        
        container.addEventListener('scroll', function() {
            if (loading) return;
            
            if (container.scrollTop + container.clientHeight >= container.scrollHeight - 100) {
                loading = true;
                loadMoreContent(container, page++).then(() => {
                    loading = false;
                });
            }
        });
    });
}

// Load more content for infinite scroll
async function loadMoreContent(container, page) {
    const type = container.dataset.contentType;
    const url = container.dataset.loadUrl;
    
    try {
        const response = await fetch(`${url}?page=${page}`);
        const data = await response.json();
        
        if (data.items && data.items.length > 0) {
            const newContent = data.items.map(item => createContentCard(item, type)).join('');
            container.insertAdjacentHTML('beforeend', newContent);
        }
    } catch (error) {
        console.error('Error loading more content:', error);
    }
}

// Create content card
function createContentCard(item, type) {
    // This would be implemented based on the content type
    return `<div class="card mb-3"><div class="card-body">${item.title || item.name}</div></div>`;
}

// Setup keyboard shortcuts
function setupKeyboardShortcuts() {
    document.addEventListener('keydown', function(e) {
        // Ctrl/Cmd + K for search
        if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
            e.preventDefault();
            const searchInput = document.querySelector('.global-search');
            if (searchInput) {
                searchInput.focus();
            }
        }
        
        // Escape to close modals
        if (e.key === 'Escape') {
            const openModals = document.querySelectorAll('.modal.show');
            openModals.forEach(modal => {
                const bsModal = bootstrap.Modal.getInstance(modal);
                if (bsModal) {
                    bsModal.hide();
                }
            });
        }
    });
}

// Utility functions
function formatDate(dateString) {
    const date = new Date(dateString);
    const now = new Date();
    const diffTime = Math.abs(now - date);
    const diffDays = Math.ceil(diffTime / (1000 * 60 * 60 * 24));
    
    if (diffDays === 1) {
        return 'Yesterday';
    } else if (diffDays < 7) {
        return `${diffDays} days ago`;
    } else {
        return date.toLocaleDateString();
    }
}

function formatCurrency(amount) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD'
    }).format(amount);
}

function formatNumber(number) {
    return new Intl.NumberFormat('en-US').format(number);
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

function throttle(func, limit) {
    let inThrottle;
    return function() {
        const args = arguments;
        const context = this;
        if (!inThrottle) {
            func.apply(context, args);
            inThrottle = true;
            setTimeout(() => inThrottle = false, limit);
        }
    };
}

// Show toast notification
function showToast(message, type = 'info') {
    const toastContainer = document.querySelector('.toast-container') || createToastContainer();
    
    const toast = document.createElement('div');
    toast.className = `toast align-items-center text-white bg-${type} border-0`;
    toast.setAttribute('role', 'alert');
    toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body">${message}</div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
        </div>
    `;
    
    toastContainer.appendChild(toast);
    
    const bsToast = new bootstrap.Toast(toast);
    bsToast.show();
    
    // Remove toast after it's hidden
    toast.addEventListener('hidden.bs.toast', () => {
        toast.remove();
    });
}

// Create toast container if it doesn't exist
function createToastContainer() {
    const container = document.createElement('div');
    container.className = 'toast-container position-fixed bottom-0 end-0 p-3';
    document.body.appendChild(container);
    return container;
}

// Show loading overlay
function showLoading(message = 'Loading...') {
    const overlay = document.createElement('div');
    overlay.className = 'loading-overlay';
    overlay.innerHTML = `
        <div class="loading-content">
            <div class="spinner-border text-primary" role="status">
                <span class="visually-hidden">Loading...</span>
            </div>
            <p class="mt-3">${message}</p>
        </div>
    `;
    
    document.body.appendChild(overlay);
    return overlay;
}

// Hide loading overlay
function hideLoading(overlay) {
    if (overlay && overlay.parentNode) {
        overlay.parentNode.removeChild(overlay);
    }
}

// Confirm dialog
function confirmDialog(message, title = 'Confirm') {
    return new Promise((resolve) => {
        const modal = document.createElement('div');
        modal.className = 'modal fade';
        modal.innerHTML = `
            <div class="modal-dialog">
                <div class="modal-content">
                    <div class="modal-header">
                        <h5 class="modal-title">${title}</h5>
                        <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
                    </div>
                    <div class="modal-body">
                        <p>${message}</p>
                    </div>
                    <div class="modal-footer">
                        <button type="button" class="btn btn-secondary" data-bs-dismiss="modal">Cancel</button>
                        <button type="button" class="btn btn-primary confirm-btn">Confirm</button>
                    </div>
                </div>
            </div>
        `;
        
        document.body.appendChild(modal);
        
        const bsModal = new bootstrap.Modal(modal);
        bsModal.show();
        
        modal.querySelector('.confirm-btn').addEventListener('click', () => {
            resolve(true);
            bsModal.hide();
        });
        
        modal.addEventListener('hidden.bs.modal', () => {
            resolve(false);
            modal.remove();
        });
    });
}

// Copy to clipboard
async function copyToClipboard(text) {
    try {
        await navigator.clipboard.writeText(text);
        showToast('Copied to clipboard!', 'success');
    } catch (err) {
        console.error('Failed to copy: ', err);
        showToast('Failed to copy to clipboard', 'danger');
    }
}

// Share functionality
async function shareContent(title, text, url) {
    if (navigator.share) {
        try {
            await navigator.share({ title, text, url });
        } catch (err) {
            console.log('Error sharing:', err);
        }
    } else {
        // Fallback to copying URL
        copyToClipboard(url);
    }
}

// Local storage helpers
const storage = {
    set: (key, value) => {
        try {
            localStorage.setItem(key, JSON.stringify(value));
        } catch (e) {
            console.error('Error saving to localStorage:', e);
        }
    },
    
    get: (key, defaultValue = null) => {
        try {
            const item = localStorage.getItem(key);
            return item ? JSON.parse(item) : defaultValue;
        } catch (e) {
            console.error('Error reading from localStorage:', e);
            return defaultValue;
        }
    },
    
    remove: (key) => {
        try {
            localStorage.removeItem(key);
        } catch (e) {
            console.error('Error removing from localStorage:', e);
        }
    }
};

// API helper functions
const api = {
    get: async (url) => {
        const response = await fetch(url);
        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
        return response.json();
    },
    
    post: async (url, data) => {
        const response = await fetch(url, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
        return response.json();
    },
    
    put: async (url, data) => {
        const response = await fetch(url, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(data)
        });
        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
        return response.json();
    },
    
    delete: async (url) => {
        const response = await fetch(url, { method: 'DELETE' });
        if (!response.ok) throw new Error(`HTTP error! status: ${response.status}`);
        return response.json();
    }
};

// Export functions for use in other scripts
window.StartupHub = {
    showToast,
    showLoading,
    hideLoading,
    confirmDialog,
    copyToClipboard,
    shareContent,
    storage,
    api,
    formatDate,
    formatCurrency,
    formatNumber,
    debounce,
    throttle
};