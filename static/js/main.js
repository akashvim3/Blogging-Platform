// Main JavaScript for Advanced Blog
(function($) {
    'use strict';

    // DOM Ready
    $(document).ready(function() {
        initializeComponents();
        setupEventHandlers();
    });

    function initializeComponents() {
        // Auto-hide alerts
        setTimeout(function() {
            $('.alert').fadeOut('slow');
        }, 5000);

        // Initialize tooltips
        if (typeof bootstrap !== 'undefined') {
            var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
            var tooltipList = tooltipTriggerList.map(function(tooltipTriggerEl) {
                return new bootstrap.Tooltip(tooltipTriggerEl);
            });
        }

        // Initialize popovers
        if (typeof bootstrap !== 'undefined') {
            var popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
            var popoverList = popoverTriggerList.map(function(popoverTriggerEl) {
                return new bootstrap.Popover(popoverTriggerEl);
            });
        }

        // Animate elements on scroll
        animateOnScroll();
    }

    function setupEventHandlers() {
        // Smooth scrolling for anchor links
        $('a[href^="#"]').on('click', function(event) {
            var target = $(this.getAttribute('href'));
            if (target.length) {
                event.preventDefault();
                $('html, body').stop().animate({
                    scrollTop: target.offset().top - 100
                }, 1000);
            }
        });

        // Search functionality
        setupSearch();

        // Form validation
        setupFormValidation();

        // Image lazy loading
        setupLazyLoading();

        // Reading progress indicator
        setupReadingProgress();

        // Back to top button
        setupBackToTop();
    }

    function setupSearch() {
        var searchForm = $('.search-box form');
        var searchInput = searchForm.find('input');

        searchForm.on('submit', function(e) {
            var query = searchInput.val().trim();
            if (!query) {
                e.preventDefault();
                searchInput.focus();
            }
        });

        // Search suggestions (if implemented)
        searchInput.on('input', debounce(function() {
            var query = $(this).val().trim();
            if (query.length > 2) {
                // Implement search suggestions here
                fetchSearchSuggestions(query);
            }
        }, 300));
    }

    function setupFormValidation() {
        // Custom form validation
        $('form').on('submit', function(e) {
            var form = $(this);
            var isValid = true;

            // Remove previous error states
            form.find('.is-invalid').removeClass('is-invalid');
            form.find('.invalid-feedback').remove();

            // Validate required fields
            form.find('[required]').each(function() {
                var field = $(this);
                if (!field.val().trim()) {
                    field.addClass('is-invalid');
                    field.after('<div class="invalid-feedback">This field is required.</div>');
                    isValid = false;
                }
            });

            // Validate email fields
            form.find('input[type="email"]').each(function() {
                var field = $(this);
                var email = field.val().trim();
                if (email && !isValidEmail(email)) {
                    field.addClass('is-invalid');
                    field.after('<div class="invalid-feedback">Please enter a valid email address.</div>');
                    isValid = false;
                }
            });

            if (!isValid) {
                e.preventDefault();
                form.find('.is-invalid').first().focus();
            }
        });
    }

    function setupLazyLoading() {
        // Lazy load images
        if ('IntersectionObserver' in window) {
            var imageObserver = new IntersectionObserver(function(entries, observer) {
                entries.forEach(function(entry) {
                    if (entry.isIntersecting) {
                        var img = entry.target;
                        img.src = img.dataset.src;
                        img.classList.remove('lazy');
                        imageObserver.unobserve(img);
                    }
                });
            });

            document.querySelectorAll('img[data-src]').forEach(function(img) {
                imageObserver.observe(img);
            });
        }
    }

    function setupReadingProgress() {
        if ($('.post-content').length) {
            var progressBar = $('<div class="reading-progress"></div>');
            $('body').append(progressBar);

            $(window).on('scroll', function() {
                var winTop = $(window).scrollTop();
                var docHeight = $(document).height();
                var winHeight = $(window).height();
                var totalScroll = (winTop / (docHeight - winHeight)) * 100;

                progressBar.css('width', totalScroll + '%');
            });
        }
    }

    function setupBackToTop() {
        var backToTop = $('<button class="back-to-top btn btn-primary"><i class="fas fa-arrow-up"></i></button>');
        $('body').append(backToTop);

        $(window).on('scroll', function() {
            if ($(window).scrollTop() > 300) {
                backToTop.addClass('show');
            } else {
                backToTop.removeClass('show');
            }
        });

        backToTop.on('click', function() {
            $('html, body').animate({scrollTop: 0}, 800);
        });
    }

    function animateOnScroll() {
        if ('IntersectionObserver' in window) {
            var observer = new IntersectionObserver(function(entries) {
                entries.forEach(function(entry) {
                    if (entry.isIntersecting) {
                        entry.target.classList.add('animate-fadeInUp');
                    }
                });
            }, {threshold: 0.1});

            document.querySelectorAll('.card, .hero-section, .sidebar').forEach(function(el) {
                observer.observe(el);
            });
        }
    }

    function fetchSearchSuggestions(query) {
        // Implement AJAX search suggestions
        $.ajax({
            url: '/api/search-suggestions/',
            data: {q: query},
            success: function(data) {
                // Display suggestions
                displaySearchSuggestions(data.suggestions);
            }
        });
    }

    function displaySearchSuggestions(suggestions) {
        // Implement suggestion display logic
        var dropdown = $('.search-suggestions');
        dropdown.empty();

        suggestions.forEach(function(suggestion) {
            dropdown.append('<a href="#" class="suggestion-item">' + suggestion + '</a>');
        });
    }

    // Utility functions
    function debounce(func, wait, immediate) {
        var timeout;
        return function() {
            var context = this, args = arguments;
            var later = function() {
                timeout = null;
                if (!immediate) func.apply(context, args);
            };
            var callNow = immediate && !timeout;
            clearTimeout(timeout);
            timeout = setTimeout(later, wait);
            if (callNow) func.apply(context, args);
        };
    }

    function isValidEmail(email) {
        var re = /^[^s@]+@[^s@]+.[^s@]+$/;
        return re.test(email);
    }

    // Theme switcher (optional)
    function setupThemeSwitcher() {
        var themeSwitcher = $('.theme-switcher');
        var currentTheme = localStorage.getItem('theme') || 'light';

        $('body').addClass('theme-' + currentTheme);

        themeSwitcher.on('click', function() {
            var newTheme = currentTheme === 'light' ? 'dark' : 'light';
            $('body').removeClass('theme-' + currentTheme).addClass('theme-' + newTheme);
            localStorage.setItem('theme', newTheme);
            currentTheme = newTheme;
        });
    }

    // Export functions for global access
    window.BlogApp = {
        setupSearch: setupSearch,
        setupFormValidation: setupFormValidation,
        debounce: debounce
    };

})(jQuery);

// Add custom CSS for animations and components
$('<style>')
    .prop('type', 'text/css')
    .html(`
        .reading-progress {
            position: fixed;
            top: 0;
            left: 0;
            height: 4px;
            background: linear-gradient(135deg, #e74c3c, #3498db);
            z-index: 9999;
            transition: width 0.3s ease;
        }

        .back-to-top {
            position: fixed;
            bottom: 20px;
            right: 20px;
            width: 50px;
            height: 50px;
            border-radius: 50%;
            opacity: 0;
            visibility: hidden;
            transition: all 0.3s ease;
            z-index: 1000;
        }

        .back-to-top.show {
            opacity: 1;
            visibility: visible;
        }

        .lazy {
            opacity: 0;
            transition: opacity 0.3s;
        }

        .lazy.loaded {
            opacity: 1;
        }

        @media (max-width: 768px) {
            .back-to-top {
                bottom: 10px;
                right: 10px;
                width: 40px;
                height: 40px;
            }
        }
    `)
    .appendTo('head');
