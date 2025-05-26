// Main application JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Activate tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'))
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl)
    });

    // Auto-hide alert messages after 5 seconds
    setTimeout(function() {
        var alerts = document.querySelectorAll('.alert:not(.alert-warning):not(.alert-info)');
        alerts.forEach(function(alert) {
            var bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        });
    }, 5000);

    // Card number formatting (group in 4s)
    const cardNumberInput = document.getElementById('card_number');
    if (cardNumberInput) {
        cardNumberInput.addEventListener('input', function(e) {
            // Remove non-digits
            let value = this.value.replace(/\D/g, '');
            
            // Trim to 16 digits maximum
            if (value.length > 16) {
                value = value.slice(0, 16);
            }
            
            // Format with spaces after every 4 digits
            // this.value = value.replace(/(\d{4})(?=\d)/g, '$1 ');
            this.value = value;
        });
    }

    // Expiry date formatting (MM/YY)
    const expiryDateInput = document.getElementById('expiry_date');
    if (expiryDateInput) {
        expiryDateInput.addEventListener('input', function(e) {
            // Remove non-digits
            let value = this.value.replace(/\D/g, '');
            
            // Insert slash after 2 digits
            if (value.length > 2) {
                value = value.slice(0, 2) + '/' + value.slice(2, 4);
            }
            
            // Limit to MM/YY format (total 5 chars)
            if (value.length > 5) {
                value = value.slice(0, 5);
            }
            
            this.value = value;
        });
    }

    // CVV input validation (3 digits only)
    const cvvInput = document.getElementById('cvv');
    if (cvvInput) {
        cvvInput.addEventListener('input', function(e) {
            // Allow only 3 digits
            this.value = this.value.replace(/\D/g, '').slice(0, 3);
        });
    }

    // Learning license form - Aadhar number validation
    const aadharInput = document.getElementById('aadhar_number');
    if (aadharInput) {
        aadharInput.addEventListener('input', function(e) {
            // Allow only digits and limit to 12
            this.value = this.value.replace(/\D/g, '').slice(0, 12);
        });
    }

    // Date fields - Set min date to today for slot booking
    const slotDateInput = document.getElementById('slot_date');
    if (slotDateInput) {
        const today = new Date();
        const minDate = new Date(today);
        minDate.setDate(today.getDate() + 3); // Minimum 3 days from today
        
        const maxDate = new Date(today);
        maxDate.setDate(today.getDate() + 30); // Maximum 30 days from today
        
        const formatDate = (date) => {
            const year = date.getFullYear();
            const month = String(date.getMonth() + 1).padStart(2, '0');
            const day = String(date.getDate()).padStart(2, '0');
            return `${year}-${month}-${day}`;
        };
        
        slotDateInput.min = formatDate(minDate);
        slotDateInput.max = formatDate(maxDate);
        
        // If no date is set, set it to minimum date
        if (!slotDateInput.value) {
            slotDateInput.value = formatDate(minDate);
        }
    }

    // Admin dashboard - Action form toggle
    const actionSelect = document.querySelector('select[name="action"]');
    if (actionSelect) {
        const reasonField = document.querySelector('textarea[name="reason"]');
        
        actionSelect.addEventListener('change', function() {
            if (this.value === 'reject') {
                reasonField.required = true;
                reasonField.parentElement.classList.add('required');
            } else {
                reasonField.required = false;
                reasonField.parentElement.classList.remove('required');
            }
        });
    }
});
