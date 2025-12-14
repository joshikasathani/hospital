// Payment functionality
let razorpayInstance;

document.addEventListener('DOMContentLoaded', function() {
    // Load payment page
    if (window.location.pathname.includes('payment.html')) {
        loadPaymentDetails();
    }
    
    // Handle contact form submission
    const contactForm = document.getElementById('contactForm');
    if (contactForm) {
        contactForm.addEventListener('submit', handleContactForm);
    }
    
    // Setup FAQ accordion
    setupFAQ();
});

// Load payment details
async function loadPaymentDetails() {
    const urlParams = new URLSearchParams(window.location.search);
    const appointmentId = urlParams.get('appointment_id');
    
    if (!appointmentId) {
        showNotification('Appointment not found', 'error');
        window.location.href = 'hospitals.html';
        return;
    }
    
    try {
        // Get appointment details
        const appointment = await apiRequest(`/appointments/${appointmentId}`);
        displayPaymentDetails(appointment);
        
        // Create Razorpay order
        const order = await createPaymentOrder(appointment);
        setupRazorpay(order, appointment);
        
    } catch (error) {
        showNotification('Failed to load payment details', 'error');
        window.location.href = 'hospitals.html';
    }
}

// Display payment details
function displayPaymentDetails(appointment) {
    const container = document.getElementById('paymentDetails');
    if (!container) return;
    
    container.innerHTML = `
        <div class="payment-summary">
            <h2>Payment Summary</h2>
            <div class="summary-item">
                <span>Hospital:</span>
                <span>${appointment.hospital_name}</span>
            </div>
            <div class="summary-item">
                <span>Service:</span>
                <span>${appointment.service_name}</span>
            </div>
            <div class="summary-item">
                <span>Date & Time:</span>
                <span>${formatDate(appointment.appointment_date)}</span>
            </div>
            <div class="summary-item">
                <span>Patient:</span>
                <span>${appointment.patient_name}</span>
            </div>
            <div class="summary-item total">
                <span>Total Amount:</span>
                <span>${formatCurrency(appointment.service_price)}</span>
            </div>
        </div>
    `;
}

// Create payment order
async function createPaymentOrder(appointment) {
    try {
        const order = await apiRequest('/payments/create-order', {
            method: 'POST',
            body: JSON.stringify({
                amount: appointment.service_price,
                receipt: `appointment_${appointment.id}`,
                notes: {
                    appointment_id: appointment.id,
                    hospital_id: appointment.hospital_id,
                    service_id: appointment.service_id
                }
            })
        });
        
        return order;
    } catch (error) {
        throw new Error('Failed to create payment order');
    }
}

// Setup Razorpay payment
function setupRazorpay(order, appointment) {
    const options = {
        key: 'rzp_test_1234567890', // Test key
        amount: order.amount,
        currency: order.currency,
        name: 'MediBook',
        description: `Appointment at ${appointment.hospital_name}`,
        order_id: order.id,
        handler: function(response) {
            handlePaymentSuccess(response, appointment);
        },
        prefill: {
            name: appointment.patient_name,
            email: appointment.patient_email,
            contact: appointment.patient_phone
        },
        theme: {
            color: '#3498db'
        },
        modal: {
            ondismiss: function() {
                showNotification('Payment cancelled', 'warning');
            }
        }
    };
    
    razorpayInstance = new Razorpay(options);
    
    // Show pay button
    const payButton = document.getElementById('payButton');
    if (payButton) {
        payButton.style.display = 'block';
        payButton.addEventListener('click', function() {
            razorpayInstance.open();
        });
    }
}

// Handle payment success
async function handlePaymentSuccess(response, appointment) {
    try {
        // Verify payment
        await apiRequest('/payments/verify', {
            method: 'POST',
            body: JSON.stringify({
                razorpay_order_id: response.razorpay_order_id,
                razorpay_payment_id: response.razorpay_payment_id,
                razorpay_signature: response.razorpay_signature
            })
        });
        
        showNotification('Payment successful! Appointment confirmed.', 'success');
        
        // Redirect to confirmation page
        setTimeout(() => {
            window.location.href = `appointment-confirmation.html?appointment_id=${appointment.id}`;
        }, 2000);
        
    } catch (error) {
        showNotification('Payment verification failed', 'error');
    }
}

// Handle contact form submission
async function handleContactForm(e) {
    e.preventDefault();
    
    const formData = new FormData(e.target);
    const submitBtn = e.target.querySelector('button[type="submit"]');
    const originalText = submitBtn.innerHTML;
    
    try {
        showLoading(submitBtn, 'Sending...');
        
        const enquiryData = {
            name: formData.get('name'),
            email: formData.get('email'),
            phone: formData.get('phone'),
            subject: formData.get('subject'),
            message: formData.get('message')
        };
        
        await apiRequest('/enquiries', {
            method: 'POST',
            body: JSON.stringify(enquiryData)
        });
        
        showNotification('Message sent successfully! We will get back to you soon.', 'success');
        e.target.reset();
        
    } catch (error) {
        showNotification(error.message || 'Failed to send message', 'error');
    } finally {
        hideLoading(submitBtn, originalText);
    }
}

