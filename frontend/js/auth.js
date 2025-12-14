// Authentication functionality
document.addEventListener('DOMContentLoaded', function() {
    // Login form
    const loginForm = document.getElementById('loginForm');
    if (loginForm) {
        loginForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const email = document.getElementById('loginEmail').value;
            const password = document.getElementById('loginPassword').value;
            const submitBtn = loginForm.querySelector('button[type="submit"]');
            const originalText = submitBtn.innerHTML;
            
            try {
                showLoading(submitBtn, 'Logging in...');
                
                const response = await apiRequest('/auth/login', {
                    method: 'POST',
                    body: JSON.stringify({ email, password })
                });
                
                // Store token and user info
                setAuthToken(response.access_token);
                
                // Get user info
                const userResponse = await apiRequest('/auth/me');
                setCurrentUser(userResponse);
                
                // Update UI
                updateUserUI();
                
                // Show success message
                showNotification('Login successful!', 'success');
                
                // Close modal
                hideModal('loginModal');
                
                // Reset form
                loginForm.reset();
                
                // Redirect if needed
                if (window.location.pathname.includes('index.html')) {
                    // Reload page to update featured hospitals
                    window.location.reload();
                }
                
            } catch (error) {
                showNotification(error.message || 'Login failed', 'error');
            } finally {
                hideLoading(submitBtn, originalText);
            }
        });
    }
    
    // Register form
    const registerForm = document.getElementById('registerForm');
    if (registerForm) {
        registerForm.addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const fullName = document.getElementById('registerName').value;
            const email = document.getElementById('registerEmail').value;
            const username = document.getElementById('registerUsername').value;
            const phone = document.getElementById('registerPhone').value;
            const password = document.getElementById('registerPassword').value;
            const submitBtn = registerForm.querySelector('button[type="submit"]');
            const originalText = submitBtn.innerHTML;
            
            try {
                showLoading(submitBtn, 'Registering...');
                
                const response = await apiRequest('/auth/register', {
                    method: 'POST',
                    body: JSON.stringify({
                        full_name: fullName,
                        email,
                        username,
                        phone,
                        password,
                        role: 'patient'
                    })
                });
                
                // Show success message
                showNotification('Registration successful! Please login.', 'success');
                
                // Close modal and open login
                hideModal('registerModal');
                showModal('loginModal');
                
                // Reset form
                registerForm.reset();
                
            } catch (error) {
                showNotification(error.message || 'Registration failed', 'error');
            } finally {
                hideLoading(submitBtn, originalText);
            }
        });
    }
    
    // Login button
    const loginBtn = document.getElementById('loginBtn');
    if (loginBtn) {
        loginBtn.addEventListener('click', function(e) {
            e.preventDefault();
            showModal('loginModal');
        });
    }
    
    // Register button
    const registerBtn = document.getElementById('registerBtn');
    if (registerBtn) {
        registerBtn.addEventListener('click', function(e) {
            e.preventDefault();
            showModal('registerModal');
        });
    }
    
    // Profile button
    const profileBtn = document.getElementById('profileBtn');
    if (profileBtn) {
        profileBtn.addEventListener('click', function(e) {
            e.preventDefault();
            // Redirect to profile page or show profile modal
            showNotification('Profile feature coming soon!', 'info');
        });
    }
    
    // Logout button
    const logoutBtn = document.getElementById('logoutBtn');
    if (logoutBtn) {
        logoutBtn.addEventListener('click', function(e) {
            e.preventDefault();
            
            // Clear stored data
            removeAuthToken();
            removeCurrentUser();
            
            // Update UI
            updateUserUI();
            
            // Show message
            showNotification('Logged out successfully!', 'success');
            
            // Redirect to home
            window.location.href = 'index.html';
        });
    }
    
    // Show register from login modal
    const showRegisterBtn = document.getElementById('showRegister');
    if (showRegisterBtn) {
        showRegisterBtn.addEventListener('click', function(e) {
            e.preventDefault();
            hideModal('loginModal');
            showModal('registerModal');
        });
    }
    
    // Show login from register modal
    const showLoginBtn = document.getElementById('showLogin');
    if (showLoginBtn) {
        showLoginBtn.addEventListener('click', function(e) {
            e.preventDefault();
            hideModal('registerModal');
            showModal('loginModal');
        });
    }
    
    // Check authentication status on page load
    checkAuthStatus();
});

// Check if user is authenticated
async function checkAuthStatus() {
    const token = getAuthToken();
    if (token) {
        try {
            const user = await apiRequest('/auth/me');
            setCurrentUser(user);
            updateUserUI();
        } catch (error) {
            // Token is invalid, clear it
            removeAuthToken();
            removeCurrentUser();
            updateUserUI();
        }
    }
}

// Protected route check
function requireAuth() {
    const token = getAuthToken();
    if (!token) {
        showNotification('Please login to continue', 'warning');
        showModal('loginModal');
        return false;
    }
    return true;
}

// Check if user is admin
function isAdmin() {
    const user = getCurrentUser();
    return user && user.role === 'admin';
}

// Export functions
window.requireAuth = requireAuth;
window.isAdmin = isAdmin;
