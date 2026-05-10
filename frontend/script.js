// Replace this with your PythonAnywhere URL after deployment
// For local testing, it automatically uses an empty string (current domain)
const API_BASE_URL = window.location.hostname.includes('localhost') || window.location.hostname.includes('127.0.0.1') || window.location.hostname === ''
    ? '' 
    : 'https://YOUR_USERNAME.pythonanywhere.com';

let currentPage = 1;
let currentCategory = 'all';
let currentListingType = '';
const limit = 6;

// Format price to Indian Rupees (Crores/Lakhs)
function formatIndianPrice(price) {
    if (price >= 10000000) {
        return `₹ ${(price / 10000000).toFixed(2)} Cr`;
    } else if (price >= 100000) {
        return `₹ ${(price / 100000).toFixed(2)} Lakhs`;
    }
    return `₹ ${price.toLocaleString('en-IN')}`;
}

const categoryInfo = {
    'luxurious': {
        title: 'Luxurious Residences',
        subtitle: 'Explore our handpicked collection of luxurious homes featuring premium amenities, elegant design, and prime locations.',
        icon: 'fa-gem',
        image: 'assets/luxurious.png'
    },
    'comfortable': {
        title: 'Comfortable Homes',
        subtitle: 'Well-designed homes that offer comfort, convenience, and great value for families and individuals.',
        icon: 'fa-couch',
        image: 'assets/comfortable.png'
    },
    'value': {
        title: 'Value Homes',
        subtitle: 'Affordable and practical homes that meet your everyday needs without compromising on quality.',
        icon: 'fa-house-user',
        image: 'assets/value.png'
    }
};

async function fetchProperties() {
    const propertyGrid = document.getElementById('property-grid');
    if (!propertyGrid) return; // Only run on listings page

    const loc = document.getElementById('filter-location').value;
    const priceRange = document.getElementById('filter-price').value;
    const type = document.getElementById('filter-type').value;
    const sort = document.getElementById('filter-sort').value;

    let url = `/api/properties?page=${currentPage}`;
    if (currentCategory && currentCategory !== 'all') url += `&category=${currentCategory}`;
    if (currentListingType) url += `&listing_type=${currentListingType}`;
    
    if (loc && loc !== 'All Locations') url += `&location=${loc}`;
    if (type && type !== 'All Types') url += `&type=${type}`;
    if (sort) url += `&sort=${sort}`;
    
    if (priceRange && priceRange !== 'all') {
        const [min, max] = priceRange.split('-');
        url += `&price_min=${min}&price_max=${max}`;
    }

    try {
        const response = await fetch(API_BASE_URL + url);
        const data = await response.json();
        renderProperties(data);
    } catch (error) {
        console.error("Error fetching properties:", error);
        propertyGrid.innerHTML = '<p style="text-align:center; grid-column: 1/-1;">Error loading properties. Make sure backend is running.</p>';
    }
}

function renderProperties(data) {
    const propertyGrid = document.getElementById('property-grid');
    const resultsCount = document.getElementById('results-count');
    
    propertyGrid.innerHTML = '';
    
    const start = (data.page - 1) * data.limit + 1;
    const end = Math.min(data.page * data.limit, data.total);
    resultsCount.textContent = `Showing ${start}-${end} of ${data.total} properties`;

    if (data.data.length === 0) {
        propertyGrid.innerHTML = '<p style="text-align:center; grid-column: 1/-1;">No properties found matching your criteria.</p>';
        return;
    }

    data.data.forEach(prop => {
        const formattedPrice = formatIndianPrice(prop.price);
        const images = prop.image_url.split(',');
        const card = document.createElement('div');
        card.className = 'property-card';
        card.innerHTML = `
            <div class="property-image" data-images='${JSON.stringify(images)}' data-current="0">
                <button class="carousel-btn prev" style="left: 0.5rem; width: 24px; height: 24px;" onclick="changeImage(event, this, -1)"><i class="fa-solid fa-chevron-left" style="font-size: 0.7rem;"></i></button>
                <img src="${images[0]}" alt="${prop.name}">
                <button class="carousel-btn next" style="right: 0.5rem; width: 24px; height: 24px;" onclick="changeImage(event, this, 1)"><i class="fa-solid fa-chevron-right" style="font-size: 0.7rem;"></i></button>
                <div class="property-badge" onclick="toggleSaveProperty(${prop.id}, this)"><i class="${isSaved(prop.id) ? 'fa-solid text-accent' : 'fa-regular'} fa-heart"></i></div>
                <div class="property-counter"><i class="fa-solid fa-camera"></i> <span class="img-count">1/${images.length}</span></div>
            </div>
            <div class="property-info">
                <div class="property-header-row">
                    <h3 class="property-name" style="font-size: 1.1rem;">${prop.name}</h3>
                    <div class="property-price" style="font-size: 1.1rem;">${formattedPrice} <span style="font-size: 0.8rem; color: var(--text-light); font-weight: normal;">${prop.listing_type === 'Rent' ? '/mo' : ''}</span></div>
                </div>
                <div class="property-location" style="font-size: 0.85rem;"><i class="fa-solid fa-location-dot text-light"></i> ${prop.location}</div>
                <div class="property-features">
                    <span><i class="fa-solid fa-bed text-light"></i> ${prop.beds} Beds</span>
                    <span><i class="fa-solid fa-bath text-light"></i> ${prop.baths} Baths</span>
                    <span><i class="fa-solid fa-ruler-combined text-light"></i> ${prop.sqft} sqft</span>
                </div>
                <p class="property-desc">${prop.description}</p>
            </div>
        `;
        propertyGrid.appendChild(card);
    });

    renderPagination(data.total_pages);
}

