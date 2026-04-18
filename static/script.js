document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('plan-form');
    const generateBtn = document.getElementById('generate-btn');
    const btnText = generateBtn.querySelector('span');
    const btnLoader = document.getElementById('btn-loader');
    
    const emptyState = document.getElementById('empty-state');
    const contentWrapper = document.getElementById('content-wrapper');
    const itineraryContainer = document.getElementById('itinerary-container');
    const suggestionDiv = document.getElementById('crowd-suggestion');
    
    let map = null;
    let markersLayer = null;

    // Initialize Flatpickr
    flatpickr("#date-range", {
        mode: "range",
        minDate: "today",
        dateFormat: "Y-m-d",
        altInput: true,
        altFormat: "F j, Y"
    });

    // Fetch and populate cities
    async function loadCities() {
        try {
            const res = await fetch('/api/cities');
            const data = await res.json();
            if (data.cities) {
                const citySelect = document.getElementById('city');
                citySelect.innerHTML = ''; // clear loading state
                data.cities.forEach(c => {
                    const option = document.createElement('option');
                    option.value = c;
                    option.textContent = c;
                    citySelect.appendChild(option);
                });
            }
        } catch (e) {
            console.error('Failed to load cities:', e);
        }
    }
    loadCities();

    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        const dateRange = document.getElementById('date-range').value;
        if (!dateRange || !dateRange.includes(' to ')) {
            alert('Please select a valid date range containing both a Start and End date.');
            return;
        }
        const [start_date, end_date] = dateRange.split(' to ');
        
        // UI Loading state
        btnText.style.display = 'none';
        btnLoader.style.display = 'block';
        generateBtn.disabled = true;
        
        // Collect data
        const city = document.getElementById('city').value;
        const budget = parseInt(document.getElementById('budget').value);
        
        const daily_hours = parseInt(document.getElementById('daily-hours').value);
        const payload = { city, budget, start_date, end_date, interests, daily_hours };
        
        try {
            const response = await fetch('/plan', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(payload)
            });
            
            const data = await response.json();
            
            if (response.ok) {
                renderResults(data);
            } else {
                alert(`Error: ${data.error}`);
            }
        } catch (error) {
            alert('Failed to connect to the server.');
            console.error(error);
        } finally {
            // Restore UI state
            btnText.style.display = 'block';
            btnLoader.style.display = 'none';
            generateBtn.disabled = false;
        }
    });

    function renderResults(data) {
        if (!data.itinerary || Object.keys(data.itinerary).length === 0) {
            alert("No places found for the selected criteria.");
            return;
        }
        
        emptyState.classList.add('hidden');
        contentWrapper.classList.remove('hidden');
        
        // Render Crowd Suggestion
        suggestionDiv.classList.remove('hidden');
        if (data.crowd_suggestion.includes('⚠️')) {
            suggestionDiv.className = 'crowd-suggestion glass-panel warning';
        } else {
            suggestionDiv.className = 'crowd-suggestion glass-panel';
        }
        suggestionDiv.innerHTML = `<strong>Smart Insights:</strong> ${data.crowd_suggestion}`;
        
        renderItineraryCards(data.itinerary);
        
        // Wait for DOM to update so map container has height, then render map
        setTimeout(() => {
            renderMap(data.itinerary);
        }, 100);
    }

    function renderItineraryCards(itinerary) {
        itineraryContainer.innerHTML = '';
        
        for (const [day, places] of Object.entries(itinerary)) {
            const dayCard = document.createElement('div');
            dayCard.className = 'day-card';
            
            let placesHTML = '';
            places.forEach((place, idx) => {
                let distHTML = place.distance_to_prev_km > 0 
                    ? `<div class="meta-tag distance-info">🚗 ${place.distance_to_prev_km} km</div>` 
                    : '';
                    
                let mapsUrl = `https://www.google.com/maps/search/?api=1&query=${place.latitude},${place.longitude}`;
                if (idx > 0) {
                    const prevPlace = places[idx - 1];
                    mapsUrl = `https://www.google.com/maps/dir/?api=1&origin=${prevPlace.latitude},${prevPlace.longitude}&destination=${place.latitude},${place.longitude}`;
                }
                    
                placesHTML += `
                    <div class="place-item">
                        <div class="place-number">${idx + 1}</div>
                        <div class="place-details">
                            <h4>${place.name}</h4>
                            <div class="place-meta">
                                <div class="meta-tag">🏷️ ${capitalize(place.category)}</div>
                                <div class="meta-tag">⏱️ ${place.avg_time_hours} hrs</div>
                                <div class="meta-tag">💰 ₹${place.cost}</div>
                                <div class="meta-tag">⭐ ${place.rating}</div>
                                ${distHTML}
                                <a href="${mapsUrl}" target="_blank" class="meta-tag directions-link">🗺️ Get Directions</a>
                            </div>
                            <div class="place-description">
                                ${place.description || ''}
                            </div>
                        </div>
                    </div>
                `;
            });
            
            dayCard.innerHTML = `
                <h3 class="day-header">
                    <span>📅</span> ${day} 
                    <span style="font-size: 1rem; color: var(--text-secondary); margin-left: auto; font-weight: normal;">
                        ${places.length} places
                    </span>
                </h3>
                <div class="places-list">
                    ${placesHTML}
                </div>
            `;
            
            itineraryContainer.appendChild(dayCard);
        }
    }

    function renderMap(itinerary) {
        if (!map) {
            // Initialize map with a dark theme tile layer
            map = L.map('map');
            L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
                attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors &copy; <a href="https://carto.com/attributions">CARTO</a>',
                subdomains: 'abcd',
                maxZoom: 20
            }).addTo(map);
            markersLayer = L.layerGroup().addTo(map);
        }
        
        markersLayer.clearLayers();
        
        const colors = ['#3b82f6', '#10b981', '#ef4444', '#8b5cf6', '#f59e0b', '#ec4899', '#06b6d4'];
        let allCoords = [];
        let dayIndex = 0;
        
        for (const [day, places] of Object.entries(itinerary)) {
            const color = colors[dayIndex % colors.length];
            const dayCoords = [];
            
            places.forEach((place, idx) => {
                const latLng = [place.latitude, place.longitude];
                dayCoords.push(latLng);
                allCoords.push(latLng);
                
                // Custom Icon
                const markerHtml = `
                    <div style="background-color: ${color}; width: 28px; height: 28px; border-radius: 50%; border: 3px solid white; box-shadow: 0 0 15px rgba(0,0,0,0.6); display: flex; align-items: center; justify-content: center; color: white; font-weight: bold; font-size: 14px; transform: translate(-2px, -2px);">
                        ${idx + 1}
                    </div>
                `;
                const customIcon = L.divIcon({
                    html: markerHtml,
                    className: 'custom-div-icon',
                    iconSize: [28, 28],
                    iconAnchor: [14, 14]
                });
                
                const popupContent = `
                    <div style="min-width: 220px; padding: 5px;">
                        <h4 style="margin:0 0 8px 0; color:${color}; font-size:1.1rem; border-bottom: 1px solid rgba(255,255,255,0.1); padding-bottom: 5px;">
                            ${idx + 1}. ${place.name}
                        </h4>
                        <div style="display:flex; gap: 10px; margin-bottom: 8px; font-size: 0.85rem; color:#aaa;">
                            <span>${capitalize(place.category)}</span>
                            <span>⭐ ${place.rating}</span>
                        </div>
                        <p style="margin:0; font-size:0.9rem; line-height: 1.4; color: #ddd;">
                            ${place.description || ''}
                        </p>
                    </div>
                `;
                
                L.marker(latLng, {icon: customIcon})
                    .bindPopup(popupContent, {
                        maxWidth: 300,
                        className: 'custom-popup'
                    })
                    .addTo(markersLayer);
            });
            
            // Draw Route line
            if (dayCoords.length > 1) {
                L.polyline(dayCoords, {color: color, weight: 4, opacity: 0.8, dashArray: '8, 8'}).addTo(markersLayer);
            }
            
            dayIndex++;
        }
        
        if (allCoords.length > 0) {
            map.fitBounds(L.latLngBounds(allCoords), {padding: [50, 50]});
        }
    }

    function capitalize(str) {
        return str.charAt(0).toUpperCase() + str.slice(1);
    }
});
