// API Configuration
const API_BASE = 'http://localhost:8000/api/v1/auth';

// App State
const app = {
    currentView: 'auth-choice',
    authMode: null, // 'signup' or 'login'
    signupStep: 1,
    loginStep: 1,
    signupData: {},
    loginData: {},
    sessionToken: null,
    pendriveMonitorInterval: null, // For monitoring pendrive connection
    
    async init() {
        this.render();
        this.attachEventListeners();
    },
    
    render() {
        const container = document.getElementById('auth-container');
        
        if (this.currentView === 'auth-choice') {
            container.innerHTML = this.renderAuthChoice();
        } else if (this.authMode === 'signup') {
            container.innerHTML = this.renderSignup();
        } else if (this.authMode === 'login') {
            container.innerHTML = this.renderLogin();
        }
        
        this.attachEventListeners();
        
        // Auto-trigger Bluetooth verification when entering step 2
        if (this.authMode === 'login' && this.loginStep === 2) {
            setTimeout(() => {
                this.autoVerifyBluetooth();
            }, 500);
        }
    },
    
    renderAuthChoice() {
        return `
            <div class="space-y-4">
                <button class="btn-choice w-full" data-action="signup">
                    <div class="flex items-center justify-between p-4 bg-gradient-to-r from-blue-50 to-blue-100 rounded-lg hover:shadow-lg transition-all">
                        <div class="text-left">
                            <h3 class="font-bold text-gray-900">Create Account</h3>
                            <p class="text-sm text-gray-600">New to Secure Auth?</p>
                        </div>
                        <svg class="w-6 h-6 text-blue-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 6v6m0 0v6m0-6h6m-6 0H6"></path>
                        </svg>
                    </div>
                </button>
                
                <button class="btn-choice w-full" data-action="login">
                    <div class="flex items-center justify-between p-4 bg-gradient-to-r from-purple-50 to-purple-100 rounded-lg hover:shadow-lg transition-all">
                        <div class="text-left">
                            <h3 class="font-bold text-gray-900">Sign In</h3>
                            <p class="text-sm text-gray-600">Already have an account?</p>
                        </div>
                        <svg class="w-6 h-6 text-purple-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M11 16l-4-4m0 0l4-4m-4 4h14m-5 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h7a3 3 0 013 3v1"></path>
                        </svg>
                    </div>
                </button>
            </div>
        `;
    },
    
    renderSignup() {
        let content = '';
        
        // Step Indicator
        content += `
            <div class="step-indicator mb-8">
                <div class="step ${this.signupStep >= 1 ? 'active' : ''} ${this.signupStep > 1 ? 'completed' : ''}">
                    <div class="step-number">${this.signupStep > 1 ? '✓' : '1'}</div>
                    <div class="step-title">Account</div>
                </div>
                <div class="step ${this.signupStep >= 2 ? 'active' : ''} ${this.signupStep > 2 ? 'completed' : ''}">
                    <div class="step-number">${this.signupStep > 2 ? '✓' : '2'}</div>
                    <div class="step-title">Pendrive</div>
                </div>
                <div class="step ${this.signupStep >= 3 ? 'active' : ''} ${this.signupStep > 3 ? 'completed' : ''}">
                    <div class="step-number">${this.signupStep > 3 ? '✓' : '3'}</div>
                    <div class="step-title">Bluetooth</div>
                </div>
                <div class="step ${this.signupStep >= 4 ? 'active' : ''} ${this.signupStep > 4 ? 'completed' : ''}">
                    <div class="step-number">${this.signupStep > 4 ? '✓' : '4'}</div>
                    <div class="step-title">Face</div>
                </div>
            </div>
        `;
        
        // Step Content
        if (this.signupStep === 1) {
            content += `
                <div class="space-y-4">
                    <h2 class="text-2xl font-bold text-gray-900">Create Account</h2>
                    <p class="text-gray-600 text-sm">Set up your secure authentication</p>
                    
                    <div id="message-container"></div>
                    
                    <form id="signup-form" class="space-y-3">
                        <input type="text" id="full_name" placeholder="Full Name" class="input-field" required>
                        <input type="email" id="email" placeholder="Email Address" class="input-field" required>
                        <input type="text" id="username" placeholder="Username" class="input-field" required>
                        <button type="submit" class="btn-primary w-full">Continue to Pendrive Setup</button>
                    </form>
                    
                    <button class="btn-back w-full py-2 px-4 text-gray-700 bg-gray-100 hover:bg-gray-200 rounded-lg transition-all">
                        ← Back
                    </button>
                </div>
            `;
        } else if (this.signupStep === 2) {
            content += `
                <div class="space-y-4">
                    <h2 class="text-2xl font-bold text-gray-900">Pendrive Setup</h2>
                    <p class="text-gray-600 text-sm">Register your USB security key</p>
                    
                    <div id="message-container"></div>
                    
                    <div class="bg-blue-50 border border-blue-200 rounded-lg p-4 text-sm">
                        <div class="flex gap-3">
                            <svg class="w-5 h-5 text-blue-600 flex-shrink-0 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
                                <path fill-rule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-7 4a1 1 0 11-2 0 1 1 0 012 0zm-1-9a1 1 0 00-1 1v4a1 1 0 102 0V6a1 1 0 00-1-1z" clip-rule="evenodd"></path>
                            </svg>
                            <div class="text-blue-800">
                                <p class="font-semibold mb-2">Insert your USB pendrive and enter its mount path:</p>
                                <ul class="list-disc list-inside space-y-1 text-xs">
                                    <li><code class="bg-blue-100 px-2 py-1 rounded">/media/username/USBNAME</code> (Linux)</li>
                                    <li><code class="bg-blue-100 px-2 py-1 rounded">/mnt/usb</code> or <code class="bg-blue-100 px-2 py-1 rounded">/mnt/usb0</code></li>
                                    <li><code class="bg-blue-100 px-2 py-1 rounded">/run/media/username/USBNAME</code></li>
                                    <li><code class="bg-blue-100 px-2 py-1 rounded">D:/</code> or <code class="bg-blue-100 px-2 py-1 rounded">E:/</code> (Windows)</li>
                                </ul>
                                <p class="mt-2 text-xs">Leave empty to auto-detect connected USB drives.</p>
                            </div>
                        </div>
                    </div>
                    
                    <form id="pendrive-form" class="space-y-3">
                        <input type="text" id="usb_path" placeholder="/media/username/MyUSB (or leave empty for auto-detect)" class="input-field">
                        <button type="submit" class="btn-primary w-full">Register Pendrive</button>
                    </form>
                    
                    <button class="btn-back w-full py-2 px-4 text-gray-700 bg-gray-100 hover:bg-gray-200 rounded-lg transition-all">
                        ← Back
                    </button>
                </div>
            `;
        } else if (this.signupStep === 3) {
            content += `
                <div class="space-y-4">
                    <h2 class="text-2xl font-bold text-gray-900">Bluetooth Device</h2>
                    <p class="text-gray-600 text-sm">Register a Bluetooth security device</p>
                    
                    <div id="message-container"></div>
                    
                    <div class="bg-purple-50 border border-purple-200 rounded-lg p-4">
                        <div class="flex gap-3">
                            <svg class="w-5 h-5 text-purple-600 flex-shrink-0 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
                                <path d="M11 3a1 1 0 10-2 0v1a1 1 0 102 0V3zM15.657 5.757a1 1 0 00-1.414-1.414l-.707.707a1 1 0 001.414 1.414l.707-.707zM18 10a1 1 0 01-1 1h-1a1 1 0 110-2h1a1 1 0 011 1zM15.657 14.243a1 1 0 001.414-1.414l-.707-.707a1 1 0 00-1.414 1.414l.707.707zM11 17a1 1 0 102 0v-1a1 1 0 10-2 0v1zM5.757 15.657a1 1 0 00-1.414-1.414l-.707.707a1 1 0 001.414 1.414l.707-.707zM2 10a1 1 0 011 1v1a1 1 0 11-2 0v-1a1 1 0 011-1zM5.757 5.757a1 1 0 000-1.414L5.05 3.636a1 1 0 00-1.414 1.414l.707.707z"></path>
                            </svg>
                            <div class="text-sm text-purple-800">
                                Ensure your Bluetooth device is nearby and powered on.
                            </div>
                        </div>
                    </div>
                    
                    <form id="bluetooth-form" class="space-y-3">
                        <input type="text" id="device_name" placeholder="Device Name" class="input-field" value="My Bluetooth Token" required>
                        <input type="text" id="device_mac" placeholder="MAC Address (AA:BB:CC:DD:EE:FF)" class="input-field" pattern="^([0-9A-Fa-f]{2}[:-]){5}([0-9A-Fa-f]{2})$" required>
                        <button type="submit" class="btn-primary w-full">Register Bluetooth Device</button>
                    </form>
                    
                    <button class="btn-back w-full py-2 px-4 text-gray-700 bg-gray-100 hover:bg-gray-200 rounded-lg transition-all">
                        ← Back
                    </button>
                </div>
            `;
        } else if (this.signupStep === 4) {
            content += `
                <div class="space-y-4">
                    <h2 class="text-2xl font-bold text-gray-900">Facial Recognition</h2>
                    <p class="text-gray-600 text-sm">Capture your biometric data for security</p>
                    
                    <div id="message-container"></div>
                    
                    <div class="bg-green-50 border border-green-200 rounded-lg p-4">
                        <div class="flex gap-3">
                            <svg class="w-5 h-5 text-green-600 flex-shrink-0 mt-0.5" fill="currentColor" viewBox="0 0 20 20">
                                <path d="M2 11a1 1 0 011-1h2a1 1 0 011 1v5a1 1 0 01-1 1H3a1 1 0 01-1-1v-5zM8 7a1 1 0 011-1h2a1 1 0 011 1v9a1 1 0 01-1 1H9a1 1 0 01-1-1V7zM14 4a1 1 0 011-1h2a1 1 0 011 1v12a1 1 0 01-1 1h-2a1 1 0 01-1-1V4z"></path>
                            </svg>
                            <div class="text-sm text-green-800">
                                <p class="font-semibold mb-2">Liveness Detection Tips:</p>
                                <ul class="list-disc list-inside text-xs space-y-1">
                                    <li>Good lighting (natural light preferred)</li>
                                    <li>Face centered & clearly visible</li> 
                                    <li>Make natural movements (blink, smile)</li>
                                    <li>Hold still for capture</li>
                                </ul>
                            </div>
                        </div>
                    </div>
                    
                    <form id="facial-form" class="space-y-3">
                        <div class="relative bg-gray-900 rounded-lg overflow-hidden h-64 flex items-center justify-center border-2 border-gray-700">
                            <video id="camera-preview" class="w-full h-full object-cover" style="display:none;" playsinline autoplay></video>
                            <canvas id="face-capture-canvas" style="display:none;"></canvas>
                            <div id="camera-placeholder" class="text-center">
                                <svg class="w-16 h-16 text-gray-500 mx-auto mb-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 9a2 2 0 012-2h.93a2 2 0 001.664-.89l.812-1.22A2 2 0 0110.07 4h3.86a2 2 0 011.664.89l.812 1.22A2 2 0 0118.07 7H19a2 2 0 012 2v9a2 2 0 01-2 2H5a2 2 0 01-2-2V9z"></path>
                                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 13a3 3 0 11-6 0 3 3 0 016 0z"></path>
                                </svg>
                                <p class="text-gray-400 text-sm">Camera will appear here</p>
                            </div>
                            <div id="capture-countdown" style="display:none;" class="absolute inset-0 flex items-center justify-center bg-black bg-opacity-75">
                                <div class="text-center">
                                    <p class="text-white text-lg font-semibold mb-4">Hold still...</p>
                                    <div class="text-4xl font-bold text-green-400">3</div>
                                </div>
                            </div>
                        </div>
                        <button type="button" id="capture-btn" class="btn-primary w-full">Start Camera</button>
                        <button type="button" id="capture-photo-btn" class="btn-primary w-full bg-blue-600 hover:bg-blue-700" style="display:none;">📸 Capture & Analyze Face</button>
                        <button type="submit" class="btn-primary w-full bg-green-600 hover:bg-green-700">Complete Setup</button>
                    </form>
                    
                    <button class="btn-back w-full py-2 px-4 text-gray-700 bg-gray-100 hover:bg-gray-200 rounded-lg transition-all">
                        ← Back
                    </button>
                </div>
            `;
        }
        
        return content;
    },
    
    renderLogin() {
        let content = '';
        
        // Step Indicator
        content += `
            <div class="step-indicator mb-8">
                <div class="step ${this.loginStep >= 1 ? 'active' : ''} ${this.loginStep > 1 ? 'completed' : ''}">
                    <div class="step-number">${this.loginStep > 1 ? '✓' : '1'}</div>
                    <div class="step-title">Pendrive</div>
                </div>
                <div class="step ${this.loginStep >= 2 ? 'active' : ''} ${this.loginStep > 2 ? 'completed' : ''}">
                    <div class="step-number">${this.loginStep > 2 ? '✓' : '2'}</div>
                    <div class="step-title">Device</div>
                </div>
                <div class="step ${this.loginStep >= 3 ? 'active' : ''} ${this.loginStep > 3 ? 'completed' : ''}">
                    <div class="step-number">${this.loginStep > 3 ? '✓' : '3'}</div>
                    <div class="step-title">Face</div>
                </div>
            </div>
        `;
        
        // Step Content
        if (this.loginStep === 1) {
            content += `
                <div class="space-y-4">
                    <h2 class="text-2xl font-bold text-gray-900">Verify USB Pendrive</h2>
                    <p class="text-gray-600 text-sm">Step 1 of 3 - Insert your registered USB pendrive</p>
                    
                    <div id="message-container"></div>
                    
                    <div class="bg-blue-50 border border-blue-200 rounded-lg p-3 text-sm text-blue-800 mb-4">
                        <strong>First factor authentication:</strong> Your USB pendrive contains the encryption key required for login.
                    </div>
                    
                    <form id="login-form" class="space-y-3">
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-1">Username</label>
                            <input type="text" id="login_username" placeholder="Your username" class="input-field" required>
                        </div>
                        
                        <div>
                            <label class="block text-sm font-medium text-gray-700 mb-1">USB Mount Path (Optional)</label>
                            <input type="text" id="login_usb_path" placeholder="e.g., /media/username/USBNAME or /mnt/usb" class="input-field">
                            <p class="text-xs text-gray-500 mt-1">Leave empty for auto-detection</p>
                        </div>
                        
                        <button type="submit" class="btn-primary w-full">Verify Pendrive</button>
                    </form>
                    
                    <button class="btn-back w-full py-2 px-4 text-gray-700 bg-gray-100 hover:bg-gray-200 rounded-lg transition-all">
                        ← Back
                    </button>
                </div>
            `;
        } else if (this.loginStep === 2) {
            content += `
                <div class="space-y-4">
                    <h2 class="text-2xl font-bold text-gray-900">Verify Bluetooth Device</h2>
                    <p class="text-gray-600 text-sm">Step 2 of 3 - Checking your registered Bluetooth device</p>
                    
                    <div id="message-container"></div>
                    
                    <div class="bg-blue-50 border border-blue-200 rounded-lg p-3 text-sm text-blue-800 mb-4">
                        <strong>Second factor authentication:</strong> Your Bluetooth device verifies you have access to the registered hardware token.
                    </div>
                    
                    <div id="bluetooth-status-container" class="space-y-3">
                        <div class="w-full p-4 bg-gray-50 border-2 border-gray-200 rounded-lg text-center animate-pulse">
                            <div class="flex items-center justify-center gap-3">
                                <svg class="w-6 h-6 text-blue-600 animate-spin" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15"></path>
                                </svg>
                                <div>
                                    <div class="font-bold text-gray-900">Checking Bluetooth connection...</div>
                                    <div class="text-sm text-gray-600">Please wait while we verify your device</div>
                                </div>
                            </div>
                        </div>
                    </div>
                    
                    <button class="btn-back w-full py-2 px-4 text-gray-700 bg-gray-100 hover:bg-gray-200 rounded-lg transition-all">
                        ← Back
                    </button>
                </div>
            `;
        } else if (this.loginStep === 3) {
            content += `
                <div class="space-y-4">
                    <h2 class="text-2xl font-bold text-gray-900">Verify Face</h2>
                    <p class="text-gray-600 text-sm">Step 3 of 3 - Complete facial biometric verification</p>
                    
                    <div id="message-container"></div>
                    
                    <div class="bg-blue-50 border border-blue-200 rounded-lg p-3 text-sm text-blue-800 mb-4">
                        <strong>Third factor authentication:</strong> Your unique facial biometrics complete the authentication.
                    </div>
                    
                    <form id="face-form" class="space-y-3">
                        <div class="relative bg-gray-900 rounded-lg overflow-hidden h-64 flex items-center justify-center border-2 border-gray-700">
                            <video id="login-camera" class="w-full h-full object-cover" style="display:none;" playsinline autoplay></video>
                            <canvas id="login-face-capture-canvas" style="display:none;"></canvas>
                            <div id="login-camera-placeholder" class="text-center">
                                <svg class="w-16 h-16 text-gray-500 mx-auto mb-2" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3 9a2 2 0 012-2h.93a2 2 0 001.664-.89l.812-1.22A2 2 0 0110.07 4h3.86a2 2 0 011.664.89l.812 1.22A2 2 0 0118.07 7H19a2 2 0 012 2v9a2 2 0 01-2 2H5a2 2 0 01-2-2V9z"></path>
                                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 13a3 3 0 11-6 0 3 3 0 016 0z"></path>
                                </svg>
                                <p class="text-gray-400 text-sm">Camera will appear here</p>
                            </div>
                            <div id="login-capture-countdown" style="display:none;" class="absolute inset-0 flex items-center justify-center bg-black bg-opacity-75">
                                <div class="text-center">
                                    <p class="text-white text-lg font-semibold mb-4">Hold still...</p>
                                    <div class="text-4xl font-bold text-green-400">3</div>
                                </div>
                            </div>
                        </div>
                        <button type="button" id="login-capture-btn" class="btn-primary w-full">Start Camera & Verify Face</button>
                        <button type="submit" class="btn-primary w-full bg-green-600 hover:bg-green-700">Complete Sign In</button>
                    </form>
                    
                    <button class="btn-back w-full py-2 px-4 text-gray-700 bg-gray-100 hover:bg-gray-200 rounded-lg transition-all">
                        ← Back
                    </button>
                </div>
            `;
        }
        
        return content;
    },
    
    attachEventListeners() {
        // Auth Choice Buttons
        document.querySelectorAll('.btn-choice').forEach(btn => {
            btn.addEventListener('click', (e) => {
                const action = e.currentTarget.dataset.action;
                this.authMode = action;
                this.currentView = 'auth';
                this.signupStep = 1;
                this.loginStep = 1;
                this.render();
            });
        });
        
        // Back Buttons
        document.querySelectorAll('.btn-back').forEach(btn => {
            btn.addEventListener('click', () => {
                if (this.authMode === 'signup') {
                    if (this.signupStep > 1) {
                        this.signupStep--;
                    } else {
                        this.authMode = null;
                        this.currentView = 'auth-choice';
                    }
                } else if (this.authMode === 'login') {
                    if (this.loginStep > 1) {
                        this.loginStep--;
                    } else {
                        this.authMode = null;
                        this.currentView = 'auth-choice';
                    }
                }
                this.render();
            });
        });
        
        // Signup Form
        const signupForm = document.getElementById('signup-form');
        if (signupForm) {
            signupForm.addEventListener('submit', (e) => {
                e.preventDefault();
                this.handleSignupStep1();
            });
        }
        
        // Pendrive Form
        const pendriveForm = document.getElementById('pendrive-form');
        if (pendriveForm) {
            pendriveForm.addEventListener('submit', (e) => {
                e.preventDefault();
                this.handleSignupStep2();
            });
        }
        
        // Bluetooth Form
        const bluetoothForm = document.getElementById('bluetooth-form');
        if (bluetoothForm) {
            bluetoothForm.addEventListener('submit', (e) => {
                e.preventDefault();
                this.handleSignupStep3();
            });
        }
        
        // Facial Form
        const facialForm = document.getElementById('facial-form');
        if (facialForm) {
            const captureBtn = document.getElementById('capture-btn');
            if (captureBtn) {
                captureBtn.addEventListener('click', (e) => {
                    e.preventDefault();
                    this.startFacialCapture();
                });
            }
            const photoBtn = document.getElementById('capture-photo-btn');
            if (photoBtn) {
                photoBtn.addEventListener('click', (e) => {
                    e.preventDefault();
                    this.captureFacePhoto();
                });
            }
            facialForm.addEventListener('submit', (e) => {
                e.preventDefault();
                this.handleSignupStep4();
            });
        }
        
        // Login Form
        const loginForm = document.getElementById('login-form');
        if (loginForm) {
            loginForm.addEventListener('submit', (e) => {
                e.preventDefault();
                this.handleLoginStep1();
            });
        }
        
        // Face Login
        const faceForm = document.getElementById('face-form');
        if (faceForm) {
            const loginCaptureBtn = document.getElementById('login-capture-btn');
            if (loginCaptureBtn) {
                loginCaptureBtn.addEventListener('click', (e) => {
                    e.preventDefault();
                    // Check if camera is already started
                    const video = document.getElementById('login-camera');
                    if (video && video.srcObject) {
                        // Camera is running, capture the photo
                        this.captureLoginFacePhoto();
                    } else {
                        // Camera not started, start it
                        this.startLoginFacialCapture();
                    }
                });
            }
            faceForm.addEventListener('submit', (e) => {
                e.preventDefault();
                this.handleLoginStep3();
            });
        }
    },
    
    showMessage(container, message, type = 'info') {
        const messageDiv = container || document.getElementById('message-container');
        if (!messageDiv) return;
        
        // Safely convert message to string
        let messageText = message;
        if (message instanceof Error) {
            messageText = message.message || String(message);
        } else if (typeof message === 'object') {
            messageText = message.detail || message.message || JSON.stringify(message);
        } else {
            messageText = String(message);
        }
        
        const alertClass = `alert alert-${type}`;
        const icon = {
            success: '✓',
            error: '✕',
            info: 'ℹ'
        }[type];
        
        messageDiv.innerHTML = `<div class="${alertClass}"><span>${icon}</span><span>${messageText}</span></div>`;
    },
    
    async handleSignupStep1() {
        const full_name = document.getElementById('full_name').value;
        const email = document.getElementById('email').value;
        const username = document.getElementById('username').value;
        
        try {
            const response = await fetch(`${API_BASE}/signup/step1`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ full_name, email, username })
            });
            
            const data = await response.json();
            
            if (response.ok) {
                this.signupData.user_id = data.user_id;
                this.signupData.username = username;
                this.signupStep = 2;
                this.render();
            } else {
                this.showMessage(null, data.detail || 'Error creating account', 'error');
            }
        } catch (error) {
            this.showMessage(null, 'Network error: ' + error.message, 'error');
        }
    },
    
    async handleSignupStep2() {
        const usb_path = document.getElementById('usb_path').value.trim();
        
        try {
            const response = await fetch(`${API_BASE}/signup/step2-pendrive`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    user_id: this.signupData.user_id,
                    usb_path: usb_path || null  // Send null to trigger auto-detection
                })
            });
            
            const data = await response.json();
            
            if (response.ok) {
                this.signupStep = 3;
                this.render();
            } else {
                this.showMessage(null, data.detail || 'Error registering pendrive', 'error');
            }
        } catch (error) {
            this.showMessage(null, 'Network error: ' + error.message, 'error');
        }
    },
    
    async handleSignupStep3() {
        const device_name = document.getElementById('device_name').value;
        const device_mac = document.getElementById('device_mac').value;
        
        try {
            const response = await fetch(`${API_BASE}/signup/step3-bluetooth`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    user_id: this.signupData.user_id,
                    device_address: device_mac,
                    device_name: device_name
                })
            });
            
            const data = await response.json();
            
            if (response.ok) {
                this.signupStep = 4;
                this.render();
            } else {
                this.showMessage(null, data.detail || 'Error registering device', 'error');
            }
        } catch (error) {
            this.showMessage(null, 'Network error: ' + error.message, 'error');
        }
    },
    
    startFacialCapture() {
        const video = document.getElementById('camera-preview');
        const placeholder = document.getElementById('camera-placeholder');
        const captureBtn = document.getElementById('capture-btn');
        const photoBtn = document.getElementById('capture-photo-btn');
        
        // Safety check - ensure elements exist
        if (!video || !placeholder) {
            this.showMessage(null, 'Error: Camera elements not found. Please refresh the page.', 'error');
            return;
        }
        
        navigator.mediaDevices.getUserMedia({ 
            video: { 
                width: { ideal: 640 },
                height: { ideal: 480 },
                facingMode: 'user'
            } 
        })
            .then(stream => {
                video.srcObject = stream;
                video.style.display = 'block';
                placeholder.style.display = 'none';
                captureBtn.style.display = 'none';
                photoBtn.style.display = 'block';
                this.showMessage(null, '✓ Camera started. Position your face clearly and tap capture.', 'success');
            })
            .catch(error => {
                let errorMsg = 'Camera error: ' + error.message;
                if (error.name === 'NotAllowedError') {
                    errorMsg = 'Camera permission denied. Please allow camera access.';
                } else if (error.name === 'NotFoundError') {
                    errorMsg = 'No camera found. Please check your device.';
                }
                this.showMessage(null, errorMsg, 'error');
            });
    },
    
    captureFacePhoto() {
        const video = document.getElementById('camera-preview');
        const canvas = document.getElementById('face-capture-canvas');
        const countdown = document.getElementById('capture-countdown');
        
        if (!canvas || !video) return;
        
        const ctx = canvas.getContext('2d');
        canvas.width = video.videoWidth;
        canvas.height = video.videoHeight;
        
        // Show countdown
        countdown.style.display = 'flex';
        let count = 3;
        
        const countdownInterval = setInterval(() => {
            const countdownNum = countdown.querySelector('.text-4xl');
            if (countdownNum) {
                countdownNum.textContent = count;
            }
            count--;
            
            if (count < 0) {
                clearInterval(countdownInterval);
                // Capture the frame
                ctx.drawImage(video, 0, 0);
                countdown.style.display = 'none';
                
                // Convert to base64 for transmission
                const imageData = canvas.toDataURL('image/jpeg', 0.8);
                this.signupData.faceData = imageData;
                
                this.showMessage(null, '✓ Face captured successfully! Click Complete Setup to finish.', 'success');
                
                // Update button hints
                const photoBtn = document.getElementById('capture-photo-btn');
                if (photoBtn) {
                    photoBtn.textContent = '✓ Face Captured';
                    photoBtn.disabled = true;
                    photoBtn.classList.add('opacity-50');
                }
            }
        }, 1000);
    },
    
    async handleSignupStep4() {
        const form = document.getElementById('facial-form');
        
        try {
            if (!this.signupData.faceData) {
                this.showMessage(null, 'Please capture your face first', 'error');
                return;
            }
            
            // Create FormData for file upload
            const formData = new FormData();
            formData.append('user_id', this.signupData.user_id);
            
            // Convert base64 to blob
            const byteString = atob(this.signupData.faceData.split(',')[1]);
            const mimeString = 'image/jpeg';
            const ab = new ArrayBuffer(byteString.length);
            const ia = new Uint8Array(ab);
            for (let i = 0; i < byteString.length; i++) {
                ia[i] = byteString.charCodeAt(i);
            }
            const blob = new Blob([ab], { type: mimeString });
            formData.append('image', blob, 'face.jpg');
            
            const response = await fetch(`${API_BASE}/signup/step4-facial?user_id=${this.signupData.user_id}`, {
                method: 'POST',
                body: formData
                // Don't set Content-Type header, browser will set it with boundary
            });
            
            const data = await response.json();
            
            if (response.ok) {
                this.showSuccess('✓ Account setup complete! You are now registered.');
            } else {
                this.showMessage(null, data.detail || 'Error capturing facial data', 'error');
            }
        } catch (error) {
            this.showMessage(null, 'Error: ' + error.message, 'error');
        }
    },
    
    async handleLoginStep1() {
        const username = document.getElementById('login_username').value;
        const usbPath = document.getElementById('login_usb_path').value || null;
        
        try {
            if (!username) {
                this.showMessage(null, 'Please enter your username', 'error');
                return;
            }
            
            this.showMessage(null, 'Verifying pendrive...', 'info');
            
            const response = await fetch(`${API_BASE}/login/step1-pendrive`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    username: username,
                    usb_path: usbPath
                })
            });
            
            const result = await response.json();
            
            if (result.success) {
                this.sessionToken = result.session_token;
                this.loginData.username = username;
                this.loginData.sessionToken = result.session_token;
                
                // Start pendrive monitoring
                this.startPendriveMonitoring();
                
                this.loginStep = 2;
                this.render();
                this.showMessage(null, '✓ Pendrive verified. Now verify your Bluetooth device.', 'success');
            } else {
                this.showMessage(null, result.message || 'Pendrive verification failed', 'error');
            }
        } catch (error) {
            this.showMessage(null, 'Error: ' + error.message, 'error');
        }
    },
    
    async autoVerifyBluetooth() {
        try {
            const response = await fetch(`${API_BASE}/login/step2-bluetooth`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    session_token: this.loginData.sessionToken
                })
            });
            
            const result = await response.json();
            
            if (result.success && result.device_found) {
                // Device is connected - auto-proceed to facial verification
                this.loginData.sessionToken = result.session_token;
                this.showMessage(null, '✓ ' + result.message + ' Proceeding to facial verification...', 'success');
                
                setTimeout(() => {
                    this.loginStep = 3;
                    this.render();
                }, 1500);
                
            } else if (!result.success && result.device_not_found) {
                // Device not connected - show retry UI
                this.showBluetoothNotConnectedUI(result);
                
            } else if (result.message && result.message.includes('Pendrive')) {
                // Pendrive was removed
                this.showMessage(null, result.message, 'error');
                this.stopPendriveMonitoring();
                setTimeout(() => {
                    this.logout();
                }, 2000);
                
            } else {
                // Other error
                this.showMessage(null, result.message || 'Bluetooth verification failed', 'error');
            }
        } catch (error) {
            this.showMessage(null, 'Error checking Bluetooth: ' + error.message, 'error');
        }
    },
    
    showBluetoothNotConnectedUI(result) {
        const container = document.getElementById('bluetooth-status-container');
        if (!container) return;
        
        const deviceAddress = result.device_address || 'Unknown';
        const deviceName = result.device_name || 'Registered Device';
        
        container.innerHTML = `
            <div class="space-y-3">
                <div class="w-full p-4 bg-red-50 border-2 border-red-200 rounded-lg">
                    <div class="flex items-start gap-3">
                        <svg class="w-6 h-6 text-red-600 mt-0.5 flex-shrink-0" fill="currentColor" viewBox="0 0 20 20">
                            <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clip-rule="evenodd"></path>
                        </svg>
                        <div class="flex-1">
                            <div class="font-bold text-red-900">Device Not Connected</div>
                            <div class="text-sm text-red-800 mt-1">
                                Please connect your registered Bluetooth device to continue.
                            </div>
                            <div class="text-sm text-red-700 mt-2 p-2 bg-red-100 rounded">
                                <strong>Device:</strong> ${deviceName}<br>
                                <strong>MAC Address:</strong> ${deviceAddress}
                            </div>
                        </div>
                    </div>
                </div>
                
                <button type="button" id="retry-bluetooth" class="w-full p-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-all font-medium">
                    Retry - Check Connection
                </button>
            </div>
        `;
        
        // Add retry handler
        const retryBtn = document.getElementById('retry-bluetooth');
        if (retryBtn) {
            retryBtn.addEventListener('click', (e) => {
                e.preventDefault();
                this.showMessage(null, 'Checking Bluetooth device...', 'info');
                setTimeout(() => {
                    this.autoVerifyBluetooth();
                }, 500);
            });
        }
    },
    
    async handleLoginStep2(method) {
        // This is now handled by autoVerifyBluetooth()
        // Kept for compatibility
        await this.autoVerifyBluetooth();
    },
    
    startLoginFacialCapture() {
        const video = document.getElementById('login-camera');
        const placeholder = document.getElementById('login-camera-placeholder');
        const captureBtn = document.getElementById('login-capture-btn');
        
        // Safety check - ensure elements exist
        if (!video || !placeholder) {
            this.showMessage(null, 'Error: Camera elements not found. Please refresh the page.', 'error');
            return;
        }
        
        // Check if camera is already running
        if (video.srcObject) {
            this.showMessage(null, '✓ Camera already running. Ready to capture.', 'success');
            return;
        }
        
        navigator.mediaDevices.getUserMedia({ 
            video: { 
                width: { ideal: 640 },
                height: { ideal: 480 },
                facingMode: 'user'
            } 
        })
            .then(stream => {
                video.srcObject = stream;
                video.style.display = 'block';
                placeholder.style.display = 'none';
                
                // Update button to show capture mode
                if (captureBtn) {
                    captureBtn.textContent = '📸 Capture Face (Hold Still)';
                    // Mark button as camera-started so subsequent clicks capture instead of start camera
                    captureBtn.setAttribute('data-camera-started', 'true');
                }
                
                this.showMessage(null, '✓ Camera started. Click button to capture your face.', 'success');
            })
            .catch(error => {
                let errorMsg = 'Camera error: ' + error.message;
                if (error.name === 'NotAllowedError') {
                    errorMsg = 'Camera permission denied. Please allow camera access.';
                } else if (error.name === 'NotFoundError') {
                    errorMsg = 'No camera found. Please check your device.';
                }
                this.showMessage(null, errorMsg, 'error');
            });
    },
    
    captureLoginFacePhoto() {
        const video = document.getElementById('login-camera');
        const countdown = document.getElementById('login-capture-countdown');
        const captureBtn = document.getElementById('login-capture-btn');
        
        if (!video || !video.srcObject) {
            this.showMessage(null, 'Please start camera first', 'error');
            return;
        }
        
        if (!countdown) {
            this.showMessage(null, 'Error: Countdown element not found', 'error');
            return;
        }
        
        // Show countdown
        countdown.style.display = 'flex';
        let count = 3;
        
        const countdownInterval = setInterval(() => {
            const countdownNum = countdown.querySelector('.text-4xl');
            if (countdownNum) {
                countdownNum.textContent = count;
            }
            count--;
            
            if (count < 0) {
                clearInterval(countdownInterval);
                
                // Create canvas and capture frame
                const canvas = document.createElement('canvas');
                canvas.width = video.videoWidth;
                canvas.height = video.videoHeight;
                const ctx = canvas.getContext('2d');
                ctx.drawImage(video, 0, 0);
                
                // Convert to base64
                const base64Image = canvas.toDataURL('image/jpeg', 0.95);
                this.loginData.faceData = base64Image;
                
                countdown.style.display = 'none';
                
                this.showMessage(null, '✓ Face captured successfully! Click "Complete Sign In" to verify.', 'success');
                
                // Update button to show face captured
                if (captureBtn) {
                    captureBtn.textContent = '✓ Face Captured - Ready to Verify';
                    captureBtn.disabled = true;
                    captureBtn.classList.add('opacity-50', 'cursor-not-allowed');
                }
            }
        }, 1000);
    },
    
    async handleLoginStep3() {
        // Check both loginData and signupData for backward compatibility
        const faceData = this.loginData.faceData || this.signupData.faceData;
        
        if (!faceData) {
            this.showMessage(null, 'Please capture your face first', 'error');
            return;
        }
        
        try {
            this.showMessage(null, 'Verifying facial features and pendrive...', 'info');
            
            // Convert base64 to blob
            const base64Data = faceData.replace(/^data:image\/jpeg;base64,/, '');
            const binaryString = atob(base64Data);
            const bytes = new Uint8Array(binaryString.length);
            for (let i = 0; i < binaryString.length; i++) {
                bytes[i] = binaryString.charCodeAt(i);
            }
            const blob = new Blob([bytes], { type: 'image/jpeg' });
            
            // Create FormData
            const formData = new FormData();
            formData.append('image', blob, 'face_login.jpg');
            
            const response = await fetch(
                `${API_BASE}/login/step3-facial?session_token=${this.loginData.sessionToken}`,
                {
                    method: 'POST',
                    body: formData
                }
            );
            
            const result = await response.json();
            
            if (result.success && result.next_step === 'login_complete') {
                // Login successful - store session and redirect to dashboard
                this.stopPendriveMonitoring();
                
                // Store session token
                localStorage.setItem('sessionToken', this.loginData.sessionToken);
                localStorage.setItem('username', this.loginData.username);
                
                // Show redirecting message without button
                const container = document.getElementById('auth-container');
                container.innerHTML = `
                    <div class="text-center space-y-4">
                        <div class="inline-block bg-green-100 rounded-full p-4 mb-4">
                            <svg class="w-12 h-12 text-green-600" fill="currentColor" viewBox="0 0 20 20">
                                <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd"></path>
                            </svg>
                        </div>
                        <h2 class="text-2xl font-bold text-gray-900">Success!</h2>
                        <p class="text-gray-600">✓ Login successful! All factors verified.</p>
                        <p class="text-sm text-gray-500 mt-4">Redirecting to dashboard...</p>
                        <div class="mt-6">
                            <div class="inline-block relative w-12 h-12">
                                <div class="absolute inset-0 rounded-full border-4 border-gray-200"></div>
                                <div class="absolute inset-0 rounded-full border-4 border-transparent border-t-blue-500 animate-spin"></div>
                            </div>
                        </div>
                    </div>
                `;
                
                // Redirect to dashboard
                setTimeout(() => {
                    window.location.href = 'dashboard.html';
                }, 1500);
            } else {
                this.showMessage(null, result.message || 'Facial verification failed', 'error');
                
                // If pendrive was removed, logout
                if (result.message && result.message.includes('Pendrive')) {
                    this.stopPendriveMonitoring();
                    setTimeout(() => {
                        this.logout();
                    }, 2000);
                }
            }
        } catch (error) {
            this.showMessage(null, 'Error: ' + error.message, 'error');
        }
    },
    
    // ======================== PENDRIVE MONITORING ========================
    
    startPendriveMonitoring() {
        // Check pendrive every 500ms for instant detection
        this.pendriveMonitorInterval = setInterval(async () => {
            if (!this.loginData.sessionToken) return;
            
            try {
                const response = await fetch(
                    `${API_BASE}/session/check-pendrive?session_token=${this.loginData.sessionToken}`,
                    { method: 'POST' }
                );
                const result = await response.json();
                
                if (!result.is_connected || !result.session_valid) {
                    this.stopPendriveMonitoring();
                    // Instantly logout without delay
                    this.logout();
                }
            } catch (e) {
                console.log('Monitoring error:', e);
            }
        }, 500);
    },
    
    stopPendriveMonitoring() {
        if (this.pendriveMonitorInterval) {
            clearInterval(this.pendriveMonitorInterval);
            this.pendriveMonitorInterval = null;
        }
    },
    
    async logout(reason = 'Session terminated') {
        // Force instant logout - don't wait for backend
        this.stopPendriveMonitoring();
        localStorage.removeItem('sessionToken');
        localStorage.removeItem('username');
        
        this.authMode = null;
        this.currentView = 'auth-choice';
        this.loginStep = 1;
        this.loginData = {};
        this.sessionToken = null;
        
        // Try to notify backend but don't wait
        try {
            if (this.loginData.sessionToken) {
                fetch(`${API_BASE}/session/logout`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({
                        session_token: this.loginData.sessionToken
                    })
                }).catch(() => {});
            }
        } catch (e) {
            // Ignore backend errors
        }
        
        // Redirect to login page immediately
        window.location.href = 'index.html';
    },
    
    showSuccess(message) {
        const container = document.getElementById('auth-container');
        container.innerHTML = `
            <div class="text-center space-y-4">
                <div class="inline-block bg-green-100 rounded-full p-4 mb-4">
                    <svg class="w-12 h-12 text-green-600" fill="currentColor" viewBox="0 0 20 20">
                        <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd"></path>
                    </svg>
                </div>
                <h2 class="text-2xl font-bold text-gray-900">Success!</h2>
                <p class="text-gray-600">${message}</p>
                <div class="pt-4">
                    <button onclick="location.reload()" class="btn-primary">Return to Home</button>
                </div>
            </div>
        `;
    }
};

// Initialize app when DOM is ready
document.addEventListener('DOMContentLoaded', () => app.init());