function renderPagination(totalPages) {
    const paginationContainer = document.querySelector('.pagination');
    if (!paginationContainer) return;
    
    paginationContainer.innerHTML = '';
    
    if (totalPages <= 1) return;

    // Prev Button
    const prevBtn = document.createElement('button');
    prevBtn.className = 'page-btn';
    prevBtn.innerHTML = '<i class="fa-solid fa-chevron-left"></i>';
    prevBtn.onclick = () => { if (currentPage > 1) { currentPage--; fetchProperties(); } };
    paginationContainer.appendChild(prevBtn);

    // Page numbers (simple)
    for (let i = 1; i <= Math.min(5, totalPages); i++) {
        const btn = document.createElement('button');
        btn.className = `page-btn ${currentPage === i ? 'active' : ''}`;
        btn.textContent = i;
        btn.onclick = () => { currentPage = i; fetchProperties(); };
        paginationContainer.appendChild(btn);
    }

    // Next Button
    const nextBtn = document.createElement('button');
    nextBtn.className = 'page-btn';
    nextBtn.innerHTML = '<i class="fa-solid fa-chevron-right"></i>';
    nextBtn.onclick = () => { if (currentPage < totalPages) { currentPage++; fetchProperties(); } };
    paginationContainer.appendChild(nextBtn);
}

function changeImage(event, btn, direction) {
    event.stopPropagation();
    const container = btn.closest('.property-image');
    const imgElement = container.querySelector('img');
    const counterElement = container.querySelector('.img-count');
    
    const images = JSON.parse(container.getAttribute('data-images'));
    let currentIdx = parseInt(container.getAttribute('data-current'));
    
    currentIdx += direction;
    if (currentIdx < 0) currentIdx = images.length - 1;
    if (currentIdx >= images.length) currentIdx = 0;
    
    container.setAttribute('data-current', currentIdx);
    imgElement.src = images[currentIdx];
    counterElement.textContent = `${currentIdx + 1}/${images.length}`;
}

document.addEventListener('DOMContentLoaded', () => {
    const urlParams = new URLSearchParams(window.location.search);
    currentCategory = urlParams.get('category') || 'all';
    currentListingType = urlParams.get('listing_type') || '';

    // Initialize filters if provided in URL (e.g. from AI Matcher redirect)
    const initLocation = urlParams.get('location');
    const initPrice = urlParams.get('price');
    const initType = urlParams.get('type');
    const initSort = urlParams.get('sort');

    if (initLocation && document.getElementById('filter-location')) document.getElementById('filter-location').value = initLocation;
    if (initPrice && document.getElementById('filter-price')) document.getElementById('filter-price').value = initPrice;
    if (initType && document.getElementById('filter-type')) document.getElementById('filter-type').value = initType;
    if (initSort && document.getElementById('filter-sort')) document.getElementById('filter-sort').value = initSort;

    const pageTitle = document.getElementById('page-title');
    const pageSubtitle = document.getElementById('page-subtitle');
    const breadcrumbCategory = document.getElementById('breadcrumb-category');
    const headerIcon = document.getElementById('header-icon');

    if (pageTitle) {
        if (currentListingType) {
            pageTitle.textContent = currentListingType === 'Rent' ? 'Properties for Rent' : 'Properties for Sale';
            pageSubtitle.textContent = `Explore our selection of homes available to ${currentListingType.toLowerCase()} across Karnataka.`;
            breadcrumbCategory.textContent = currentListingType;
        } else if (categoryInfo[currentCategory]) {
            const info = categoryInfo[currentCategory];
            pageTitle.textContent = info.title;
            pageSubtitle.textContent = info.subtitle;
            breadcrumbCategory.textContent = info.title;
            headerIcon.className = `fa-regular ${info.icon} text-accent`;
            
            const header = document.querySelector('.listings-header');
            if(header) header.style.background = `linear-gradient(to right, rgba(255,255,255,0.9) 40%, rgba(255,255,255,0)), url('${info.image}') right/cover no-repeat`;
        } else {
             pageTitle.textContent = "All Properties";
             breadcrumbCategory.textContent = "All Properties";
        }
    }

    // Attach event listeners to filters
    const filters = ['filter-location', 'filter-price', 'filter-type', 'filter-sort'];
    filters.forEach(id => {
        const el = document.getElementById(id);
        if (el) {
            el.addEventListener('change', () => {
                currentPage = 1; // reset on filter change
                fetchProperties();
            });
        }
    });

    // View Toggles
    const viewGrid = document.getElementById('view-grid');
    const viewList = document.getElementById('view-list');
    const propertyGrid = document.getElementById('property-grid');

    if (viewGrid && viewList && propertyGrid) {
        viewGrid.addEventListener('click', () => {
            viewGrid.classList.add('active');
            viewList.classList.remove('active');
            propertyGrid.style.gridTemplateColumns = 'repeat(auto-fill, minmax(350px, 1fr))';
        });
        viewList.addEventListener('click', () => {
            viewList.classList.add('active');
            viewGrid.classList.remove('active');
            propertyGrid.style.gridTemplateColumns = '1fr';
        });
    }

    // Initial fetch if we are on a page that needs it
    if(document.getElementById('property-grid') && window.location.pathname.includes('listings.html')) {
        fetchProperties();
    }
});

