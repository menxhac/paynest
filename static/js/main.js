/* ========================================
   PAYNEST MAIN JAVASCRIPT
   Mobile Compatible Interactions
   ======================================== */

// ========================================
// Mobile Navigation Toggle
// ========================================
document.addEventListener('DOMContentLoaded', function() {
    const navToggle = document.getElementById('navToggle');
    const navMenu = document.getElementById('navMenu');
    
    if (navToggle && navMenu) {
        navToggle.addEventListener('click', function() {
            navMenu.classList.toggle('active');
            
            // Toggle icon between bars and times
            const icon = navToggle.querySelector('i');
            if (navMenu.classList.contains('active')) {
                icon.classList.remove('fa-bars');
                icon.classList.add('fa-times');
            } else {
                icon.classList.remove('fa-times');
                icon.classList.add('fa-bars');
            }
        });
        
        // Close menu when clicking outside
        document.addEventListener('click', function(e) {
            if (!navToggle.contains(e.target) && !navMenu.contains(e.target)) {
                navMenu.classList.remove('active');
                const icon = navToggle.querySelector('i');
                icon.classList.remove('fa-times');
                icon.classList.add('fa-bars');
            }
        });
    }
});

// ========================================
// Password Toggle Functionality
// ========================================
function initPasswordToggles() {
    const toggles = document.querySelectorAll('.password-toggle');
    
    toggles.forEach(container => {
        const toggleIcon = container.querySelector('i');
        const input = container.querySelector('input');
        
        if (toggleIcon && input) {
            toggleIcon.addEventListener('click', function(e) {
                e.preventDefault();
                e.stopPropagation();
                
                const type = input.type === 'password' ? 'text' : 'password';
                input.type = type;
                
                // Toggle eye icon
                toggleIcon.classList.toggle('fa-eye');
                toggleIcon.classList.toggle('fa-eye-slash');
            });
        }
    });
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', initPasswordToggles);


// ========================================
// Form Validation Helpers
// ========================================

// Email validation
function isValidEmail(email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
}

// Show error alert
function showError(elementId, message) {
    const alert = document.getElementById(elementId);
    if (alert) {
        alert.textContent = message;
        alert.style.display = 'block';
        
        // Hide after 5 seconds
        setTimeout(() => {
            alert.style.display = 'none';
        }, 5000);
    }
}

// Show success alert
function showSuccess(elementId, message) {
    const alert = document.getElementById(elementId);
    if (alert) {
        alert.textContent = message;
        alert.style.display = 'block';
        
        // Hide after 5 seconds
        setTimeout(() => {
            alert.style.display = 'none';
        }, 5000);
    }
}

// Hide all alerts
function hideAlerts() {
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        alert.style.display = 'none';
    });
}

// ========================================
// Loading Button State
// ========================================
function setButtonLoading(buttonId, isLoading, originalText, loadingText) {
    const button = document.getElementById(buttonId);
    if (!button) return;
    
    button.disabled = isLoading;
    
    if (isLoading) {
        button.innerHTML = '<i class="fas fa-spinner fa-spin"></i> ' + loadingText;
    } else {
        button.innerHTML = originalText;
    }
}

// ========================================
// Smooth Scroll
// ========================================
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function(e) {
        const href = this.getAttribute('href');
        if (href !== '#') {
            e.preventDefault();
            const target = document.querySelector(href);
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        }
    });
});

// ========================================
// Lazy Loading for Images (Future)
// ========================================
if ('IntersectionObserver' in window) {
    const imageObserver = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const img = entry.target;
                if (img.dataset.src) {
                    img.src = img.dataset.src;
                    img.removeAttribute('data-src');
                    imageObserver.unobserve(img);
                }
            }
        });
    });
    
    document.querySelectorAll('img[data-src]').forEach(img => {
        imageObserver.observe(img);
    });
}

// ========================================
// Touch-friendly Interactions
// ========================================

// Add touch feedback to buttons
document.querySelectorAll('button, .btn-login, .btn-social, .category-card, .job-card').forEach(element => {
    element.addEventListener('touchstart', function() {
        this.classList.add('touch-active');
    }, { passive: true });
    
    element.addEventListener('touchend', function() {
        this.classList.remove('touch-active');
    }, { passive: true });
});

// ========================================
// Search Functionality
// ========================================
function performSearch() {
    const searchInput = document.getElementById('searchInput');
    if (searchInput) {
        const query = searchInput.value.trim();
        if (query) {
            window.location.href = '/jobs?search=' + encodeURIComponent(query);
        }
    }
}

// Enter key triggers search
document.addEventListener('keypress', function(e) {
    if (e.key === 'Enter') {
        const searchInput = document.getElementById('searchInput');
        if (searchInput && document.activeElement === searchInput) {
            performSearch();
        }
    }
});

// ========================================
// Mobile Menu Touch Optimization
// ========================================
if ('ontouchstart' in window) {
    // Disable hover effects on mobile for better performance
    const style = document.createElement('style');
    style.textContent = `
        @media (hover: none) {
            .category-card:hover,
            .job-card:hover,
            .btn-social:hover {
                transform: none;
            }
        }
    `;
    document.head.appendChild(style);
}

// ========================================
// Console Message (Development)
// ========================================
console.log('%c🚀 PayNest Loaded Successfully!', 'color: #ff4757; font-size: 16px; font-weight: bold;');
console.log('%cVersion 1.0.0', 'color: #888;');