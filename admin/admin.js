// Admin Panel JavaScript
const API_BASE_URL = 'http://localhost:8000/api';

// Get auth token
function getAdminToken() {
    return localStorage.getItem('adminToken');
}

function setAdminToken(token) {
    localStorage.setItem('adminToken', token);
}

function removeAdminToken() {
    localStorage.removeItem('adminToken');
}

// API request helper
async function adminApiRequest(endpoint, options = {}) {
    const token = getAdminToken();
    const headers = {
        'Content-Type': 'application/json',
        ...options.headers
    };
    
    if (token) {
        headers['Authorization'] = `Bearer ${token}`;
    }
    
    const config = {
        ...options,
        headers
    };
    
    try {
        const response = await fetch(`${API_BASE_URL}${endpoint}`, config);
        
        if (response.status === 401) {
            removeAdminToken();
            window.location.href = 'login.html';
            return;
        }
        
        if (!response.ok) {
            const error = await response.json();
            throw new Error(error.detail || 'API request failed');
        }
        
        return await response.json();
    } catch (error) {
        console.error('Admin API Error:', error);
        throw error;
    }
}

// Show notification
function showAdminNotification(message, type = 'success') {
    const notification = document.createElement('div');
    notification.className = `admin-notification ${type}`;
    notification.textContent = message;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.classList.add('show');
    }, 100);
    
    setTimeout(() => {
        notification.classList.remove('show');
        setTimeout(() => {
            document.body.removeChild(notification);
        }, 300);
    }, 3000);
}

// Loading state
function showAdminLoading(element, text) {
    if (element) {
        element.disabled = true;
        element.innerHTML = `<i class="fas fa-spinner fa-spin"></i> ${text}`;
    }
}

function hideAdminLoading(element, originalText) {
    if (element) {
        element.disabled = false;
        element.innerHTML = originalText;
    }
}

// Admin login
document.addEventListener('DOMContentLoaded', function() {
    const loginForm = document.getElementById('adminLoginForm');
    if (loginForm) {
        loginForm.addEventListener('submit', handleAdminLogin);
    }
    
    // Check if already logged in
    if (getAdminToken() && window.location.pathname !== 'login.html') {
        window.location.href = 'dashboard.html';
    }
});

// Handle admin login
async function handleAdminLogin(e) {
    e.preventDefault();
    
    const email = document.getElementById('email').value;
    const password = document.getElementById('password').value;
    const submitBtn = e.target.querySelector('button[type="submit"]');
    const messageDiv = document.getElementById('loginMessage');
    const originalText = submitBtn.innerHTML;
    
    try {
        showAdminLoading(submitBtn, 'Logging in...');
        
        const response = await adminApiRequest('/auth/login', {
            method: 'POST',
            body: JSON.stringify({ email, password })
        });
        
        // Check if user is admin
        if (response.user && response.user.role === 'admin') {
            setAdminToken(response.access_token);
            showAdminNotification('Login successful!', 'success');
            setTimeout(() => {
                window.location.href = 'dashboard.html';
            }, 1000);
        } else {
            throw new Error('Access denied. Admin privileges required.');
        }
        
    } catch (error) {
        messageDiv.textContent = error.message || 'Login failed';
        messageDiv.className = 'message error';
        messageDiv.style.display = 'block';
    } finally {
        hideAdminLoading(submitBtn, originalText);
    }
}

// Dashboard functionality
async function loadDashboard() {
    if (!getAdminToken()) {
        window.location.href = 'login.html';
        return;
    }
    
    try {
        const dashboard = await adminApiRequest('/admin/dashboard');
        displayDashboardStats(dashboard);
        loadRecentAppointments(dashboard.recent_appointments);
    } catch (error) {
        showAdminNotification('Failed to load dashboard', 'error');
    }
}

// Display dashboard statistics
function displayDashboardStats(data) {
    const counts = data.counts;
    
    // Update stat cards
    updateStatCard('totalHospitals', counts.total_hospitals);
    updateStatCard('totalServices', counts.total_services);
    updateStatCard('totalUsers', counts.total_users);
    updateStatCard('totalAppointments', counts.total_appointments);
    updateStatCard('pendingAppointments', counts.pending_appointments);
    updateStatCard('pendingEnquiries', counts.pending_enquiries);
}

// Update individual stat card
function updateStatCard(id, value) {
    const element = document.getElementById(id);
    if (element) {
        element.textContent = value;
    }
}

