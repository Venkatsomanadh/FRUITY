# 🍎 FRUITY - AI-Powered Fruit Recognition Platform

A professional full-stack application for fruit detection, quality assessment, and nutrition analysis using deep learning models.

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [API Documentation](#api-documentation)
- [Development](#development)
- [Contributing](#contributing)
- [License](#license)

## 🌟 Overview

FRUITY is an intelligent fruit recognition platform that combines:
- **Deep Learning Models**: EfficientNet-B0 based models for fruit classification and quality assessment
- **Modern Frontend**: Vue 3 with Vite for fast, responsive UI
- **RESTful API**: Flask backend with proper error handling and logging
- **Real-time Analysis**: Instant fruit detection and freshness assessment

## ✨ Features

- 🔍 **Fruit Detection**: Identify 11 different fruit types using deep learning
- 🍃 **Quality Assessment**: Determine fruit freshness (Fresh, Not Fresh, Mixed)
- 📊 **Nutrition Information**: Get detailed nutritional data for each fruit
- 🤖 **AI Recipe Generation**: Get personalized recipe suggestions using Google Gemini AI
- 📜 **Detection History**: Track your analysis history locally
- 🎨 **Modern UI**: Beautiful 3D animated background with dark theme
- ⚡ **Fast Performance**: Optimized models and efficient API calls

## 🛠️ Tech Stack

### Frontend
- **Vue 3** - Progressive JavaScript framework
- **Vite** - Next-generation frontend tooling
- **Vue Router** - Official router for Vue.js
- **Axios** - HTTP client for API requests
- **Three.js** - 3D graphics library

### Backend
- **Flask** - Lightweight Python web framework
- **PyTorch** - Deep learning framework
- **Torchvision** - Computer vision utilities
- **Timm** - PyTorch image models
- **Flask-CORS** - Cross-origin resource sharing
- **Google Generative AI** - Gemini API for recipe generation

### ML Models
- **EfficientNet-B0** - Pre-trained model for fruit classification
- **Custom Models** - Trained models for fruit and quality detection

## 📁 Project Structure

```
fruity_frontend/
├── backend/                    # Backend API
│   ├── __init__.py           # Flask app factory
│   ├── config.py             # Configuration settings
│   ├── routes/               # API routes
│   │   ├── __init__.py
│   │   └── api.py           # API endpoints
│   ├── services/            # Business logic
│   │   ├── __init__.py
│   │   ├── model_service.py # ML model service
│   │   ├── nutrition_service.py # Nutrition data
│   │   └── gemini_service.py # Gemini AI service for recipes
│   └── utils/              # Utilities
│       ├── __init__.py
│       └── validators.py   # Input validation
├── src/                     # Frontend source
│   ├── components/         # Vue components
│   ├── services/           # API service layer
│   │   └── api.js          # API client
│   ├── config/             # Configuration
│   │   └── constants.js   # App constants
│   ├── router/             # Vue Router
│   └── assets/            # Static assets
├── app.py                  # Backend entry point
├── requirements.txt        # Python dependencies
├── package.json           # Node dependencies
├── .env.example          # Environment variables template
└── README.md            # This file
```

## 🚀 Installation

### Prerequisites

- Python 3.8+
- Node.js 16+
- npm or yarn

### Backend Setup

1. **Navigate to the project directory:**
   ```bash
   cd fruity_frontend
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Python dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

### Frontend Setup

1. **Install Node dependencies:**
   ```bash
   npm install
   ```

2. **Create environment file (optional):**
   ```bash
   # Create .env file in fruity_frontend/
   VITE_API_BASE_URL=http://localhost:5000
   ```

## ⚙️ Configuration

### Environment Variables

Create a `.env` file in the `fruity_frontend` directory:

```env
# Backend Configuration
SERVER_HOST=0.0.0.0
SERVER_PORT=5000
DEBUG=True

# CORS Origins (comma-separated)
CORS_ORIGINS=http://localhost:5173,http://localhost:3000

# Gemini API Configuration (for AI recipe generation)
GEMINI_API_KEY=your_gemini_api_key_here
GEMINI_MODEL=gemini-1.5-flash

# Frontend Configuration
VITE_API_BASE_URL=http://localhost:5000
```

### Model Paths

Ensure your trained models are in the `trained_models` directory:
- `best_fruit_model.pth` - Fruit classification model
- `fruit_quality_model_torch.pth` - Quality assessment model

## 🎯 Usage

### Starting the Backend

```bash
cd fruity_frontend
python app.py
```

The API will be available at `http://localhost:5000`

### Starting the Frontend

```bash
cd fruity_frontend
npm run dev
```

The frontend will be available at `http://localhost:5173`

### Production Build

```bash
# Build frontend
npm run build

# The built files will be in the dist/ directory
```

## 📚 API Documentation

### Base URL
```
http://localhost:5000/api
```

### Endpoints

#### Health Check
```http
GET /api/health
```

**Response:**
```json
{
  "status": "ok",
  "message": "Fruity API is running"
}
```

#### Analyze Image
```http
POST /api/analyze
Content-Type: multipart/form-data
```

**Request:**
- `image`: Image file (jpg, png, jpeg, gif, webp)
- Max file size: 10MB

**Response:**
```json
{
  "fruit": "Apple",
  "freshness": "Fresh",
  "confidence": 94.5,
  "nutrition": {
    "Calories": "52 kcal",
    "Carbs": "14 g",
    "Fiber": "2.4 g",
    "Vitamin C": "7%"
  }
}
```

**Error Response:**
```json
{
  "error": "Error message"
}
```

#### Get All Nutrition Data
```http
GET /api/nutrition
```

**Response:**
```json
{
  "apple": {
    "Calories": "52 kcal",
    "Carbs": "14 g",
    ...
  },
  "banana": { ... }
}
```

#### Get Fruit Nutrition
```http
GET /api/nutrition/{fruit}
```

**Response:**
```json
{
  "apple": {
    "Calories": "52 kcal",
    "Carbs": "14 g",
    ...
  }
}
```

## 🧪 Development

### Code Structure

- **Backend**: Follows MVC pattern with services, routes, and utilities
- **Frontend**: Component-based architecture with service layer
- **Error Handling**: Comprehensive error handling and logging
- **Validation**: Input validation for all API endpoints

### Adding New Features

1. **Backend**: Add routes in `backend/routes/api.py`
2. **Frontend**: Add components in `src/components/`
3. **API Service**: Update `src/services/api.js` for new endpoints

### Testing

```bash
# Test backend health
curl http://localhost:5000/api/health

# Test image analysis (replace with actual image path)
curl -X POST -F "image=@path/to/image.jpg" http://localhost:5000/api/analyze
```

## 📝 Supported Fruits

- Apple
- Banana
- Cherry
- Chickoo
- Grapes
- Guava
- Kiwi
- Mango
- Orange
- Pomegranate
- Strawberry

## 🔧 Troubleshooting

### Backend Issues

- **Model not found**: Ensure model files are in `trained_models/` directory
- **Port already in use**: Change `SERVER_PORT` in `.env`
- **CORS errors**: Update `CORS_ORIGINS` in `.env`

### Frontend Issues

- **API connection failed**: Ensure backend is running on correct port
- **Build errors**: Clear `node_modules` and reinstall dependencies

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License.

## 👥 Authors

- Your Name - Initial work

## 🙏 Acknowledgments

- PyTorch team for the deep learning framework
- Vue.js team for the excellent frontend framework
- All contributors and users of this project

---

**Made with ❤️ using Vue 3, Flask, and PyTorch**
