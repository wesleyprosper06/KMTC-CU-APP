// KMTC Meru Christian Union - Main JavaScript File
document.addEventListener('DOMContentLoaded', function() {
    initializeSystem();
});

function initializeSystem() {
    console.log('KMTC CU System Initializing...');
    
    // Setup all interactive components
    setupNavigation();
    setupFormValidations();
    setupInteractiveElements();
    setupToastNotifications();
    setupDatePickers();
    setupSearchFunctionality();
    
    // Update current date
    updateCurrentDate();
    
    // Setup auto-refresh for stats (only if elements exist)
    if (window.location.pathname === '/' || window.location.pathname === '/dashboard') {
        setupAutoRefresh();
    }
    
    // Initialize file upload if exists
    const fileInput = document.getElementById('file-input');
    if (fileInput) {
        setupFileUpload();
    }
    
    // Initialize calendar if exists
    const calendarDates = document.getElementById('calendar-dates');
    if (calendarDates) {
        generateCalendar();
    }
}

function setupNavigation() {
    // Make all cards clickable (only if they exist)
    const clickableElements = document.querySelectorAll('[data-href]');
    if (clickableElements.length > 0) {
        clickableElements.forEach(element => {
            const href = element.dataset.href;
            if (href && href !== '#') {
                element.style.cursor = 'pointer';
                element.addEventListener('click', function(e) {
                    if (e.target.tagName !== 'BUTTON' && e.target.tagName !== 'A' && !e.target.closest('button')) {
                        window.location.href = href;
                    }
                });
            }
        });
    }
    
    // Add hover effects to interactive elements (only if they exist)
    const hoverElements = document.querySelectorAll('.stat-card-enhanced, .access-card, .hero-stat, .nav-btn');
    if (hoverElements.length > 0) {
        hoverElements.forEach(element => {
            element.addEventListener('mouseenter', function() {
                this.style.transform = 'translateY(-5px)';
                this.style.boxShadow = '0 15px 30px rgba(0,0,0,0.15)';
            });
            
            element.addEventListener('mouseleave', function() {
                this.style.transform = '';
                this.style.boxShadow = '';
            });
        });
    }
}

function setupFormValidations() {
    const forms = document.querySelectorAll('form');
    if (forms.length === 0) return;
    
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            if (!validateForm(this)) {
                e.preventDefault();
                return false;
            }
            
            // Add loading state
            const submitButton = this.querySelector('button[type="submit"]');
            if (submitButton) {
                const originalText = submitButton.innerHTML;
                submitButton.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Processing...';
                submitButton.disabled = true;
                
                // Re-enable after 5 seconds (safety)
                setTimeout(() => {
                    submitButton.innerHTML = originalText;
                    submitButton.disabled = false;
                }, 5000);
            }
            
            return true;
        });
    });
    
    // Real-time validation for inputs
    const inputs = document.querySelectorAll('input, select, textarea');
    if (inputs.length === 0) return;
    
    inputs.forEach(input => {
        input.addEventListener('blur', function() {
            validateField(this);
        });
        
        // Email validation
        if (input.type === 'email') {
            input.addEventListener('input', function() {
                const email = this.value;
                const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
                
                if (email && !emailRegex.test(email)) {
                    this.classList.add('is-invalid');
                    this.classList.remove('is-valid');
                } else if (email) {
                    this.classList.remove('is-invalid');
                    this.classList.add('is-valid');
                } else {
                    this.classList.remove('is-invalid', 'is-valid');
                }
            });
        }
        
        // Phone validation
        if (input.type === 'tel' || (input.name && input.name.includes('phone'))) {
            input.addEventListener('input', function() {
                const phone = this.value.replace(/\D/g, '');
                if (phone && phone.length < 10) {
                    this.classList.add('is-invalid');
                    this.classList.remove('is-valid');
                } else if (phone) {
                    this.classList.remove('is-invalid');
                    this.classList.add('is-valid');
                } else {
                    this.classList.remove('is-invalid', 'is-valid');
                }
            });
        }
    });
}

function validateForm(form) {
    let isValid = true;
    const requiredFields = form.querySelectorAll('[required]');
    
    requiredFields.forEach(field => {
        if (!field.value.trim()) {
            markFieldInvalid(field, 'This field is required');
            isValid = false;
        } else {
            markFieldValid(field);
        }
    });
    
    // Validate passwords match
    const password = form.querySelector('input[name="password"]');
    const confirmPassword = form.querySelector('input[name="confirm_password"]');
    if (password && confirmPassword && password.value !== confirmPassword.value) {
        markFieldInvalid(confirmPassword, 'Passwords do not match');
        isValid = false;
    }
    
    return isValid;
}

