# 🏥 Medical Health Assistant Bot

A comprehensive health and medical assistance chatbot that provides expert guidance on symptoms, treatments, nutrition, fitness, mental health, and emergency care.

## 🌟 Features

- **🩺 General Health Guidance**: Wellness tips, preventive care, and health maintenance
- **🍎 Nutrition & Diet**: Dietary advice, meal planning, and nutritional guidance
- **🧠 Mental Health**: Stress management, anxiety/depression support, and wellness tips
- **💪 Exercise & Fitness**: Workout recommendations, injury prevention, and fitness guidance
- **🤒 Common Illnesses**: Symptom information, treatment advice, and when to see a doctor
- **🚨 Emergency Care**: First aid instructions, emergency procedures, and crisis guidance
- **🩹 First Aid**: Bleeding control, burn treatment, choking response, and injury care
- **📊 Symptom Checker**: Guidance on when to seek medical attention
- **💡 Health Tips**: Daily, weekly, and seasonal health recommendations

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- pip (Python package installer)

### Installation

1. **Clone or download the project**
   ```bash
   cd /path/to/web_bot
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Start the application**
   ```bash
   python start_health_bot.py
   ```

4. **Access the application**
   - Open your web browser
   - Go to: http://127.0.0.1:8501
   - Start asking health-related questions!

## 🛠️ Manual Setup (Alternative)

If you prefer to run the services separately:

### Start Django Backend
```bash
cd webbot
python manage.py migrate
python manage.py runserver 127.0.0.1:8000
```

### Start Streamlit Frontend
```bash
cd webbot
streamlit run streamlit_app.py --server.port 8501
```

## 📚 Knowledge Base

The bot uses a comprehensive knowledge base located in `webbot/kb/` containing:

- `general_health.md` - Daily health practices and preventive care
- `nutrition_diet.md` - Dietary guidelines and nutritional advice
- `mental_health.md` - Mental wellness and stress management
- `exercise_fitness.md` - Physical activity and fitness guidance
- `common_illnesses.md` - Common conditions and treatments
- `emergency_guidance.md` - Emergency procedures and first aid
- `first_aid_bleeding.md` - Bleeding control techniques
- `first_aid_burns.md` - Burn treatment procedures
- `first_aid_choking.md` - Choking response and Heimlich maneuver
- `symptom_checker.md` - When to seek medical attention
- `health_tips.md` - Daily and seasonal health recommendations

## 🤖 AI Integration

The bot supports multiple AI backends:

### Local AI (Recommended - Free)
- **Ollama**: Install and run locally for free AI responses
- Set environment variables:
  ```bash
  export OLLAMA_BASE_URL="http://127.0.0.1:11434"
  export OLLAMA_MODEL="llama3.2"
  ```

### Cloud AI (Optional - Paid)
- **OpenAI**: Requires API key
- Set environment variable:
  ```bash
  export OPENAI_API_KEY="your-api-key-here"
  export OPENAI_MODEL="gpt-4o-mini"
  ```

### Fallback Mode
- If no AI is available, the bot uses its knowledge base for responses
- Still provides valuable health information and guidance

## 🎯 Usage Examples

### General Health Questions
- "What are the signs of a healthy lifestyle?"
- "How can I boost my immune system?"
- "What should I include in my daily health routine?"

### Nutrition & Diet
- "What's a balanced diet for someone with diabetes?"
- "How much water should I drink daily?"
- "What foods help with heart health?"

### Mental Health
- "How can I manage stress and anxiety?"
- "What are signs of depression I should watch for?"
- "What are good relaxation techniques?"

### Exercise & Fitness
- "What are safe exercises for beginners?"
- "How can I prevent workout injuries?"
- "What's the best exercise routine for weight loss?"

### Emergency Situations
- "What should I do if someone is choking?"
- "How do I treat a severe burn?"
- "What are the signs of a heart attack?"

## ⚠️ Important Medical Disclaimer

**This application is for informational purposes only and is not a substitute for professional medical advice, diagnosis, or treatment.**

- Always seek the advice of your physician or other qualified health provider
- For medical emergencies, call 911 or your local emergency services immediately
- Do not delay seeking professional medical advice because of information from this bot
- The information provided should not be used for diagnosing or treating health problems

## 🔧 Configuration

### Environment Variables
Create a `.env` file in the project root:

```env
# Backend URL (default: http://127.0.0.1:8000/api/chat/)
WEBBOT_BACKEND_URL=http://127.0.0.1:8000/api/chat/

# App Title and Description
WEBBOT_APP_TITLE=🏥 Medical Health Assistant
WEBBOT_APP_DESCRIPTION=Your comprehensive health companion

# AI Configuration (Optional)
OLLAMA_BASE_URL=http://127.0.0.1:11434
OLLAMA_MODEL=llama3.2
OPENAI_API_KEY=your-openai-api-key
OPENAI_MODEL=gpt-4o-mini
```

### Customization
- **Knowledge Base**: Add or modify `.md` files in `webbot/kb/`
- **UI**: Customize the Streamlit interface in `streamlit_app.py`
- **Backend**: Modify health keywords and responses in `webbot/views.py`

## 🐛 Troubleshooting

### Common Issues

1. **Port already in use**
   - Change ports in the startup script or use different ports
   - Django: `python manage.py runserver 127.0.0.1:8001`
   - Streamlit: `streamlit run streamlit_app.py --server.port 8502`

2. **Missing dependencies**
   - Run: `pip install -r requirements.txt`
   - Ensure Python 3.8+ is installed

3. **Database errors**
   - Run: `python manage.py migrate`
   - Check database permissions

4. **AI not responding**
   - Check if Ollama is running: `ollama list`
   - Verify API keys for cloud services
   - The bot will fall back to knowledge base responses

### Getting Help
- Check the console output for error messages
- Ensure all services are running on the correct ports
- Verify your internet connection for cloud AI services

## 📝 License

This project is for educational and informational purposes. Please ensure compliance with medical regulations in your jurisdiction.

## 🤝 Contributing

To improve the knowledge base or add features:
1. Add new `.md` files to `webbot/kb/`
2. Update health keywords in `webbot/views.py`
3. Enhance the UI in `streamlit_app.py`
4. Test thoroughly before deployment

## 📞 Support

For technical issues or questions about the application, please check the troubleshooting section above or review the code documentation.

---

**Remember**: This is a health information tool, not a replacement for professional medical care. Always consult healthcare providers for medical advice and emergencies.
