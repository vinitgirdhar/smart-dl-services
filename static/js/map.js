// Map handling for driving license application
document.addEventListener('DOMContentLoaded', function() {
    // Check if map element exists
    const mapElement = document.getElementById('mapid');
    if (!mapElement) return;

    // Initialize map with Delhi center coordinates
    const map = L.map('mapid').setView([28.6139, 77.2090], 10);
    
    // Add OpenStreetMap tiles
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        maxZoom: 19,
        attribution: '© OpenStreetMap contributors'
    }).addTo(map);
    
    // Initialize variables
    let userMarker = null;
    let rtoMarkers = [];
    let selectedRtoId = null;
    
    // Default RTOs
    let rtos = [];
    
    // Fetch RTOs from the server
    fetch('/api/rtos')
        .then(response => response.json())
        .then(data => {
            rtos = data;
            displayRTOs(rtos);
        })
        .catch(error => {
            console.error('Error fetching RTOs:', error);
        });
    
    // Function to display RTOs on the map
    function displayRTOs(rtos) {
        // Clear existing markers
        rtoMarkers.forEach(marker => map.removeLayer(marker));
        rtoMarkers = [];
        
        // Add RTO markers
        rtos.forEach(rto => {
            const marker = L.marker([rto.lat, rto.lon])
                .addTo(map)
                .bindPopup(`
                    <strong>${rto.name}</strong><br>
                    ${rto.address}<br>
                    ${rto.city}, ${rto.state}<br>
                    <button class="btn btn-sm btn-primary select-rto-btn" data-rto-id="${rto.id}">Select This RTO</button>
                `);
            
            marker.on('popupopen', function() {
                document.querySelectorAll('.select-rto-btn').forEach(btn => {
                    btn.addEventListener('click', function() {
                        const rtoId = this.getAttribute('data-rto-id');
                        selectRTO(rtoId);
                    });
                });
            });
            
            rtoMarkers.push(marker);
        });
    }
    
    // Function to select an RTO
    function selectRTO(rtoId) {
        selectedRtoId = rtoId;
        document.getElementById('rto_id').value = rtoId;
        
        // Find the RTO object
        const selectedRto = rtos.find(rto => rto.id.toString() === rtoId.toString());
        
        if (selectedRto) {
            // Update the selected RTO display
            document.getElementById('selected_rto').classList.remove('d-none');
            document.getElementById('rto_name').textContent = selectedRto.name;
            
            // Highlight the selected RTO marker
            rtoMarkers.forEach(marker => {
                marker.closePopup();
                marker.setIcon(L.icon({
                    iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-blue.png',
                    iconSize: [25, 41],
                    iconAnchor: [12, 41],
                    popupAnchor: [1, -34]
                }));
            });
            
            // Find the marker for the selected RTO and highlight it
            const index = rtos.findIndex(rto => rto.id.toString() === rtoId.toString());
            if (index !== -1 && rtoMarkers[index]) {
                rtoMarkers[index].setIcon(L.icon({
                    iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-red.png',
                    iconSize: [25, 41],
                    iconAnchor: [12, 41],
                    popupAnchor: [1, -34]
                }));
            }
        }
    }
    
    // Event listener for the search button
    document.getElementById('search_rto').addEventListener('click', function() {
        const pincode = document.getElementById('user_pincode').value.trim();
        
        if (!pincode) {
            alert('Please enter your PIN code');
            return;
        }
        
        // Show loading state
        this.innerHTML = '<span class="spinner-border spinner-border-sm" role="status" aria-hidden="true"></span> Searching...';
        this.disabled = true;
        
        // Geocode the pincode
        fetch(`/api/geocode?pincode=${pincode}`)
            .then(response => response.json())
            .then(data => {
                // Reset button
                document.getElementById('search_rto').innerHTML = 'Find Nearest RTOs';
                document.getElementById('search_rto').disabled = false;
                
                if (data.error) {
                    alert(data.error);
                    return;
                }
                
                // Update the map view to the geocoded location
                map.setView([data.lat, data.lon], 12);
                
                // Add a marker for the user's location
                if (userMarker) {
                    map.removeLayer(userMarker);
                }
                
                userMarker = L.marker([data.lat, data.lon], {
                    icon: L.icon({
                        iconUrl: 'https://raw.githubusercontent.com/pointhi/leaflet-color-markers/master/img/marker-icon-green.png',
                        iconSize: [25, 41],
                        iconAnchor: [12, 41],
                        popupAnchor: [1, -34]
                    })
                }).addTo(map)
                .bindPopup(`Your Location: ${data.display_name}`).openPopup();
                
                // Find and display the nearest RTOs
                findNearestRTOs(data.lat, data.lon);
            })
            .catch(error => {
                // Reset button
                document.getElementById('search_rto').innerHTML = 'Find Nearest RTOs';
                document.getElementById('search_rto').disabled = false;
                
                console.error('Error:', error);
                alert('Failed to geocode the PIN code. Please try again.');
            });
    });
    
    // Function to find nearest RTOs
    function findNearestRTOs(userLat, userLon) {
        // Calculate distance to each RTO
        rtos.forEach(rto => {
            rto.distance = calculateDistance(userLat, userLon, rto.lat, rto.lon);
        });
        
        // Sort RTOs by distance
        rtos.sort((a, b) => a.distance - b.distance);
        
        // Display all RTOs, sorted by distance
        displayRTOs(rtos);
        
        // Open popup for the nearest RTO
        if (rtos.length > 0) {
            const nearestIndex = 0;
            rtoMarkers[nearestIndex].openPopup();
        }
    }
    
    // Function to calculate distance between two coordinates (Haversine formula)
    function calculateDistance(lat1, lon1, lat2, lon2) {
        const R = 6371; // Earth's radius in km
        const dLat = (lat2 - lat1) * Math.PI / 180;
        const dLon = (lon2 - lon1) * Math.PI / 180;
        const a = 
            Math.sin(dLat/2) * Math.sin(dLat/2) +
            Math.cos(lat1 * Math.PI / 180) * Math.cos(lat2 * Math.PI / 180) * 
            Math.sin(dLon/2) * Math.sin(dLon/2);
        const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1-a));
        const distance = R * c; // Distance in km
        return distance;
    }
});
