// AI Healthcare Assistant - Main JavaScript
class HealthcareApp {
    constructor() {
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.loadDashboardData();
        this.initializeCharts();
    }

    setupEventListeners() {
        // Auth forms
        const loginForm = document.getElementById('loginForm');
        const registerForm = document.getElementById('registerForm');
        
        if (loginForm) {
            loginForm.addEventListener('submit', this.handleLogin.bind(this));
        }
        
        if (registerForm) {
            registerForm.addEventListener('submit', this.handleRegister.bind(this));
        }

        // Health data forms
        const healthForm = document.getElementById('healthDataForm');
        if (healthForm) {
            healthForm.addEventListener('submit', this.updateHealthData.bind(this));
        }

        // AI Chat
        const chatForm = document.getElementById('chatForm');
        if (chatForm) {
            chatForm.addEventListener('submit', this.sendChatMessage.bind(this));
        }

        // Reminders
        const reminderForm = document.getElementById('reminderForm');
        if (reminderForm) {
            reminderForm.addEventListener('submit', this.addReminder.bind(this));
        }

        // Profile form
        const profileForm = document.getElementById('profileForm');
        if (profileForm) {
            profileForm.addEventListener('submit', this.updateProfile.bind(this));
        }

        // Quick action buttons
        this.setupQuickActions();
    }