// Setup FAQ accordion
function setupFAQ() {
    const faqItems = document.querySelectorAll('.faq-item');
    
    faqItems.forEach(item => {
        const question = item.querySelector('.faq-question');
        
        question.addEventListener('click', function() {
            // Close other items
            faqItems.forEach(otherItem => {
                if (otherItem !== item) {
                    otherItem.classList.remove('active');
                }
            });
            
            // Toggle current item
            item.classList.toggle('active');
        });
    });
}

// Create appointment confirmation page
function createAppointmentConfirmationPage() {
    const confirmationHTML = `
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Appointment Confirmed - MediBook</title>
        <link rel="stylesheet" href="css/style.css">
        <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css">
    </head>
    <body>
        <!-- Navigation -->
        <nav class="navbar">
            <div class="nav-container">
                <div class="nav-logo">
                    <i class="fas fa-hospital"></i>
                    <span>MediBook</span>
                </div>
                <ul class="nav-menu">
                    <li><a href="index.html" class="nav-link">Home</a></li>
                    <li><a href="about.html" class="nav-link">About</a></li>
                    <li><a href="hospitals.html" class="nav-link">Hospitals</a></li>
                    <li><a href="contact.html" class="nav-link">Contact</a></li>
                    <li><a href="#" id="profileBtn" class="nav-link">Profile</a></li>
                    <li><a href="#" id="logoutBtn" class="nav-link">Logout</a></li>
                </ul>
            </div>
        </nav>

        <!-- Confirmation Section -->
        <section class="confirmation-section">
            <div class="container">
                <div class="confirmation-content">
                    <div class="success-icon">
                        <i class="fas fa-check-circle"></i>
                    </div>
                    <h1>Appointment Confirmed!</h1>
                    <p>Your appointment has been successfully booked and payment received.</p>
                    
                    <div class="appointment-details" id="appointmentDetails">
                        <!-- Details will be loaded here -->
                    </div>
                    
                    <div class="confirmation-actions">
                        <a href="hospitals.html" class="btn btn-primary">Book Another Appointment</a>
                        <a href="index.html" class="btn btn-secondary">Go to Home</a>
                    </div>
                </div>
            </div>
        </section>

        <!-- Footer -->
        <footer class="footer">
            <div class="container">
                <div class="footer-content">
                    <div class="footer-section">
                        <h3>MediBook</h3>
                        <p>Your trusted healthcare booking platform</p>
                    </div>
                    <div class="footer-section">
                        <h4>Quick Links</h4>
                        <ul>
                            <li><a href="hospitals.html">Find Hospitals</a></li>
                            <li><a href="about.html">About Us</a></li>
                            <li><a href="contact.html">Contact</a></li>
                        </ul>
                    </div>
                </div>
                <div class="footer-bottom">
                    <p>&copy; 2024 MediBook. All rights reserved.</p>
                </div>
            </div>
        </footer>

        <script src="js/main.js"></script>
        <script src="js/auth.js"></script>
        <script>
            document.addEventListener('DOMContentLoaded', function() {
                loadAppointmentConfirmation();
            });

            async function loadAppointmentConfirmation() {
                const urlParams = new URLSearchParams(window.location.search);
                const appointmentId = urlParams.get('appointment_id');
                
                if (!appointmentId) {
                    window.location.href = 'hospitals.html';
                    return;
                }
                
                try {
                    const appointment = await apiRequest('/appointments/' + appointmentId);
                    displayConfirmationDetails(appointment);
                } catch (error) {
                    showNotification('Failed to load appointment details', 'error');
                    window.location.href = 'hospitals.html';
                }
            }

            function displayConfirmationDetails(appointment) {
                const container = document.getElementById('appointmentDetails');
                container.innerHTML = \`
                    <h3>Appointment Details</h3>
                    <div class="detail-row">
                        <span>Appointment ID:</span>
                        <span>#\${appointment.id}</span>
                    </div>
                    <div class="detail-row">
                        <span>Hospital:</span>
                        <span>\${appointment.hospital_name}</span>
                    </div>
                    <div class="detail-row">
                        <span>Service:</span>
                        <span>\${appointment.service_name}</span>
                    </div>
                    <div class="detail-row">
                        <span>Date & Time:</span>
                        <span>\${formatDate(appointment.appointment_date)}</span>
                    </div>
                    <div class="detail-row">
                        <span>Patient:</span>
                        <span>\${appointment.patient_name}</span>
                    </div>
                    <div class="detail-row">
                        <span>Status:</span>
                        <span class="status-confirmed">Confirmed</span>
                    </div>
                \`;
            }
        </script>
    </body>
    </html>
    `;
    
    return confirmationHTML;
}

// Export functions
window.loadPaymentDetails = loadPaymentDetails;
