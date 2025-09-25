# 🏥 Medical Health Assistant Bot

A comprehensive AI-powered medical health assistant with beautiful glassmorphism UI, free local LLM integration, and advanced admin controls.

## 🌐 Live Demo
- **Main App**: https://steady-druid-5813af.netlify.app
- **Admin Panel**: https://steady-druid-5813af.netlify.app/admin.html

## ✨ Features

### 🤖 AI-Powered Medical Assistance
- **Free Local LLM**: Ollama with Llama 3.2:3b (no API costs)
- **Structured Responses**: Professional medical guidance format
- **Emergency Detection**: Automatic urgent situation recognition
- **Safety First**: Always includes medical disclaimers and professional care recommendations

### 🎨 Beautiful UI Design
- **iOS 26 Glassmorphism**: Stunning glass effect design
- **Responsive Design**: Perfect on desktop, tablet, and mobile
- **High Contrast Text**: Black text for maximum readability
- **Smooth Animations**: Premium feel with glass effects

### 🏥 Comprehensive Medical Coverage
- **17+ Health Categories**: From general health to specialized conditions
- **Emergency Contacts**: Indian emergency numbers (102/108/100/101/1075/104)
- **Knowledge Base**: 19 comprehensive medical topic files
- **Symptom Assessment**: Structured symptom evaluation

### 🎛️ Advanced Admin Panel
- **Prompt Management**: Edit AI system prompts in real-time
- **Response Controls**: Adjust length, creativity, rate limits, timeouts
- **Chat Monitoring**: View all user conversations with analytics
- **API Monitoring**: Real-time API usage and performance tracking
- **Settings Management**: Save/load configurations

## 🚀 Quick Start

### Option 1: Use Live Version (Recommended)
Simply visit: https://steady-druid-5813af.netlify.app

### Option 2: Local Development
```bash
# Clone the repository
git clone <your-repo-url>
cd web_bot

# Install dependencies
pip install -r requirements.txt

# Install and start Ollama (for free LLM)
# Visit: https://ollama.ai/download
ollama pull llama3.2:3b

# Start Django backend
cd webbot
python manage.py runserver 127.0.0.1:8000

# Start Streamlit frontend (new terminal)
streamlit run streamlit_app.py --server.port 8501
```

## 🔧 Tech Stack

- **Frontend**: HTML/CSS/JavaScript with glassmorphism design
- **Backend**: Django + Streamlit
- **AI**: Ollama (Llama 3.2:3b) + OpenAI fallback
- **Deployment**: Netlify with global CDN
- **Knowledge Base**: Markdown files with medical information
- **UI Framework**: Custom glass morphism CSS

## 🚨 Emergency Contacts (India)

- **102** - Ambulance Services
- **108** - Emergency Medical Services
- **100** - Police Emergency
- **101** - Fire Emergency
- **1075** - Mental Health Helpline
- **104** - Medical Helpline

## ⚠️ Medical Disclaimer

This application is for informational purposes only and is not a substitute for professional medical advice, diagnosis, or treatment. Always seek the advice of your physician or other qualified health provider with any questions you may have regarding a medical condition.

---

**Built with ❤️ for better healthcare accessibility**