function validateField(field) {
    if (field.hasAttribute('required') && !field.value.trim()) {
        markFieldInvalid(field, 'This field is required');
        return false;
    }
    
    markFieldValid(field);
    return true;
}

function markFieldInvalid(field, message) {
    field.classList.add('is-invalid');
    field.classList.remove('is-valid');
    
    // Remove existing error message
    const existingError = field.parentElement.querySelector('.invalid-feedback');
    if (existingError) {
        existingError.remove();
    }
    
    // Add error message
    const errorDiv = document.createElement('div');
    errorDiv.className = 'invalid-feedback';
    errorDiv.textContent = message;
    errorDiv.style.cssText = 'color: #e74c3c; font-size: 0.875rem; margin-top: 0.25rem;';
    
    field.parentElement.appendChild(errorDiv);
}

function markFieldValid(field) {
    field.classList.remove('is-invalid');
    field.classList.add('is-valid');
    
    // Remove error message
    const errorDiv = field.parentElement.querySelector('.invalid-feedback');
    if (errorDiv) {
        errorDiv.remove();
    }
}

function setupInteractiveElements() {
    // Setup tooltips
    const elementsWithTitle = document.querySelectorAll('[title]');
    if (elementsWithTitle.length > 0) {
        elementsWithTitle.forEach(element => {
            element.addEventListener('mouseenter', showTooltip);
            element.addEventListener('mouseleave', hideTooltip);
        });
    }
    
    // Setup modals
    const modalTriggers = document.querySelectorAll('[data-toggle="modal"]');
    if (modalTriggers.length > 0) {
        modalTriggers.forEach(trigger => {
            trigger.addEventListener('click', function() {
                const modalId = this.dataset.target;
                const modal = document.getElementById(modalId);
                if (modal) {
                    modal.classList.add('show');
                    modal.style.display = 'block';
                    document.body.style.overflow = 'hidden';
                }
            });
        });
        
        // Close modals
        document.querySelectorAll('.modal-close, .modal').forEach(element => {
            element.addEventListener('click', function(e) {
                if (e.target === this || e.target.classList.contains('modal-close')) {
                    this.classList.remove('show');
                    this.style.display = 'none';
                    document.body.style.overflow = '';
                }
            });
        });
        
        // Escape key to close modals
        document.addEventListener('keydown', function(e) {
            if (e.key === 'Escape') {
                document.querySelectorAll('.modal.show').forEach(modal => {
                    modal.classList.remove('show');
                    modal.style.display = 'none';
                    document.body.style.overflow = '';
                });
            }
        });
    }
    
    // Setup tabs
    const tabs = document.querySelectorAll('.tab-trigger');
    if (tabs.length > 0) {
        tabs.forEach(tab => {
            tab.addEventListener('click', function() {
                const tabId = this.dataset.tab;
                switchTab(tabId);
            });
        });
    }
    
    // Setup accordions
    const accordionHeaders = document.querySelectorAll('.accordion-header');
    if (accordionHeaders.length > 0) {
        accordionHeaders.forEach(header => {
            header.addEventListener('click', function() {
                const accordion = this.parentElement;
                accordion.classList.toggle('active');
            });
        });
    }
    
    // Setup member checkboxes for attendance
    const memberCheckboxes = document.querySelectorAll('.member-checkbox');
    if (memberCheckboxes.length > 0) {
        memberCheckboxes.forEach(checkbox => {
            checkbox.addEventListener('click', function(e) {
                if (e.target.type !== 'checkbox') {
                    const input = this.querySelector('input[type="checkbox"]');
                    if (input) {
                        input.checked = !input.checked;
                        this.classList.toggle('checked', input.checked);
                    }
                }
            });
        });
    }
}

function showTooltip(e) {
    const tooltip = document.createElement('div');
    tooltip.className = 'tooltip';
    tooltip.textContent = this.title;
    tooltip.style.cssText = `
        position: absolute;
        background: rgba(0,0,0,0.8);
        color: white;
        padding: 5px 10px;
        border-radius: 4px;
        font-size: 12px;
        z-index: 1000;
        white-space: nowrap;
        pointer-events: none;
    `;
    
    const rect = this.getBoundingClientRect();
    tooltip.style.left = (rect.left + window.scrollX) + 'px';
    tooltip.style.top = (rect.top + window.scrollY - 30) + 'px';
    
    document.body.appendChild(tooltip);
    this.tooltipElement = tooltip;
}

