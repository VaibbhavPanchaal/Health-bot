"""
Standalone Streamlit Medical Health Assistant
This version includes built-in medical knowledge without requiring Django backend
"""

import streamlit as st
import json
import random
from typing import Dict, List
import requests
from datetime import datetime

# Import our UI components
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'webbot'))
from ui.components.chat_interface import ChatInterface

# Configure Streamlit page
st.set_page_config(
    page_title="🏥 Medical Health Assistant",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize chat interface
chat_interface = ChatInterface()

# Sidebar with health topics
with st.sidebar:
    st.markdown("# 🏥 Health Topics")
    
    health_topics = [
        "🩺 General Health",
        "🍎 Nutrition & Diet", 
        "🧠 Mental Health",
        "💪 Exercise & Fitness",
        "🤒 Common Illnesses",
        "🚨 Emergency Care",
        "🩹 First Aid",
        "👩‍⚕️ Women's Health",
        "💊 Medications",
        "😴 Sleep Health"
    ]
    
    for topic in health_topics:
        st.markdown(f"• {topic}")
    
    st.markdown("---")
    st.markdown("### 🚨 Emergency")
    st.error("**Call 911** for emergencies")
    st.info("**Call 988** for mental health crisis")

# Main chat interface
st.title("🏥 Medical Health Assistant")
st.caption("Your AI-powered health companion with professional medical guidance")

# Welcome message
if not st.session_state.get('messages'):
    st.info("""
    👋 **Welcome to your Medical Health Assistant!**
    
    I'm here to provide general health information and guidance. I can help with:
    • Symptom assessment and general advice
    • Nutrition and lifestyle recommendations  
    • Mental health and wellness tips
    • Exercise and fitness guidance
    • Emergency care information
    
    **Important**: I'm not a substitute for professional medical care. Always consult healthcare providers for serious concerns.
    """)

# Display chat messages
chat_interface.display_chat_messages()

# Get user input
user_input = chat_interface.get_user_input("💬 Ask about any health concern...")

# Simple built-in medical responses (since we can't run Django + Ollama on most hosting services)
def get_medical_response(question: str) -> Dict:
    """Generate medical response based on keywords"""
    question_lower = question.lower()
    
    # Dizziness response
    if any(word in question_lower for word in ['dizzy', 'dizziness', 'lightheaded']):
        return {
            "content": """I'm not a doctor, but here's some general information:

Dizziness can be caused by dehydration, standing up too quickly, low blood sugar, inner ear problems, or certain medications.

✅ **Try:**
• Stay hydrated by drinking water
• Sit or lie down in a comfortable position
• Take slow, deep breaths
• Avoid sudden movements

🚨 **Seek medical help immediately if:**
• Dizziness is severe or persistent
• You experience fainting or loss of consciousness
• You have chest pain, shortness of breath, or confusion
• You have a fever over 103°F (39.4°C)

Would you like me to ask a few questions to help guide whether you should see a doctor soon?""",
            "suggestions": ["When should I see a doctor?", "What causes dizziness?", "How to prevent dizziness?"],
            "urgency": "normal"
        }
    
    # Headache response
    elif any(word in question_lower for word in ['headache', 'head pain', 'migraine']):
        return {
            "content": """I'm not a doctor, but here's some general information:

Headaches can be caused by stress, dehydration, lack of sleep, eye strain, tension, or certain foods.

✅ **Try:**
• Drink plenty of water
• Rest in a quiet, dark room
• Apply a cold or warm compress to your head/neck
• Take over-the-counter pain relief if safe for you

🚨 **Seek medical help immediately if:**
• Sudden, severe headache unlike any you've had
• Headache with fever, stiff neck, or confusion
• Headache after a head injury
• Vision changes or weakness with headache

Would you like me to ask a few questions to help determine if you should see a doctor?""",
            "suggestions": ["What triggers headaches?", "When to see a doctor?", "Natural headache remedies?"],
            "urgency": "normal"
        }
    
    # General health response
    else:
        return {
            "content": """I'm not a doctor, but I'm here to help with general health information.

For the best guidance on your specific concern, could you tell me more about:
• What symptoms you're experiencing
• When they started
• How severe they are

✅ **General health tips:**
• Stay hydrated (8 glasses of water daily)
• Get adequate sleep (7-9 hours)
• Eat a balanced diet with fruits and vegetables
• Exercise regularly (30 minutes most days)

🚨 **Seek medical help if you have:**
• Severe or persistent symptoms
• Emergency warning signs
• Concerns about your health

Would you like to be more specific about what health concern you have?""",
            "suggestions": ["Tell me about symptoms", "Nutrition advice", "Exercise guidance", "When to see a doctor"],
            "urgency": "normal"
        }

# Process user input
if user_input:
    # Add user message
    chat_interface.add_message("user", user_input)
    
    # Show thinking indicator
    with st.spinner("🤔 Dr. HealthBot is analyzing your question..."):
        # Get response
        response_data = get_medical_response(user_input)
        
        # Add assistant response
        chat_interface.add_message("assistant", response_data["content"])
        
        # Display formatted response
        chat_interface.display_response(response_data)
        
        # Show suggestions
        if response_data.get("suggestions"):
            st.markdown("### 💡 You might also want to ask:")
            cols = st.columns(min(len(response_data["suggestions"]), 3))
            for i, suggestion in enumerate(response_data["suggestions"]):
                with cols[i % 3]:
                    if st.button(f"💬 {suggestion}", key=f"suggestion_{i}"):
                        st.session_state.prefill = suggestion
                        st.rerun()
    
    # Rerun to show new messages
    st.rerun()

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center; color: #666; font-size: 0.8rem;'>
    <p>🏥 Medical Health Assistant • Always consult healthcare professionals for medical advice</p>
    <p>🚨 Emergency: Call 911 • 🧠 Mental Health Crisis: Call 988</p>
</div>
""", unsafe_allow_html=True)
