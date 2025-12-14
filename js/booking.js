// Hospital booking functionality
let currentPage = 1;
const itemsPerPage = 12;
let allHospitals = [];
let filteredHospitals = [];

document.addEventListener('DOMContentLoaded', function() {
    // Load hospitals on hospital listing page
    if (window.location.pathname.includes('hospitals.html')) {
        loadHospitals();
        setupSearchFilters();
    }
    
    // Load hospital details on profile page
    if (window.location.pathname.includes('hospital-profile.html')) {
        loadHospitalProfile();
        setupAppointmentForm();
    }
    
    // Load featured hospitals on home page
    if (window.location.pathname.includes('index.html')) {
        loadFeaturedHospitals();
    }
});

// Load all hospitals
async function loadHospitals() {
    try {
        const hospitals = await apiRequest('/hospitals');
        allHospitals = hospitals;
        filteredHospitals = hospitals;
        displayHospitals(filteredHospitals);
    } catch (error) {
        showNotification('Failed to load hospitals', 'error');
    }
}

// Load featured hospitals for home page
async function loadFeaturedHospitals() {
    try {
        const hospitals = await apiRequest('/hospitals/featured');
        displayFeaturedHospitals(hospitals);
    } catch (error) {
        console.error('Failed to load featured hospitals:', error);
    }
}

// Display featured hospitals
function displayFeaturedHospitals(hospitals) {
    const container = document.getElementById('featuredHospitals');
    if (!container) return;
    
    container.innerHTML = '';
    
    hospitals.forEach(hospital => {
        const card = createHospitalCard(hospital);
        container.appendChild(card);
    });
}

// Display hospitals list
function displayHospitals(hospitals) {
    const container = document.getElementById('hospitalsGrid');
    if (!container) return;
    
    container.innerHTML = '';
    
    const startIndex = (currentPage - 1) * itemsPerPage;
    const endIndex = startIndex + itemsPerPage;
    const paginatedHospitals = hospitals.slice(startIndex, endIndex);
    
    if (paginatedHospitals.length === 0) {
        container.innerHTML = '<p>No hospitals found matching your criteria.</p>';
        return;
    }
    
    paginatedHospitals.forEach(hospital => {
        const card = createHospitalCard(hospital);
        container.appendChild(card);
    });
    
    updatePagination(hospitals.length);
}

// Create hospital card element
function createHospitalCard(hospital) {
    const card = document.createElement('div');
    card.className = 'hospital-card';
    
    const imageUrl = hospital.image_url || 'https://via.placeholder.com/300x200';
    const rating = hospital.rating || 0;
    const reviews = hospital.total_reviews || 0;
    
    card.innerHTML = `
        <div class="hospital-image">
            <img src="${imageUrl}" alt="${hospital.name}" onerror="this.src='https://via.placeholder.com/300x200'">
        </div>
        <div class="hospital-info">
            <h3 class="hospital-name">${hospital.name}</h3>
            <p class="hospital-category">${hospital.category}</p>
            <p class="hospital-address">
                <i class="fas fa-map-marker-alt"></i> 
                ${hospital.address}, ${hospital.city}
            </p>
            <div class="hospital-rating">
                <div class="rating-stars">
                    ${generateStars(rating)}
                </div>
                <span>${rating} (${reviews} reviews)</span>
            </div>
            <div class="hospital-actions">
                <button class="btn btn-primary btn-small" onclick="viewHospital(${hospital.id})">
                    View Details
                </button>
                <button class="btn btn-secondary btn-small" onclick="bookAppointment(${hospital.id})">
                    Book Now
                </button>
            </div>
        </div>
    `;
    
    return card;
}

// Generate star rating HTML
function generateStars(rating) {
    const fullStars = Math.floor(rating);
    const halfStar = rating % 1 >= 0.5 ? 1 : 0;
    const emptyStars = 5 - fullStars - halfStar;
    
    let stars = '';
    for (let i = 0; i < fullStars; i++) {
        stars += '<i class="fas fa-star"></i>';
    }
    if (halfStar) {
        stars += '<i class="fas fa-star-half-alt"></i>';
    }
    for (let i = 0; i < emptyStars; i++) {
        stars += '<i class="far fa-star"></i>';
    }
    
    return stars;
}

// Setup search and filters
function setupSearchFilters() {
    const searchInput = document.getElementById('searchInput');
    const searchBtn = document.getElementById('searchBtn');
    const categoryFilter = document.getElementById('categoryFilter');
    const cityFilter = document.getElementById('cityFilter');
    const filterBtn = document.getElementById('filterBtn');
    const resetBtn = document.getElementById('resetBtn');
    
    // Search functionality
    if (searchBtn) {
        searchBtn.addEventListener('click', performSearch);
    }
    
    if (searchInput) {
        searchInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                performSearch();
            }
        });
    }
    
    // Filter functionality
    if (filterBtn) {
        filterBtn.addEventListener('click', performSearch);
    }
    
    // Reset filters
    if (resetBtn) {
        resetBtn.addEventListener('click', function() {
            if (searchInput) searchInput.value = '';
            if (categoryFilter) categoryFilter.value = '';
            if (cityFilter) cityFilter.value = '';
            filteredHospitals = allHospitals;
            currentPage = 1;
            displayHospitals(filteredHospitals);
        });
    }
}