function hideTooltip() {
    if (this.tooltipElement) {
        this.tooltipElement.remove();
        this.tooltipElement = null;
    }
}

function switchTab(tabId) {
    // Hide all tab content
    document.querySelectorAll('.tab-content').forEach(content => {
        content.classList.remove('active');
    });
    
    // Show selected tab content
    const targetContent = document.getElementById(tabId);
    if (targetContent) {
        targetContent.classList.add('active');
    }
    
    // Update active tab trigger
    document.querySelectorAll('.tab-trigger').forEach(tab => {
        tab.classList.remove('active');
        if (tab.dataset.tab === tabId) {
            tab.classList.add('active');
        }
    });
}

function setupToastNotifications() {
    // CSS for toast notifications
    const toastStyle = document.createElement('style');
    toastStyle.textContent = `
        .toast-success,
        .toast-error,
        .toast-info,
        .toast-warning {
            position: fixed;
            top: 20px;
            right: 20px;
            padding: 15px 25px;
            border-radius: 10px;
            color: white;
            font-weight: 600;
            z-index: 1000;
            animation: slideInRight 0.3s ease-out;
            display: flex;
            align-items: center;
            gap: 10px;
            box-shadow: 0 10px 20px rgba(0,0,0,0.2);
        }
        
        .toast-success {
            background: linear-gradient(135deg, #2ecc71, #27ae60);
        }
        
        .toast-error {
            background: linear-gradient(135deg, #e74c3c, #c0392b);
        }
        
        .toast-info {
            background: linear-gradient(135deg, #3498db, #2980b9);
        }
        
        .toast-warning {
            background: linear-gradient(135deg, #f39c12, #d35400);
        }
        
        @keyframes slideInRight {
            from { transform: translateX(100%); opacity: 0; }
            to { transform: translateX(0); opacity: 1; }
        }
        
        @keyframes slideOutRight {
            from { transform: translateX(0); opacity: 1; }
            to { transform: translateX(100%); opacity: 0; }
        }
    `;
    document.head.appendChild(toastStyle);
}

// Global showToast function
function showToast(message, type = 'info', duration = 3000) {
    const toast = document.createElement('div');
    toast.className = `toast-${type}`;
    toast.innerHTML = `
        <i class="fas fa-${getToastIcon(type)}"></i>
        <span>${message}</span>
    `;
    
    document.body.appendChild(toast);
    
    // Auto-remove after duration
    setTimeout(() => {
        toast.style.animation = 'slideOutRight 0.3s ease-out forwards';
        setTimeout(() => toast.remove(), 300);
    }, duration);
}

function getToastIcon(type) {
    switch(type) {
        case 'success': return 'check-circle';
        case 'error': return 'exclamation-circle';
        case 'warning': return 'exclamation-triangle';
        default: return 'info-circle';
    }
}

function setupDatePickers() {
    const dateInputs = document.querySelectorAll('input[type="date"]');
    if (dateInputs.length === 0) return;
    
    dateInputs.forEach(input => {
        // Set min date to today for future dates (except attendance)
        if (!input.hasAttribute('data-allow-past') && !input.name.includes('date_joined')) {
            const today = new Date().toISOString().split('T')[0];
            input.min = today;
            
            // If no value is set, set to today
            if (!input.value && input.name === 'date') {
                input.value = today;
            }
        }
        
        // Set max date for birth dates
        if (input.name && (input.name.includes('dob') || input.name.includes('birth'))) {
            const today = new Date();
            const maxDate = new Date(today.getFullYear() - 16, today.getMonth(), today.getDate());
            input.max = maxDate.toISOString().split('T')[0];
        }
    });
}

function setupSearchFunctionality() {
    const searchBoxes = document.querySelectorAll('.search-box');
    if (searchBoxes.length === 0) return;
    
    searchBoxes.forEach(searchBox => {
        searchBox.addEventListener('input', function() {
            const searchTerm = this.value.toLowerCase();
            const containerId = this.dataset.target;
            const container = document.getElementById(containerId);
            
            if (container) {
                const items = container.querySelectorAll('.searchable-item');
                let visibleCount = 0;
                
                items.forEach(item => {
                    const text = item.textContent.toLowerCase();
                    if (text.includes(searchTerm)) {
                        item.style.display = '';
                        visibleCount++;
                    } else {
                        item.style.display = 'none';
                    }
                });
                
                // Show message if no items found
                if (visibleCount === 0 && searchTerm) {
                    const noResults = container.querySelector('.no-results');
                    if (!noResults) {
                        const noResultsMsg = document.createElement('div');
                        noResultsMsg.className = 'no-results';
                        noResultsMsg.style.cssText = 'text-align: center; padding: 20px; color: #666;';
                        noResultsMsg.innerHTML = '<i class="fas fa-search"></i> No items found';
                        container.appendChild(noResultsMsg);
                    }
                } else {
                    const noResults = container.querySelector('.no-results');
                    if (noResults) noResults.remove();
                }
            }
        });
    });
}