// Load recent appointments
function loadRecentAppointments(appointments) {
    const container = document.getElementById('recentAppointments');
    if (!container) return;
    
    container.innerHTML = '';
    
    appointments.forEach(appointment => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>#${appointment.id}</td>
            <td>${appointment.patient_name}</td>
            <td>${appointment.hospital_name}</td>
            <td>${appointment.service_name}</td>
            <td><span class="status-badge ${appointment.status}">${appointment.status}</span></td>
            <td>${formatDate(appointment.created_at)}</td>
        `;
        container.appendChild(row);
    });
}

// Format date
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

// Load hospitals table
async function loadHospitals() {
    if (!getAdminToken()) {
        window.location.href = 'login.html';
        return;
    }
    
    try {
        const hospitals = await adminApiRequest('/admin/hospitals');
        displayHospitalsTable(hospitals);
    } catch (error) {
        showAdminNotification('Failed to load hospitals', 'error');
    }
}

// Display hospitals table
function displayHospitalsTable(hospitals) {
    const tbody = document.getElementById('hospitalsTable');
    if (!tbody) return;
    
    tbody.innerHTML = '';
    
    hospitals.forEach(hospital => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${hospital.id}</td>
            <td>${hospital.name}</td>
            <td>${hospital.category}</td>
            <td>${hospital.city}</td>
            <td>${hospital.phone}</td>
            <td><span class="status-badge ${hospital.is_active ? 'active' : 'inactive'}">${hospital.is_active ? 'Active' : 'Inactive'}</span></td>
            <td>
                <button class="btn btn-secondary btn-small" onclick="editHospital(${hospital.id})">Edit</button>
                <button class="btn btn-danger btn-small" onclick="deleteHospital(${hospital.id})">Delete</button>
            </td>
        `;
        tbody.appendChild(row);
    });
}

// Load appointments table
async function loadAppointments() {
    if (!getAdminToken()) {
        window.location.href = 'login.html';
        return;
    }
    
    try {
        const appointments = await adminApiRequest('/admin/appointments');
        displayAppointmentsTable(appointments);
    } catch (error) {
        showAdminNotification('Failed to load appointments', 'error');
    }
}

// Display appointments table
function displayAppointmentsTable(appointments) {
    const tbody = document.getElementById('appointmentsTable');
    if (!tbody) return;
    
    tbody.innerHTML = '';
    
    appointments.forEach(appointment => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td>${appointment.id}</td>
            <td>${appointment.patient_name}</td>
            <td>${appointment.hospital_name}</td>
            <td>${appointment.service_name}</td>
            <td>${formatDate(appointment.appointment_date)}</td>
            <td><span class="status-badge ${appointment.status}">${appointment.status}</span></td>
            <td>
                <button class="btn btn-secondary btn-small" onclick="updateAppointmentStatus(${appointment.id}, 'confirmed')">Confirm</button>
                <button class="btn btn-success btn-small" onclick="updateAppointmentStatus(${appointment.id}, 'completed')">Complete</button>
                <button class="btn btn-danger btn-small" onclick="updateAppointmentStatus(${appointment.id}, 'cancelled')">Cancel</button>
            </td>
        `;
        tbody.appendChild(row);
    });
}

// Update appointment status
async function updateAppointmentStatus(appointmentId, status) {
    if (!confirm(`Are you sure you want to ${status} this appointment?`)) {
        return;
    }
    
    try {
        await adminApiRequest(`/admin/appointments/${appointmentId}/status`, {
            method: 'PUT',
            body: JSON.stringify({ status })
        });
        
        showAdminNotification(`Appointment ${status} successfully`, 'success');
        loadAppointments(); // Reload the table
    } catch (error) {
        showAdminNotification('Failed to update appointment', 'error');
    }
}

// Delete hospital
async function deleteHospital(hospitalId) {
    if (!confirm('Are you sure you want to delete this hospital?')) {
        return;
    }
    
    try {
        await adminApiRequest(`/admin/hospitals/${hospitalId}`, {
            method: 'DELETE'
        });
        
        showAdminNotification('Hospital deleted successfully', 'success');
        loadHospitals(); // Reload the table
    } catch (error) {
        showAdminNotification('Failed to delete hospital', 'error');
    }
}

// Logout
function adminLogout() {
    if (confirm('Are you sure you want to logout?')) {
        removeAdminToken();
        showAdminNotification('Logged out successfully', 'success');
        setTimeout(() => {
            window.location.href = 'login.html';
        }, 1000);
    }
}

// Export functions
window.loadDashboard = loadDashboard;
window.loadHospitals = loadHospitals;
window.loadAppointments = loadAppointments;
window.updateAppointmentStatus = updateAppointmentStatus;
window.deleteHospital = deleteHospital;
window.adminLogout = adminLogout;