// Perform search and filter
function performSearch() {
    const searchTerm = document.getElementById('searchInput')?.value.toLowerCase() || '';
    const category = document.getElementById('categoryFilter')?.value || '';
    const city = document.getElementById('cityFilter')?.value.toLowerCase() || '';
    
    filteredHospitals = allHospitals.filter(hospital => {
        const matchesSearch = !searchTerm || 
            hospital.name.toLowerCase().includes(searchTerm) ||
            hospital.address.toLowerCase().includes(searchTerm);
        
        const matchesCategory = !category || hospital.category === category;
        const matchesCity = !city || hospital.city.toLowerCase().includes(city);
        
        return matchesSearch && matchesCategory && matchesCity;
    });
    
    currentPage = 1;
    displayHospitals(filteredHospitals);
}

// Update pagination
function updatePagination(totalItems) {
    const paginationContainer = document.getElementById('pagination');
    if (!paginationContainer) return;
    
    const totalPages = Math.ceil(totalItems / itemsPerPage);
    
    if (totalPages <= 1) {
        paginationContainer.innerHTML = '';
        return;
    }
    
    let paginationHTML = '';
    
    // Previous button
    if (currentPage > 1) {
        paginationHTML += `<button onclick="changePage(${currentPage - 1})">Previous</button>`;
    }
    
    // Page numbers
    for (let i = 1; i <= totalPages; i++) {
        const isActive = i === currentPage ? 'active' : '';
        paginationHTML += `<button class="${isActive}" onclick="changePage(${i})">${i}</button>`;
    }
    
    // Next button
    if (currentPage < totalPages) {
        paginationHTML += `<button onclick="changePage(${currentPage + 1})">Next</button>`;
    }
    
    paginationContainer.innerHTML = paginationHTML;
}

// Change page
function changePage(page) {
    currentPage = page;
    displayHospitals(filteredHospitals);
}

// View hospital details
function viewHospital(hospitalId) {
    window.location.href = `hospital-profile.html?id=${hospitalId}`;
}

// Book appointment (redirect to hospital profile)
function bookAppointment(hospitalId) {
    if (!requireAuth()) return;
    window.location.href = `hospital-profile.html?id=${hospitalId}#booking`;
}

// Load hospital profile
async function loadHospitalProfile() {
    const urlParams = new URLSearchParams(window.location.search);
    const hospitalId = urlParams.get('id');
    
    if (!hospitalId) {
        showNotification('Hospital not found', 'error');
        window.location.href = 'hospitals.html';
        return;
    }
    
    try {
        const hospital = await apiRequest(`/hospitals/${hospitalId}`);
        displayHospitalProfile(hospital);
        loadHospitalServices(hospitalId);
    } catch (error) {
        showNotification('Failed to load hospital details', 'error');
        window.location.href = 'hospitals.html';
    }
}

// Display hospital profile
function displayHospitalProfile(hospital) {
    // Update page header
    const hospitalName = document.getElementById('hospitalName');
    const hospitalCategory = document.getElementById('hospitalCategory');
    if (hospitalName) hospitalName.textContent = hospital.name;
    if (hospitalCategory) hospitalCategory.textContent = hospital.category;
    
    // Update hospital image
    const hospitalImage = document.getElementById('hospitalImage');
    if (hospitalImage && hospital.image_url) {
        hospitalImage.src = hospital.image_url;
    }
    
    // Update rating
    const hospitalRating = document.getElementById('hospitalRating');
    const totalReviews = document.getElementById('totalReviews');
    if (hospitalRating) hospitalRating.textContent = hospital.rating || 0;
    if (totalReviews) totalReviews.textContent = hospital.total_reviews || 0;
    
    // Update emergency badge
    const emergencyBadge = document.getElementById('emergencyBadge');
    if (emergencyBadge) {
        emergencyBadge.style.display = hospital.emergency_services ? 'block' : 'none';
    }
    
    // Update description
    const hospitalDescription = document.getElementById('hospitalDescription');
    if (hospitalDescription) {
        hospitalDescription.textContent = hospital.description || 'No description available.';
    }
    
    // Update details
    const hospitalAddress = document.getElementById('hospitalAddress');
    const hospitalPhone = document.getElementById('hospitalPhone');
    const hospitalEmail = document.getElementById('hospitalEmail');
    const hospitalTimings = document.getElementById('hospitalTimings');
    
    if (hospitalAddress) hospitalAddress.textContent = `${hospital.address}, ${hospital.city}, ${hospital.state} - ${hospital.pincode}`;
    if (hospitalPhone) hospitalPhone.textContent = hospital.phone;
    if (hospitalEmail) hospitalEmail.textContent = hospital.email || 'Not available';
    if (hospitalTimings) hospitalTimings.textContent = `${hospital.opening_time} - ${hospital.closing_time}`;
    
    // Display facilities
    if (hospital.facilities) {
        displayFacilities(JSON.parse(hospital.facilities));
    }
}