function updateCurrentDate() {
    const now = new Date();
    const options = { 
        weekday: 'long', 
        year: 'numeric', 
        month: 'long', 
        day: 'numeric' 
    };
    const dateString = now.toLocaleDateString('en-US', options);
    
    document.querySelectorAll('.current-date').forEach(el => {
        el.textContent = dateString;
    });
}

function setupAutoRefresh() {
    // Check if we're on a page that should auto-refresh stats
    const hasStatElements = document.querySelector('.stat-value, .summary-value') !== null;
    if (!hasStatElements) return;
    
    // Refresh stats every 30 seconds
    setInterval(() => {
        if (navigator.onLine) {
            refreshDashboardStats();
        }
    }, 30000);
}

async function refreshDashboardStats() {
    try {
        // Note: You need to add the /api/stats endpoint to your Flask app
        // For now, we'll simulate the data
        simulateStatsUpdate();
        
        // Uncomment when you add the endpoint:
        // const response = await fetch('/api/stats');
        // if (response.ok) {
        //     const stats = await response.json();
        //     updateStatsDisplay(stats);
        // }
    } catch (error) {
        console.error('Error refreshing stats:', error);
    }
}

function simulateStatsUpdate() {
    // Simulate updating stats with random data
    const stats = {
        active_members: Math.floor(Math.random() * 100) + 50,
        upcoming_events: Math.floor(Math.random() * 10) + 2,
        pending_prayers: Math.floor(Math.random() * 20) + 5,
        available_resources: Math.floor(Math.random() * 15) + 3
    };
    
    updateStatsDisplay(stats);
}

function updateStatsDisplay(stats) {
    // Update counter elements with animation
    const elements = {
        'stat-members': stats.active_members,
        'stat-events': stats.upcoming_events,
        'stat-prayers': stats.pending_prayers,
        'stat-resources': stats.available_resources
    };
    
    for (const [id, value] of Object.entries(elements)) {
        const element = document.getElementById(id);
        if (element) {
            const currentValue = parseInt(element.textContent) || 0;
            if (currentValue !== value) {
                animateCounter(element, value);
            }
        }
    }
}

function animateCounter(element, target) {
    const current = parseInt(element.textContent) || 0;
    const difference = target - current;
    const duration = 1000;
    const steps = 60;
    const increment = difference / steps;
    let currentValue = current;
    
    const timer = setInterval(() => {
        currentValue += increment;
        if ((increment > 0 && currentValue >= target) || (increment < 0 && currentValue <= target)) {
            element.textContent = target;
            clearInterval(timer);
        } else {
            element.textContent = Math.floor(currentValue);
        }
    }, duration / steps);
}

// Utility function for confirmation dialogs
function confirmAction(message, callback) {
    if (confirm(message)) {
        callback();
    }
}

// Utility function for form data collection
function getFormData(form) {
    const formData = new FormData(form);
    const data = {};
    
    for (const [key, value] of formData.entries()) {
        if (data[key]) {
            if (Array.isArray(data[key])) {
                data[key].push(value);
            } else {
                data[key] = [data[key], value];
            }
        } else {
            data[key] = value;
        }
    }
    
    return data;
}

// File upload preview
function setupFileUpload() {
    const fileInput = document.getElementById('file-input');
    const fileName = document.getElementById('file-name');
    
    if (fileInput && fileName) {
        fileInput.addEventListener('change', function() {
            if (this.files.length > 0) {
                const file = this.files[0];
                fileName.innerHTML = `
                    <strong>Selected file:</strong> ${file.name} 
                    <span style="color: #888;">(${(file.size / 1024 / 1024).toFixed(2)} MB)</span>
                `;
            }
        });
    }
}

// Calendar functions
let currentDate = new Date();