// --- Saved Properties Logic ---
function getSavedProperties() {
    return JSON.parse(localStorage.getItem('savedProperties')) || [];
}

function isSaved(id) {
    return getSavedProperties().includes(id);
}

function toggleSaveProperty(id, iconElement) {
    let saved = getSavedProperties();
    if (saved.includes(id)) {
        saved = saved.filter(savedId => savedId !== id);
        iconElement.innerHTML = '<i class="fa-regular fa-heart"></i>';
    } else {
        saved.push(id);
        iconElement.innerHTML = '<i class="fa-solid fa-heart text-accent"></i>';
    }
    localStorage.setItem('savedProperties', JSON.stringify(saved));
    
    // If we are on the saved.html page, we might want to remove the card immediately
    if (window.location.pathname.includes('saved.html')) {
        const card = iconElement.closest('.property-card');
        if (card) {
            card.remove();
            checkEmptySavedState();
        }
    }
}

// --- AI Recommendation Modal Logic ---
document.addEventListener('DOMContentLoaded', () => {
    const aiModal = document.getElementById('ai-modal');
    const btnGetRec = document.getElementById('btn-get-recommendations');
    const closeModal = document.getElementById('close-modal');
    const aiForm = document.getElementById('ai-recommendation-form');

    if (btnGetRec && aiModal) {
        btnGetRec.addEventListener('click', () => {
            aiModal.classList.remove('hidden');
        });
    }

    if (closeModal && aiModal) {
        closeModal.addEventListener('click', () => {
            aiModal.classList.add('hidden');
        });
    }

    if (aiForm) {
        aiForm.addEventListener('submit', (e) => {
            e.preventDefault();
            
            const btnRun = document.getElementById('btn-run-ai');
            const btnText = document.getElementById('ai-btn-text');
            const btnIcon = document.getElementById('ai-loading-icon');

            // Set Loading State
            btnText.textContent = "AI is analyzing the market...";
            btnIcon.classList.remove('hidden');
            btnRun.disabled = true;
            btnRun.style.opacity = '0.8';

            // Simulate AI Processing Time
            setTimeout(() => {
                // Get AI Preferences
                const aiLoc = document.getElementById('ai-loc').value;
                const aiPrice = document.getElementById('ai-price').value;
                const aiType = document.getElementById('ai-type').value;

                // Apply to main filters
                const filterLoc = document.getElementById('filter-location');
                const filterPrice = document.getElementById('filter-price');
                const filterType = document.getElementById('filter-type');
                const filterSort = document.getElementById('filter-sort');

                if (filterLoc) filterLoc.value = aiLoc;
                if (filterPrice) filterPrice.value = aiPrice;
                if (filterType) filterType.value = aiType;
                if (filterSort) filterSort.value = 'recommended'; // Always sort by recommended for AI

                // Close Modal
                aiModal.classList.add('hidden');

                // Reset Button State
                btnText.textContent = "Find My Perfect Match";
                btnIcon.classList.add('hidden');
                btnRun.disabled = false;
                btnRun.style.opacity = '1';

                if (window.location.pathname.includes('listings.html') || window.location.pathname === '/' || window.location.pathname.endsWith('/')) {
                    // Check if we actually have the filters on the page (we only do on listings.html)
                    const filtersForm = document.getElementById('filters-form');
                    if (filtersForm) {
                        currentPage = 1;
                        fetchProperties().then(() => {
                            filtersForm.scrollIntoView({ behavior: 'smooth', block: 'start' });
                            filtersForm.style.transition = 'box-shadow 0.3s ease';
                            filtersForm.style.boxShadow = '0 0 20px rgba(212, 175, 55, 0.4)';
                            setTimeout(() => {
                                filtersForm.style.boxShadow = 'none';
                            }, 2000);
                        });
                    } else {
                        window.location.href = `listings.html?location=${encodeURIComponent(aiLoc)}&price=${encodeURIComponent(aiPrice)}&type=${encodeURIComponent(aiType)}&sort=recommended`;
                    }
                } else {
                    window.location.href = `listings.html?location=${encodeURIComponent(aiLoc)}&price=${encodeURIComponent(aiPrice)}&type=${encodeURIComponent(aiType)}&sort=recommended`;
                }
            }, 1500); // 1.5 seconds loading for effect
        });
    }
});