// Load hospital services
async function loadHospitalServices(hospitalId) {
    try {
        const services = await apiRequest(`/services?hospital_id=${hospitalId}`);
        displayServices(services);
        populateServiceSelect(services);
    } catch (error) {
        console.error('Failed to load services:', error);
    }
}

// Display services
function displayServices(services) {
    const container = document.getElementById('servicesGrid');
    if (!container) return;
    
    container.innerHTML = '';
    
    services.forEach(service => {
        const card = document.createElement('div');
        card.className = 'service-card';
        card.innerHTML = `
            <h3>${service.name}</h3>
            <p>${service.description || 'No description available'}</p>
            <div class="service-price">${formatCurrency(service.price)}</div>
            <div class="service-duration">Duration: ${service.duration_minutes} minutes</div>
        `;
        container.appendChild(card);
    });
}

// Populate service select dropdown
function populateServiceSelect(services) {
    const serviceSelect = document.getElementById('serviceSelect');
    if (!serviceSelect) return;
    
    serviceSelect.innerHTML = '<option value="">Choose a service...</option>';
    
    services.forEach(service => {
        const option = document.createElement('option');
        option.value = service.id;
        option.textContent = `${service.name} - ${formatCurrency(service.price)}`;
        option.dataset.price = service.price;
        serviceSelect.appendChild(option);
    });
}

// Display facilities
function displayFacilities(facilities) {
    const container = document.getElementById('facilitiesGrid');
    if (!container) return;
    
    container.innerHTML = '';
    
    facilities.forEach(facility => {
        const card = document.createElement('div');
        card.className = 'facility-card';
        card.innerHTML = `
            <i class="fas fa-check-circle"></i>
            <h3>${facility}</h3>
        `;
        container.appendChild(card);
    });
}

// Setup appointment form
function setupAppointmentForm() {
    const appointmentForm = document.getElementById('appointmentForm');
    const serviceSelect = document.getElementById('serviceSelect');
    const totalPrice = document.getElementById('totalPrice');
    
    if (!appointmentForm) return;
    
    // Update price when service is selected
    if (serviceSelect && totalPrice) {
        serviceSelect.addEventListener('change', function() {
            const selectedOption = this.options[this.selectedIndex];
            const price = selectedOption.dataset.price || 0;
            totalPrice.textContent = parseFloat(price).toFixed(2);
        });
    }
    
    // Handle form submission
    appointmentForm.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        if (!requireAuth()) return;
        
        const urlParams = new URLSearchParams(window.location.search);
        const hospitalId = urlParams.get('id');
        
        if (!hospitalId) {
            showNotification('Hospital not found', 'error');
            return;
        }
        
        const formData = new FormData(appointmentForm);
        const submitBtn = appointmentForm.querySelector('button[type="submit"]');
        const originalText = submitBtn.innerHTML;
        
        try {
            showLoading(submitBtn, 'Booking...');
            
            const appointmentData = {
                hospital_id: parseInt(hospitalId),
                service_id: parseInt(formData.get('service_id') || serviceSelect.value),
                appointment_date: new Date(`${formData.get('appointment_date')}T${formData.get('appointment_time')}:00`),
                patient_name: formData.get('patient_name'),
                patient_phone: formData.get('patient_phone'),
                patient_email: formData.get('patient_email'),
                patient_age: formData.get('patient_age') ? parseInt(formData.get('patient_age')) : null,
                patient_gender: formData.get('patient_gender'),
                symptoms: formData.get('symptoms')
            };
            
            const appointment = await apiRequest('/appointments/book', {
                method: 'POST',
                body: JSON.stringify(appointmentData)
            });
            
            showNotification('Appointment booked successfully! Proceeding to payment...', 'success');
            
            // Redirect to payment
            setTimeout(() => {
                window.location.href = `payment.html?appointment_id=${appointment.id}`;
            }, 2000);
            
        } catch (error) {
            showNotification(error.message || 'Failed to book appointment', 'error');
        } finally {
            hideLoading(submitBtn, originalText);
        }
    });
}

// Export functions
window.viewHospital = viewHospital;
window.bookAppointment = bookAppointment;
window.changePage = changePage;