function generateCalendar() {
    const calendarDates = document.getElementById('calendar-dates');
    if (!calendarDates) return;
    
    calendarDates.innerHTML = '';
    
    const year = currentDate.getFullYear();
    const month = currentDate.getMonth();
    const firstDay = new Date(year, month, 1);
    const lastDay = new Date(year, month + 1, 0);
    const daysInMonth = lastDay.getDate();
    const startingDay = firstDay.getDay();
    
    // Update month display
    const monthNames = ["January", "February", "March", "April", "May", "June",
                      "July", "August", "September", "October", "November", "December"];
    const monthDisplay = document.getElementById('current-month');
    if (monthDisplay) {
        monthDisplay.textContent = `${monthNames[month]} ${year}`;
    }
    
    // Add empty cells for days before the first day
    for (let i = 0; i < startingDay; i++) {
        const emptyCell = document.createElement('div');
        emptyCell.className = 'calendar-date';
        calendarDates.appendChild(emptyCell);
    }
    
    // Add days of the month
    const today = new Date();
    const eventDates = new Set();
    
    // Collect event dates (if event cards exist)
    const eventCards = document.querySelectorAll('.event-card');
    if (eventCards.length > 0) {
        eventCards.forEach(card => {
            const eventDate = card.dataset.date;
            if (eventDate) {
                eventDates.add(eventDate);
            }
        });
    }
    
    for (let day = 1; day <= daysInMonth; day++) {
        const dateCell = document.createElement('div');
        dateCell.className = 'calendar-date';
        dateCell.textContent = day;
        
        const dateString = `${year}-${String(month + 1).padStart(2, '0')}-${String(day).padStart(2, '0')}`;
        dateCell.dataset.date = dateString;
        
        // Check if today
        if (day === today.getDate() && month === today.getMonth() && year === today.getFullYear()) {
            dateCell.classList.add('today');
        }
        
        // Check if has events
        if (eventDates.has(dateString)) {
            dateCell.classList.add('event-day');
            dateCell.title = 'Has events scheduled';
        }
        
        dateCell.addEventListener('click', function() {
            showEventsOnDate(this.dataset.date);
        });
        
        calendarDates.appendChild(dateCell);
    }
}

function showEventsOnDate(date) {
    const events = document.querySelectorAll('.event-card');
    if (events.length === 0) return;
    
    let hasEvents = false;
    
    events.forEach(event => {
        if (event.dataset.date === date) {
            event.scrollIntoView({ behavior: 'smooth', block: 'center' });
            event.style.animation = 'pulse 1s';
            setTimeout(() => event.style.animation = '', 1000);
            hasEvents = true;
        }
    });
    
    if (!hasEvents) {
        showToast('No events scheduled for this date', 'info');
    }
}

function prevMonth() {
    currentDate.setMonth(currentDate.getMonth() - 1);
    generateCalendar();
    showToast('Previous month view', 'info');
}

function nextMonth() {
    currentDate.setMonth(currentDate.getMonth() + 1);
    generateCalendar();
    showToast('Next month view', 'info');
}

// Prayer functions
async function prayForRequest(prayerId) {
    try {
        const response = await fetch(`/pray_for/${prayerId}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            }
        });
        
        if (response.ok) {
            const data = await response.json();
            if (data.success) {
                const countElement = document.getElementById(`prayer-count-${prayerId}`);
                if (countElement) {
                    countElement.textContent = data.count;
                }
                showToast('Thank you for praying!', 'success');
            }
        } else {
            showToast('Error recording prayer', 'error');
        }
    } catch (error) {
        console.error('Error:', error);
        showToast('Error recording prayer', 'error');
    }
}

// Filter functions
function filterResources(filterType) {
    const resources = document.querySelectorAll('.searchable-item');
    if (resources.length === 0) return;
    
    let visibleCount = 0;
    
    resources.forEach(resource => {
        if (filterType === 'all' || resource.dataset.type === filterType) {
            resource.style.display = 'block';
            visibleCount++;
        } else {
            resource.style.display = 'none';
        }
    });
    
    // Show message if no resources match filter
    if (visibleCount === 0) {
        showToast(`No ${filterType} resources found`, 'info');
    }
}

function filterEvents(filterType) {
    const events = document.querySelectorAll('.event-card');
    if (events.length === 0) return;
    
    let visibleCount = 0;
    
    events.forEach(event => {
        if (filterType === 'all' || event.dataset.type === filterType) {
            event.style.display = 'block';
            visibleCount++;
        } else {
            event.style.display = 'none';
        }
    });
    
    if (visibleCount === 0) {
        const typeName = filterType.replace('_', ' ');
        showToast(`No ${typeName} events found`, 'info');
    }
}

// Export utilities for global use
window.KMTCSystem = {
    showToast,
    confirmAction,
    getFormData,
    validateForm,
    refreshDashboardStats,
    generateCalendar,
    prevMonth,
    nextMonth,
    prayForRequest,
    filterResources,
    filterEvents,
    setupFileUpload
};

// Initialize on page load
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initializeSystem);
} else {
    initializeSystem();
}