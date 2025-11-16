# Medical Chatbot Setup Script for Windows
# Run with: powershell -ExecutionPolicy Bypass -File setup.ps1

Write-Host "========================================" -ForegroundColor Blue
Write-Host "   Medical Chatbot Setup Script" -ForegroundColor Blue
Write-Host "========================================" -ForegroundColor Blue
Write-Host ""

# Check Python
Write-Host "[1/8] Checking Python installation..." -ForegroundColor Yellow
try {
    $pythonVersion = python --version 2>&1
    Write-Host "✓ Found $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Python3 is not installed. Please install Python 3.9+ first." -ForegroundColor Red
    exit 1
}

# Check Node.js
Write-Host "[2/8] Checking Node.js installation..." -ForegroundColor Yellow
try {
    $nodeVersion = node --version
    Write-Host "✓ Found Node.js $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ Node.js is not installed. Please install Node.js 18+ first." -ForegroundColor Red
    exit 1
}

# Check npm
try {
    $npmVersion = npm --version
    Write-Host "✓ Found npm $npmVersion" -ForegroundColor Green
} catch {
    Write-Host "✗ npm is not installed." -ForegroundColor Red
    exit 1
}

# Create directory structure
Write-Host "[3/8] Creating directory structure..." -ForegroundColor Yellow
New-Item -ItemType Directory -Force -Path "backend\app\api\v1" | Out-Null
New-Item -ItemType Directory -Force -Path "backend\app\core" | Out-Null
New-Item -ItemType Directory -Force -Path "backend\app\services" | Out-Null
New-Item -ItemType Directory -Force -Path "backend\app\models" | Out-Null
New-Item -ItemType Directory -Force -Path "backend\app\db\migrations" | Out-Null
New-Item -ItemType Directory -Force -Path "backend\app\db\repositories" | Out-Null
New-Item -ItemType Directory -Force -Path "backend\app\utils" | Out-Null
New-Item -ItemType Directory -Force -Path "backend\app\tests" | Out-Null
New-Item -ItemType Directory -Force -Path "frontend\public" | Out-Null
New-Item -ItemType Directory -Force -Path "frontend\src\components" | Out-Null
New-Item -ItemType Directory -Force -Path "frontend\src\pages" | Out-Null
New-Item -ItemType Directory -Force -Path "frontend\src\services" | Out-Null
New-Item -ItemType Directory -Force -Path "frontend\src\hooks" | Out-Null
New-Item -ItemType Directory -Force -Path "frontend\src\utils" | Out-Null
New-Item -ItemType Directory -Force -Path "frontend\src\types" | Out-Null
New-Item -ItemType Directory -Force -Path "frontend\src\styles" | Out-Null
New-Item -ItemType Directory -Force -Path "docs" | Out-Null
New-Item -ItemType Directory -Force -Path "scripts" | Out-Null

Write-Host "✓ Directory structure created" -ForegroundColor Green

# Setup Backend
Write-Host "[4/8] Setting up Python backend..." -ForegroundColor Yellow
Set-Location backend

Write-Host "  → Creating virtual environment..."
python -m venv venv
if ($LASTEXITCODE -ne 0) {
    Write-Host "✗ Failed to create virtual environment" -ForegroundColor Red
    exit 1
}

Write-Host "  → Activating virtual environment..."
.\venv\Scripts\Activate.ps1

Write-Host "  → Upgrading pip..."
python -m pip install --upgrade pip setuptools wheel

Write-Host "  → Installing Python packages..."
if (Test-Path "requirements.txt") {
    pip install -r requirements.txt
    if ($LASTEXITCODE -ne 0) {
        Write-Host "✗ Failed to install Python dependencies" -ForegroundColor Red
        exit 1
    }
} else {
    Write-Host "✗ requirements.txt not found!" -ForegroundColor Red
    exit 1
}

Write-Host "✓ Backend setup complete" -ForegroundColor Green

# Generate encryption keys
Write-Host "[5/8] Generating encryption keys..." -ForegroundColor Yellow

# Generate keys using Python
$keys = python -c @"
import secrets
from cryptography.fernet import Fernet
print(secrets.token_hex(32))
print(Fernet.generate_key().decode())
print(secrets.token_hex(16))
"@

$keysArray = $keys -split "`n"
$SECRET_KEY = $keysArray[0]
$ENCRYPTION_KEY = $keysArray[1]
$SALT = $keysArray[2]

