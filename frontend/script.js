// DOM Elements
const usernameInput = document.getElementById('username');
const passwordInput = document.getElementById('password');
const loginForm = document.getElementById('login-form');
const loginBtn = document.getElementById('login-btn');
const loginSection = document.getElementById('login-section');
const validatorSection = document.getElementById('validator-section');
const userInfo = document.getElementById('user-info');
const usernameDisplay = document.getElementById('username-display');
const logoutBtn = document.getElementById('logout-btn');
const outputElement = document.getElementById('output');
const statusIndicator = document.getElementById('status-indicator');
const loginMessage = document.getElementById('login-message');

// API Configuration
const API_BASE_URL = 'http://127.0.0.1:5000';
const VALIDATE_URL = `${API_BASE_URL}/validate`;
const LOGIN_URL = `${API_BASE_URL}/login`;
const API_KEY = 'my-secure-api-key';

// State
let authToken = localStorage.getItem('jwt_token');

// Utility Functions
function showMessage(message, type = 'info') {
    loginMessage.textContent = message;
    loginMessage.className = `message ${type}`;
    loginMessage.style.display = 'block';
    setTimeout(() => {
        loginMessage.style.opacity = '1';
    }, 10);
}

function hideMessage() {
    loginMessage.style.opacity = '0';
    setTimeout(() => {
        loginMessage.style.display = 'none';
    }, 300);
}

function showLogin() {
    loginSection.style.display = 'block';
    validatorSection.style.display = 'none';
    userInfo.style.display = 'none';
}

function showValidator() {
    loginSection.style.display = 'none';
    validatorSection.style.display = 'block';
    userInfo.style.display = 'flex';
}

function updateUI() {
    if (authToken) {
        const payload = JSON.parse(atob(authToken.split('.')[1]));
        usernameDisplay.textContent = payload.sub;
        showValidator();
    } else {
        showLogin();
    }
}

// API Functions
async function checkBackendConnection() {
    try {
        const response = await fetch(`${API_BASE_URL}/health`);
        const data = await response.json();
        console.log('Backend status:', data);
        return true;
    } catch (error) {
        console.error('Backend connection check failed:', error);
        showMessage(
            `Cannot connect to the backend server at ${API_BASE_URL}. Make sure it's running.`,
            'error'
        );
        return false;
    }
}

async function handleLogin() {
    const username = usernameInput.value.trim();
    const password = passwordInput.value;
    
    if (!username || !password) {
        showMessage('Please enter both username and password', 'error');
        return;
    }
    
    loginBtn.disabled = true;
    loginBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Connecting...';
    
    try {
        // Test connection first
        const isBackendUp = await checkBackendConnection();
        if (!isBackendUp) {
            throw new Error('Backend server is not responding');
        }
        
        // Proceed with login
        loginBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Logging in...';
        
        const response = await fetch(LOGIN_URL, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-API-Key': API_KEY
            },
            body: JSON.stringify({ username, password })
        });

        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.message || 'Login failed');
        }
        
        if (!data.token) {
            throw new Error('No authentication token received');
        }
        
        // Store token and update UI
        authToken = data.token;
        localStorage.setItem('jwt_token', authToken);
        updateUI();
        showMessage('Login successful!', 'success');
        
    } catch (error) {
        console.error('Login error:', error);
        showMessage(
            error.message || 'Failed to log in. Please try again.',
            'error'
        );
    } finally {
        loginBtn.disabled = false;
        loginBtn.innerHTML = '<i class="fas fa-sign-in-alt"></i> Login';
    }
}

function handleLogout() {
    authToken = null;
    localStorage.removeItem('jwt_token');
    usernameInput.value = '';
    passwordInput.value = '';
    showLogin();
    showMessage('You have been logged out.', 'info');
}

async function validatePayload() {
    const payload = document.getElementById('payload').value.trim();
    const payloadType = document.querySelector('input[name="payload-type"]:checked').value;
    
    if (!payload) {
        showMessage('Please enter a payload to validate', 'error');
        return;
    }
    
    try {
        const response = await fetch(VALIDATE_URL, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${authToken}`,
                'X-API-Key': API_KEY
            },
            body: JSON.stringify({
                payload: payload,
                type: payloadType
            })
        });
        
        const result = await response.json();
        
        if (!response.ok) {
            throw new Error(result.message || 'Validation failed');
        }
        
        outputElement.textContent = JSON.stringify(result, null, 2);
        outputElement.className = 'valid';
        showMessage('Validation successful!', 'success');
        
    } catch (error) {
        console.error('Validation error:', error);
        outputElement.textContent = error.message;
        outputElement.className = 'error';
        showMessage(error.message || 'Validation failed', 'error');
    }
}

// Event Listeners
if (loginForm) {
    loginForm.addEventListener('submit', (e) => {
        e.preventDefault();
        handleLogin();
    });
}

if (logoutBtn) {
    logoutBtn.addEventListener('click', handleLogout);
}

document.addEventListener('DOMContentLoaded', () => {
    // Check backend connection on load
    checkBackendConnection();
    
    // Initialize UI based on auth state
    updateUI();
    
    // Add event listener for validate button
    const validateBtn = document.getElementById('validate-btn');
    if (validateBtn) {
        validateBtn.addEventListener('click', validatePayload);
    }
});