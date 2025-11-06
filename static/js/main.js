// Main JavaScript for video generation interface

// Title mapping based on customer count
const TITLE_MAP = {
    3: "Atelier Initiate",
    5: "Essence Explorer",
    10: "House Tastemaker",
    15: "Perfume Prodigy",
    20: "Essence Leader",
    30: "Signature Creator",
    50: "Brand Alchemist",
    75: "House Curator",
    100: "Legacy Perfumer",
    150: "Master of Accord",
    250: "House Laureate",
    500: "Signature Laureate"
};

document.addEventListener('DOMContentLoaded', function() {
    const videoForm = document.getElementById('videoForm');
    const userSelect = document.getElementById('user_id');
    const manualNameInput = document.getElementById('manual_name');
    const customerInput = document.getElementById('level');
    const titleSelect = document.getElementById('title');
    const promptTextarea = document.getElementById('prompt');
    
    if (videoForm) {
        videoForm.addEventListener('submit', handleVideoGeneration);
    }
    
    // Auto-populate when user is selected
    if (userSelect) {
        userSelect.addEventListener('change', async function() {
            const userId = this.value;
            if (userId) {
                try {
                    const response = await fetch(`/api/users/${userId}`);
                    const user = await response.json();
                    
                    // Auto-populate name
                    if (manualNameInput && user.name) {
                        manualNameInput.value = user.name;
                    }
                    
                    // Auto-populate customer count
                    if (customerInput && user.customers) {
                        customerInput.value = user.customers;
                    }
                    
                    // Auto-select title based on customer count
                    if (titleSelect && user.title) {
                        titleSelect.value = user.title;
                    }
                    
                    // Load prompt for user's customer count
                    if (promptTextarea && user.customers) {
                        try {
                            const promptResponse = await fetch(`/api/prompts/${user.customers}`);
                            const promptData = await promptResponse.json();
                            
                            if (promptData.prompt) {
                                // Replace {name} with user's name, keep {title} as placeholder
                                const loadedPrompt = promptData.prompt.replace(/\{name\}/g, user.name);
                                promptTextarea.value = loadedPrompt;
                            } else {
                                // Fallback: use current prompt and replace {name}
                                const currentPrompt = promptTextarea.value;
                                if (currentPrompt.includes('{name}')) {
                                    promptTextarea.value = currentPrompt.replace(/\{name\}/g, user.name);
                                }
                            }
                        } catch (error) {
                            console.error('Error loading prompt:', error);
                            // Fallback: just replace {name} in current prompt
                            const currentPrompt = promptTextarea.value;
                            if (currentPrompt.includes('{name}')) {
                                promptTextarea.value = currentPrompt.replace(/\{name\}/g, user.name);
                            }
                        }
                    }
                } catch (error) {
                    console.error('Error fetching user data:', error);
                }
            } else {
                // Clear name field when user selection is cleared
                if (manualNameInput) {
                    manualNameInput.value = '';
                }
            }
        });
    }
    
    // Auto-select title based on customer count (manual input)
    if (customerInput && titleSelect) {
        customerInput.addEventListener('input', function() {
            const customerCount = parseInt(this.value);
            if (TITLE_MAP[customerCount]) {
                titleSelect.value = TITLE_MAP[customerCount];
            }
        });
    }
    
    // Auto-refresh jobs every 10 seconds
    setInterval(refreshJobs, 10000);
    
    // Auto-refresh logs every 2 seconds if logs tab is visible
    setInterval(() => {
        const logsTab = document.getElementById('tab-logs');
        if (logsTab && logsTab.style.display !== 'none') {
            refreshLogs();
        }
    }, 2000);
});

async function handleVideoGeneration(e) {
    e.preventDefault();
    
    const form = e.target;
    const formData = new FormData(form);
    const submitButton = form.querySelector('button[type="submit"]');
    const originalText = submitButton.textContent;
    
    // Disable button and show loading
    submitButton.disabled = true;
    submitButton.innerHTML = 'Generating... <span class="loading"></span>';
    
    try {
        const response = await fetch('/api/videos/generate', {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (response.ok) {
            showAlert('Video generation started! Job ID: ' + data.job_id, 'success');
            form.reset();
            // Refresh jobs list
            setTimeout(refreshJobs, 1000);
        } else {
            showAlert('Error: ' + (data.error || 'Failed to generate video'), 'error');
        }
    } catch (error) {
        showAlert('Error: ' + error.message, 'error');
    } finally {
        submitButton.disabled = false;
        submitButton.textContent = originalText;
    }
}

async function refreshJobs() {
    try {
        const response = await fetch('/api/videos/jobs');
        const jobs = await response.json();
        
        const jobsList = document.getElementById('jobsList');
        if (jobsList) {
            jobsList.innerHTML = jobs.map(job => `
                <div class="job-item" data-status="${job.status}">
                    <div class="job-header">
                        <span class="job-user">${job.user_name}</span>
                        <span class="job-status status-${job.status}">${job.status}</span>
                    </div>
                    <div class="job-details">
                        <span>${job.level} customers - ${job.title}</span>
                        <span class="job-time">${formatDate(job.created_at)}</span>
                    </div>
                    ${job.status === 'completed' && job.video_path ? 
                        `<a href="/api/videos/download/${job.id}" class="btn btn-small">Download Video</a>` : 
                        ''}
                </div>
            `).join('');
        }
    } catch (error) {
        console.error('Error refreshing jobs:', error);
    }
}

function showAlert(message, type = 'info') {
    // Remove existing alerts
    const existingAlerts = document.querySelectorAll('.alert');
    existingAlerts.forEach(alert => alert.remove());
    
    // Create new alert
    const alert = document.createElement('div');
    alert.className = `alert alert-${type}`;
    alert.textContent = message;
    
    // Insert at the top of the first card
    const firstCard = document.querySelector('.card');
    if (firstCard) {
        firstCard.insertBefore(alert, firstCard.firstChild);
        
        // Auto-remove after 5 seconds
        setTimeout(() => {
            alert.remove();
        }, 5000);
    }
}

function formatDate(dateString) {
    if (!dateString) return '';
    const date = new Date(dateString);
    return date.toLocaleString();
}

function showAddLevelForm() {
    const childrenCount = prompt('Enter number of children required:');
    if (childrenCount === null) return;
    
    const title = prompt('Enter title for this level:');
    if (title === null) return;
    
    const description = prompt('Enter description (optional):') || '';
    
    fetch('/api/levels', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            children_count: parseInt(childrenCount),
            title: title,
            description: description
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.error) {
            showAlert('Error: ' + data.error, 'error');
        } else {
            showAlert('Level created successfully!', 'success');
            location.reload();
        }
    })
    .catch(error => {
        showAlert('Error: ' + error.message, 'error');
    });
}