# Create .env file
if (-not (Test-Path ".env")) {
    Write-Host "  → Creating .env file..."
    @"
# Application
APP_NAME=MedicalChatbot
APP_VERSION=1.0.0
DEBUG=True
ENVIRONMENT=development

# Gemini API
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-1.5-pro

# Security
SECRET_KEY=$SECRET_KEY
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=7

# Encryption
ENCRYPTION_KEY=$ENCRYPTION_KEY
SALT=$SALT

# Database
DATABASE_URL=postgresql+asyncpg://meduser:medpass@localhost:5432/medical_chatbot
DB_ECHO=False

# Redis
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_PASSWORD=your_redis_password

# CORS
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:5173

# Rate Limiting
RATE_LIMIT_PER_MINUTE=10

# Logging
LOG_LEVEL=INFO
"@ | Out-File -FilePath ".env" -Encoding UTF8
    Write-Host "✓ .env file created with generated keys" -ForegroundColor Green
} else {
    Write-Host "  → .env file already exists, skipping..." -ForegroundColor Yellow
}

Set-Location ..

# Setup Frontend
Write-Host "[6/8] Setting up React frontend..." -ForegroundColor Yellow
Set-Location frontend

if (Test-Path "package.json") {
    Write-Host "  → Installing npm packages..."
    npm install
    if ($LASTEXITCODE -ne 0) {
        Write-Host "✗ Failed to install npm dependencies" -ForegroundColor Red
        exit 1
    }
} else {
    Write-Host "  → Initializing npm project..."
    npm init -y
    
    Write-Host "  → Installing React and dependencies..."
    npm install react react-dom react-router-dom axios zustand react-hook-form zod @hookform/resolvers crypto-js
    
    Write-Host "  → Installing dev dependencies..."
    npm install --save-dev @types/react @types/react-dom @vitejs/plugin-react typescript vite tailwindcss autoprefixer postcss @types/crypto-js
}

# Create frontend .env
if (-not (Test-Path ".env")) {
    Write-Host "  → Creating frontend .env file..."
    @"
VITE_API_BASE_URL=http://localhost:8000/api/v1
VITE_APP_NAME=Medical Chatbot
VITE_ENABLE_ENCRYPTION=true
"@ | Out-File -FilePath ".env" -Encoding UTF8
}

Write-Host "✓ Frontend setup complete" -ForegroundColor Green

Set-Location ..

# Check Docker
Write-Host "[7/8] Checking Docker installation..." -ForegroundColor Yellow
try {
    $dockerVersion = docker --version
    Write-Host "✓ Found $dockerVersion" -ForegroundColor Green
    
    try {
        docker-compose --version | Out-Null
        Write-Host "✓ Found docker-compose" -ForegroundColor Green
    } catch {
        Write-Host "  → docker-compose not found (optional)" -ForegroundColor Yellow
    }
} catch {
    Write-Host "  → Docker not found (optional for development)" -ForegroundColor Yellow
}

# Final instructions
Write-Host ""
Write-Host "========================================" -ForegroundColor Green
Write-Host "   Setup Complete! 🎉" -ForegroundColor Green
Write-Host "========================================" -ForegroundColor Green
Write-Host ""
Write-Host "Next Steps:" -ForegroundColor Blue
Write-Host ""
Write-Host "1. Get your Gemini API key from: " -NoNewline
Write-Host "https://aistudio.google.com/app/apikey" -ForegroundColor Yellow
Write-Host "2. Add it to " -NoNewline
Write-Host "backend\.env" -ForegroundColor Yellow -NoNewline
Write-Host " file (replace 'your_gemini_api_key_here')"
Write-Host ""
Write-Host "3. Start the backend:"
Write-Host "   cd backend" -ForegroundColor Green
Write-Host "   .\venv\Scripts\Activate.ps1" -ForegroundColor Green
Write-Host "   uvicorn app.main:app --reload" -ForegroundColor Green
Write-Host ""
Write-Host "4. Start the frontend (in a new terminal):"
Write-Host "   cd frontend" -ForegroundColor Green
Write-Host "   npm run dev" -ForegroundColor Green
Write-Host ""
Write-Host "5. Optional - Start with Docker:"
Write-Host "   docker-compose up --build" -ForegroundColor Green
Write-Host ""
Write-Host "⚠️  Important Security Notes:" -ForegroundColor Yellow
Write-Host "   • Never commit .env files to Git"
Write-Host "   • Update database credentials before production"
Write-Host "   • Review HIPAA compliance checklist in docs/"
Write-Host ""