    setupQuickActions() {
        // Water intake buttons
        document.querySelectorAll('.water-btn').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const amount = parseFloat(e.target.dataset.amount);
                this.addWaterIntake(amount);
            });
        });

        // Step counter
        const stepInput = document.getElementById('steps');
        if (stepInput) {
            stepInput.addEventListener('change', this.updateSteps.bind(this));
        }
    }

    async handleLogin(e) {
        e.preventDefault();
        const formData = new FormData(e.target);
        const data = {
            username: formData.get('username'),
            password: formData.get('password')
        };

        try {
            const response = await fetch('/login', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(data)
            });

            const result = await response.json();
            
            if (result.success) {
                window.location.href = '/dashboard';
            } else {
                this.showAlert(result.message, 'danger');
            }
        } catch (error) {
            this.showAlert('Login failed. Please try again.', 'danger');
        }
    }

    async handleRegister(e) {
        e.preventDefault();
        const formData = new FormData(e.target);
        const data = {
            username: formData.get('username'),
            email: formData.get('email'),
            password: formData.get('password')
        };

        const confirmPassword = formData.get('confirmPassword');
        if (data.password !== confirmPassword) {
            this.showAlert('Passwords do not match', 'danger');
            return;
        }

        try {
            const response = await fetch('/register', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(data)
            });

            const result = await response.json();
            
            if (result.success) {
                window.location.href = '/dashboard';
            } else {
                this.showAlert(result.message, 'danger');
            }
        } catch (error) {
            this.showAlert('Registration failed. Please try again.', 'danger');
        }
    }

    async updateHealthData(e) {
        e.preventDefault();
        const formData = new FormData(e.target);
        const data = {};
        
        for (let [key, value] of formData.entries()) {
            if (value) {
                data[key] = isNaN(value) ? value : parseFloat(value);
            }
        }

        try {
            const response = await fetch('/api/health-data', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(data)
            });

            const result = await response.json();
            
            if (result.success) {
                this.showAlert('Health data updated successfully!', 'success');
                this.loadDashboardData();
            } else {
                this.showAlert(result.message, 'danger');
            }
        } catch (error) {
            this.showAlert('Failed to update health data', 'danger');
        }
    }

    async sendChatMessage(e) {
        e.preventDefault();
        const messageInput = document.getElementById('chatMessage');
        const message = messageInput.value.trim();
        
        if (!message) return;

        // Add user message to chat
        this.addMessageToChat(message, 'user');
        messageInput.value = '';

        // Show typing indicator
        this.showTypingIndicator();

        try {
            const response = await fetch('/api/ai-chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({ message })
            });

            const result = await response.json();
            this.hideTypingIndicator();
            
            if (result.success) {
                this.addMessageToChat(result.response, 'ai');
            } else {
                this.addMessageToChat(result.message, 'ai');
            }
        } catch (error) {
            this.hideTypingIndicator();
            this.addMessageToChat('Sorry, I\'m having trouble connecting. Please try again.', 'ai');
        }
    }

    addMessageToChat(message, sender) {
        const chatMessages = document.getElementById('chatMessages');
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}`;
        
        messageDiv.innerHTML = `
            <div class="message-content">
                ${message}
            </div>
        `;
        
        chatMessages.appendChild(messageDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    showTypingIndicator() {
        const chatMessages = document.getElementById('chatMessages');
        const typingDiv = document.createElement('div');
        typingDiv.className = 'message ai typing-indicator';
        typingDiv.innerHTML = `
            <div class="message-content">
                <div class="spinner"></div>
            </div>
        `;
        chatMessages.appendChild(typingDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }

    hideTypingIndicator() {
        const typingIndicator = document.querySelector('.typing-indicator');
        if (typingIndicator) {
            typingIndicator.remove();
        }
    }

    async addReminder(e) {
        e.preventDefault();
        const formData = new FormData(e.target);
        const data = {
            title: formData.get('title'),
            description: formData.get('description'),
            type: formData.get('type'),
            time: formData.get('time')
        };

        try {
            const response = await fetch('/api/reminders', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(data)
            });

            const result = await response.json();
            
            if (result.success) {
                this.showAlert('Reminder added successfully!', 'success');
                e.target.reset();
                this.loadReminders();
            } else {
                this.showAlert(result.message, 'danger');
            }
        } catch (error) {
            this.showAlert('Failed to add reminder', 'danger');
        }
    }

    async loadReminders() {
        try {
            const response = await fetch('/api/reminders');
            const result = await response.json();
            
            const remindersList = document.getElementById('remindersList');
            if (remindersList && result.reminders) {
                remindersList.innerHTML = result.reminders.map(reminder => `
                    <div class="reminder-item">
                        <div class="reminder-info">
                            <h4>${reminder.title}</h4>
                            <p>${reminder.description}</p>
                            <small>${reminder.time} - ${reminder.type}</small>
                        </div>
                    </div>
                `).join('');
            }
        } catch (error) {
            console.error('Failed to load reminders:', error);
        }
    }

    async updateProfile(e) {
        e.preventDefault();
        const formData = new FormData(e.target);
        const data = {};
        
        for (let [key, value] of formData.entries()) {
            if (value) {
                data[key] = isNaN(value) ? value : parseFloat(value);
            }
        }

        try {
            const response = await fetch('/api/profile', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(data)
            });

            const result = await response.json();
            
            if (result.success) {
                this.showAlert('Profile updated successfully!', 'success');
            } else {
                this.showAlert(result.message, 'danger');
            }
        } catch (error) {
            this.showAlert('Failed to update profile', 'danger');
        }
    }

    async addWaterIntake(amount) {
        const currentWater = parseFloat(document.getElementById('water_intake')?.value || 0);
        const newAmount = currentWater + amount;
        
        await this.updateHealthData({
            preventDefault: () => {},
            target: {
                elements: {
                    water_intake: { value: newAmount }
                }
            }
        });
        
        // Update the input field
        const waterInput = document.getElementById('water_intake');
        if (waterInput) {
            waterInput.value = newAmount;
        }
    }

    loadDashboardData() {
        // Update progress bars and metrics
        this.updateProgressBars();
        this.updateHealthMetrics();
    }

    updateProgressBars() {
        // Water intake progress
        const waterProgress = document.getElementById('waterProgress');
        const waterIntake = parseFloat(document.getElementById('water_intake')?.value || 0);
        const waterGoal = 2.5; // 2.5 liters daily goal
        
        if (waterProgress) {
            const percentage = Math.min((waterIntake / waterGoal) * 100, 100);
            waterProgress.style.width = `${percentage}%`;
        }

        // Steps progress
        const stepsProgress = document.getElementById('stepsProgress');
        const steps = parseInt(document.getElementById('steps')?.value || 0);
        const stepsGoal = 10000;
        
        if (stepsProgress) {
            const percentage = Math.min((steps / stepsGoal) * 100, 100);
            stepsProgress.style.width = `${percentage}%`;
        }

        // Sleep progress
        const sleepProgress = document.getElementById('sleepProgress');
        const sleepHours = parseFloat(document.getElementById('sleep_hours')?.value || 0);
        const sleepGoal = 8;
        
        if (sleepProgress) {
            const percentage = Math.min((sleepHours / sleepGoal) * 100, 100);
            sleepProgress.style.width = `${percentage}%`;
        }
    }

    updateHealthMetrics() {
        // Update metric cards with current values
        const metrics = [
            { id: 'stepsMetric', inputId: 'steps', suffix: '' },
            { id: 'waterMetric', inputId: 'water_intake', suffix: 'L' },
            { id: 'sleepMetric', inputId: 'sleep_hours', suffix: 'h' },
            { id: 'caloriesMetric', inputId: 'calories_consumed', suffix: 'kcal' }
        ];

        metrics.forEach(metric => {
            const element = document.getElementById(metric.id);
            const input = document.getElementById(metric.inputId);
            
            if (element && input) {
                const value = input.value || 0;
                element.textContent = `${value}${metric.suffix}`;
            }
        });
    }

    initializeCharts() {
        // Initialize Chart.js charts if available
        if (typeof Chart !== 'undefined') {
            this.createWeeklyChart();
            this.createHealthTrendsChart();
        }
    }

    createWeeklyChart() {
        const ctx = document.getElementById('weeklyChart');
        if (!ctx) return;

        new Chart(ctx, {
            type: 'line',
            data: {
                labels: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
                datasets: [{
                    label: 'Steps',
                    data: [8000, 9500, 7200, 10500, 8800, 12000, 9200],
                    borderColor: '#4f46e5',
                    backgroundColor: 'rgba(79, 70, 229, 0.1)',
                    tension: 0.4
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        display: false
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true
                    }
                }
            }
        });
    }

    createHealthTrendsChart() {
        const ctx = document.getElementById('trendsChart');
        if (!ctx) return;

        new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: ['Sleep', 'Exercise', 'Nutrition', 'Hydration'],
                datasets: [{
                    data: [85, 70, 90, 75],
                    backgroundColor: [
                        '#4f46e5',
                        '#06b6d4',
                        '#10b981',
                        '#f59e0b'
                    ]
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        position: 'bottom'
                    }
                }
            }
        });
    }

    showAlert(message, type = 'info') {
        const alertContainer = document.getElementById('alertContainer') || document.body;
        const alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${type}`;
        alertDiv.textContent = message;
        
        alertContainer.insertBefore(alertDiv, alertContainer.firstChild);
        
        // Auto-remove after 5 seconds
        setTimeout(() => {
            alertDiv.remove();
        }, 5000);
    }

    // Utility functions
    formatDate(date) {
        return new Date(date).toLocaleDateString();
    }

    formatTime(time) {
        return new Date(`2000-01-01T${time}`).toLocaleTimeString([], {
            hour: '2-digit',
            minute: '2-digit'
        });
    }
}

// Initialize the app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new HealthcareApp();
});

// Service Worker for offline functionality (optional)
if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => {
        navigator.serviceWorker.register('/static/js/sw.js')
            .then(registration => {
                console.log('SW registered: ', registration);
            })
            .catch(registrationError => {
                console.log('SW registration failed: ', registrationError);
            });
    });
}
