import streamlit as st
from typing import Dict, List, Optional, Union, Tuple
import json
import base64
from datetime import datetime
from pathlib import Path

class ChatInterface:
    def __init__(self):
        """Initialize the ChatInterface with enhanced medical features."""
        self._init_session_state()
        self._setup_page_config()
        self._load_css()
        self._load_emergency_contacts()
        self._load_medical_topics()
        
    def _load_emergency_contacts(self):
        """Load emergency contact information."""
        self.emergency_contacts = {
            'us': {'name': 'United States', 'number': '911'},
            'uk': {'name': 'United Kingdom', 'number': '999'},
            'eu': {'name': 'European Union', 'number': '112'},
            'au': {'name': 'Australia', 'number': '000'},
            'in': {'name': 'India', 'number': '102'},
            'jp': {'name': 'Japan', 'number': '119'}
        }
    
    def _load_medical_topics(self):
        """Load and organize medical topics by category."""
        self.medical_topics = {
            'emergency': {
                'icon': '🚨',
                'topics': ['Heart Attack', 'Stroke', 'Choking', 'Severe Bleeding', 'Poisoning']
            },
            'general_health': {
                'icon': '👨‍⚕️',
                'topics': ['Preventive Care', 'Wellness', 'Vaccinations', 'Health Screenings']
            },
            'chronic_conditions': {
                'icon': '💊',
                'topics': ['Diabetes', 'Hypertension', 'Asthma', 'Arthritis']
            },
            'mental_health': {
                'icon': '🧠',
                'topics': ['Anxiety', 'Depression', 'Stress', 'Sleep Disorders']
            },
            'womens_health': {
                'icon': '👩',
                'topics': ['Pregnancy', 'Menopause', 'Reproductive Health', 'Breast Health']
            },
            'digestive_health': {
                'icon': '🫄',
                'topics': ['IBS', 'GERD', 'Food Intolerances', 'Gut Health']
            },
            'respiratory': {
                'icon': '🫁',
                'topics': ['Asthma', 'COPD', 'Allergies', 'Pneumonia']
            },
            'dermatology': {
                'icon': '🧴',
                'topics': ['Acne', 'Eczema', 'Psoriasis', 'Skin Cancer']
            },
            'eye_health': {
                'icon': '👁️',
                'topics': ['Cataracts', 'Glaucoma', 'AMD', 'Vision Care']
            },
            'musculoskeletal': {
                'icon': '🦴',
                'topics': ['Back Pain', 'Arthritis', 'Osteoporosis', 'Joint Health']
            },
            'neurological': {
                'icon': '🧠',
                'topics': ['Migraines', 'Epilepsy', 'Alzheimer\'s', 'Stroke']
            }
        }
    
    def _init_session_state(self):
        """Initialize session state variables."""
        if 'messages' not in st.session_state:
            st.session_state.messages = []
        if 'conversation_history' not in st.session_state:
            st.session_state.conversation_history = []
    
    def _setup_page_config(self):
        """Configure the page settings."""
        # Page config is now handled in app.py
        pass
    
    def _load_css(self):
        """Load enhanced CSS with iOS 26 glass effect and modern glassmorphism design."""
        st.markdown("""
        <style>
            /* Import Apple System Fonts */
            @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
            
            /* iOS 26 Glass Effect Theme */
            :root {
                /* Glass Effect Colors */
                --glass-fill: rgba(255, 255, 255, 0.18);
                --glass-rim: rgba(255, 255, 255, 0.35);
                --tint-mint: rgba(168, 237, 234, 0.1);
                --tint-rose: rgba(254, 214, 227, 0.1);
                --page-bg: radial-gradient(circle at 30% 20%, #dbeafe 0%, #f3e8ff 40%, #fce7f3 100%);
                --shadow-soft: rgba(0, 0, 0, 0.15);
                
                /* Enhanced Glass Colors */
                --glass-strong: rgba(255, 255, 255, 0.25);
                --glass-subtle: rgba(255, 255, 255, 0.08);
                --glass-border: rgba(255, 255, 255, 0.2);
                --glass-hover: rgba(255, 255, 255, 0.3);
                
                /* Primary Colors with Glass Tint */
                --primary: rgba(79, 70, 229, 0.9);
                --primary-hover: rgba(67, 56, 202, 0.95);
                --primary-light: rgba(165, 180, 252, 0.8);
                --primary-glass: rgba(79, 70, 229, 0.15);
                
                /* Text Colors - All Black for Maximum Visibility */
                --text: rgba(0, 0, 0, 1);
                --text-secondary: rgba(0, 0, 0, 0.8);
                --text-light: rgba(0, 0, 0, 0.6);
                --text-white: rgba(255, 255, 255, 0.95);
                --text-glass: rgba(255, 255, 255, 0.9);
                --text-contrast: rgba(0, 0, 0, 1);
                
                /* Status Colors with Glass Effect */
                --success: rgba(34, 197, 94, 0.9);
                --warning: rgba(251, 191, 36, 0.9);
                --error: rgba(239, 68, 68, 0.9);
                --info: rgba(59, 130, 246, 0.9);
                
                /* Design Tokens */
                --radius-sm: 16px;
                --radius: 20px;
                --radius-lg: 28px;
                --radius-xl: 32px;
                --transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
                --transition-fast: all 0.15s cubic-bezier(0.4, 0, 0.2, 1);
                
                /* Enhanced Shadows */
                --shadow-glass: 0 25px 50px -12px var(--shadow-soft), inset 0 1px 0 var(--glass-rim);
                --shadow-float: 0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 10px 10px -5px rgba(0, 0, 0, 0.04);
                --shadow-hover: 0 32px 64px -12px rgba(0, 0, 0, 0.25);
                --shadow-inner: inset 0 2px 4px rgba(255, 255, 255, 0.1);
            }
            
            /* Base Styles with Glass Background */
            .main {
                background: var(--page-bg) !important;
                color: black !important;
                font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', system-ui, sans-serif;
                min-height: 100vh;
            }
            
            .stApp {
                background: var(--page-bg) !important;
            }
            
            /* Global Black Text Override */
            * {
                color: black !important;
            }
            
            /* Specific overrides for elements that should remain colored */
            .stAlert, .stSuccess, .stError, .stWarning, .stInfo {
                color: inherit !important;
            }
            
            /* Glass Container */
            .glass-container {
                background: radial-gradient(circle at 50% 0%, var(--tint-mint), var(--tint-rose)), var(--glass-fill);
                backdrop-filter: blur(32px);
                -webkit-backdrop-filter: blur(32px);
                border: 1px solid var(--glass-rim);
                border-radius: var(--radius-lg);
                box-shadow: var(--shadow-glass);
                padding: 1.5rem;
                margin: 1rem 0;
            }
            
            /* Chat Messages with Glass Effect */
            .stChatMessage {
                padding: 1.25rem 1.5rem;
                margin: 1rem 0;
                border-radius: var(--radius-lg);
                max-width: 80%;
                line-height: 1.7;
                transition: var(--transition);
                border: 1px solid var(--glass-border);
                backdrop-filter: blur(32px);
                -webkit-backdrop-filter: blur(32px);
                position: relative;
                overflow: hidden;
            }
            
            .stChatMessage::before {
                content: '';
                position: absolute;
                top: 0;
                left: 0;
                right: 0;
                bottom: 0;
                background: radial-gradient(circle at 50% 0%, var(--tint-mint), var(--tint-rose));
                opacity: 0.3;
                z-index: -1;
            }
            
            /* User Message - Glass Effect */
            .stChatMessage[data-testid="user"] {
                background: radial-gradient(circle at 50% 0%, rgba(79, 70, 229, 0.25), rgba(99, 102, 241, 0.2)), var(--glass-strong);
                color: black !important;
                margin-left: 20%;
                margin-right: 0;
                border: 1px solid var(--glass-rim);
                box-shadow: var(--shadow-glass);
                font-weight: 700;
                text-shadow: none;
            }
            
            /* Assistant Message - Glass Effect */
            .stChatMessage[data-testid="assistant"] {
                background: radial-gradient(circle at 50% 0%, var(--tint-mint), var(--tint-rose)), var(--glass-strong);
                margin-right: 20%;
                margin-left: 0;
                border: 1px solid var(--glass-rim);
                box-shadow: var(--shadow-glass);
                color: black !important;
                font-weight: 600;
                text-shadow: none;
            }
            
            /* Enhanced Hover Effects */
            .stChatMessage[data-testid="user"]:hover {
                transform: translateY(-2px) scale(1.01);
                box-shadow: var(--shadow-hover);
                border-color: var(--glass-hover);
                background: radial-gradient(circle at 50% 0%, rgba(79, 70, 229, 0.25), rgba(99, 102, 241, 0.2)), var(--glass-strong);
            }
            
            .stChatMessage[data-testid="assistant"]:hover {
                transform: translateY(-2px) scale(1.01);
                box-shadow: var(--shadow-hover);
                border-color: var(--glass-hover);
                background: radial-gradient(circle at 50% 0%, var(--tint-mint), var(--tint-rose)), var(--glass-strong);
            }
            
            /* Glass Buttons */
            .stButton>button {
                width: 100%;
                margin: 0.75rem 0;
                border-radius: var(--radius-lg);
                background: radial-gradient(circle at 50% 0%, var(--tint-mint), var(--tint-rose)), var(--glass-strong) !important;
                color: black !important;
                border: 1px solid var(--glass-rim) !important;
                padding: 1rem 1.5rem;
                transition: var(--transition);
                font-weight: 700;
                font-size: 0.95rem;
                text-align: center;
                box-shadow: var(--shadow-glass);
                backdrop-filter: blur(32px);
                -webkit-backdrop-filter: blur(32px);
                position: relative;
                overflow: hidden;
                text-shadow: none;
            }
            
            .stButton>button::before {
                content: '';
                position: absolute;
                top: 0;
                left: 0;
                right: 0;
                bottom: 0;
                background: var(--shadow-inner);
                opacity: 0;
                transition: var(--transition-fast);
                z-index: -1;
            }
            
            .stButton>button:hover {
                background: radial-gradient(circle at 50% 0%, var(--tint-mint), var(--tint-rose)), var(--glass-strong) !important;
                border-color: var(--glass-hover) !important;
                transform: translateY(-3px) scale(1.02);
                box-shadow: var(--shadow-hover);
            }
            
            .stButton>button:hover::before {
                opacity: 1;
            }
            
            .stButton>button:active {
                transform: translateY(-1px) scale(1.01);
                box-shadow: var(--shadow-glass);
            }
            
            /* Primary Glass Buttons */
            .stButton>button.primary {
                background: radial-gradient(circle at 50% 0%, rgba(79, 70, 229, 0.3), rgba(99, 102, 241, 0.2)), var(--glass-fill) !important;
                border-color: var(--primary-glass) !important;
                color: var(--text) !important;
                font-weight: 600;
            }
            
            .stButton>button.primary:hover {
                background: radial-gradient(circle at 50% 0%, rgba(79, 70, 229, 0.4), rgba(99, 102, 241, 0.3)), var(--glass-strong) !important;
                border-color: var(--primary) !important;
            }
            
            /* Glass Input Fields */
            .stTextInput>div>div>input,
            .stTextArea>div>div>textarea {
                background: radial-gradient(circle at 50% 0%, var(--tint-mint), var(--tint-rose)), var(--glass-strong) !important;
                color: black !important;
                border: 1px solid var(--glass-rim) !important;
                border-radius: var(--radius-lg);
                padding: 1rem 1.5rem;
                font-size: 1rem;
                font-family: 'Inter', system-ui, sans-serif;
                font-weight: 600;
                transition: var(--transition);
                box-shadow: var(--shadow-glass);
                backdrop-filter: blur(32px);
                -webkit-backdrop-filter: blur(32px);
                text-shadow: none;
            }
            
            /* Enhanced Chat Input with Glass Effect */
            .stChatInput>div>div>input,
            .stChatInput input[type="text"] {
                background: radial-gradient(circle at 50% 0%, rgba(168, 237, 234, 0.15), rgba(254, 214, 227, 0.15)), rgba(255, 255, 255, 0.25) !important;
                color: black !important;
                border: 2px solid rgba(255, 255, 255, 0.4) !important;
                border-radius: var(--radius-lg) !important;
                padding: 1.25rem 1.75rem !important;
                font-size: 1.1rem !important;
                font-family: 'Inter', system-ui, sans-serif !important;
                font-weight: 600 !important;
                transition: var(--transition) !important;
                box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.15), inset 0 1px 0 rgba(255, 255, 255, 0.4) !important;
                backdrop-filter: blur(32px) !important;
                -webkit-backdrop-filter: blur(32px) !important;
                text-shadow: none !important;
                min-height: 60px !important;
            }
            
            /* Chat Input Container with Glass Effect */
            .stChatInput>div {
                background: radial-gradient(circle at 50% 0%, rgba(168, 237, 234, 0.1), rgba(254, 214, 227, 0.1)), rgba(255, 255, 255, 0.18) !important;
                border: 1px solid rgba(255, 255, 255, 0.35) !important;
                border-radius: var(--radius-lg) !important;
                box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.15), inset 0 1px 0 rgba(255, 255, 255, 0.35) !important;
                backdrop-filter: blur(32px) !important;
                -webkit-backdrop-filter: blur(32px) !important;
                padding: 0.5rem !important;
                margin: 1rem 0 !important;
            }
            
            /* Chat Input Wrapper - Complete Glass Theme */
            .stChatInput {
                background: radial-gradient(circle at 50% 0%, rgba(168, 237, 234, 0.08), rgba(254, 214, 227, 0.08)), rgba(255, 255, 255, 0.12) !important;
                border: none !important;
                border-radius: var(--radius-lg) !important;
                backdrop-filter: blur(32px) !important;
                -webkit-backdrop-filter: blur(32px) !important;
                padding: 1rem !important;
                margin: 1rem 0 !important;
                box-shadow: 0 20px 40px -12px rgba(0, 0, 0, 0.1) !important;
            }
            
            /* Chat Input Bottom Area */
            .stChatInput > div:first-child {
                background: radial-gradient(circle at 50% 0%, rgba(168, 237, 234, 0.1), rgba(254, 214, 227, 0.1)), rgba(255, 255, 255, 0.18) !important;
                border: 1px solid rgba(255, 255, 255, 0.35) !important;
                border-radius: var(--radius-lg) !important;
                backdrop-filter: blur(32px) !important;
                -webkit-backdrop-filter: blur(32px) !important;
            }
            
            /* Chat Input Form Container */
            .stChatInput form {
                background: transparent !important;
                border: none !important;
            }
            
            /* Chat Input Bottom Section */
            .stChatInput [data-testid="stBottom"] {
                background: radial-gradient(circle at 50% 0%, rgba(168, 237, 234, 0.1), rgba(254, 214, 227, 0.1)), rgba(255, 255, 255, 0.18) !important;
                backdrop-filter: blur(32px) !important;
                -webkit-backdrop-filter: blur(32px) !important;
                border: none !important;
                border-radius: var(--radius-lg) !important;
                padding: 1rem !important;
            }
            
            /* Focus States for All Inputs */
            .stTextInput>div>div>input:focus, 
            .stTextInput>div>div>input:focus-visible,
            .stTextArea>div>div>textarea:focus,
            .stTextArea>div>div>textarea:focus-visible {
                border-color: var(--primary) !important;
                box-shadow: var(--shadow-glass), 0 0 0 4px rgba(79, 70, 229, 0.2) !important;
                outline: none !important;
                background: radial-gradient(circle at 50% 0%, rgba(79, 70, 229, 0.1), var(--tint-rose)), var(--glass-strong) !important;
                transform: translateY(-2px) !important;
            }
            
            /* Enhanced Focus State for Chat Input */
            .stChatInput>div>div>input:focus,
            .stChatInput>div>div>input:focus-visible,
            .stChatInput input[type="text"]:focus {
                border-color: rgba(79, 70, 229, 0.8) !important;
                box-shadow: 0 32px 64px -12px rgba(0, 0, 0, 0.25), inset 0 1px 0 rgba(255, 255, 255, 0.5), 0 0 0 4px rgba(79, 70, 229, 0.2) !important;
                outline: none !important;
                background: radial-gradient(circle at 50% 0%, rgba(79, 70, 229, 0.12), rgba(168, 237, 234, 0.18)), rgba(255, 255, 255, 0.3) !important;
                transform: translateY(-3px) scale(1.01) !important;
            }
            
            /* Placeholder Styling */
            .stTextInput>div>div>input::placeholder,
            .stTextArea>div>div>textarea::placeholder,
            .stChatInput>div>div>input::placeholder,
            .stChatInput input[type="text"]::placeholder {
                color: rgba(0, 0, 0, 0.6) !important;
                opacity: 1 !important;
                font-weight: 500 !important;
                font-style: italic !important;
            }
            
            /* Chat Input Send Button */
            .stChatInput button {
                background: radial-gradient(circle at 50% 0%, rgba(79, 70, 229, 0.3), rgba(99, 102, 241, 0.2)), var(--glass-strong) !important;
                border: 1px solid var(--glass-rim) !important;
                border-radius: var(--radius) !important;
                color: black !important;
                font-weight: 600 !important;
                backdrop-filter: blur(32px) !important;
                -webkit-backdrop-filter: blur(32px) !important;
                box-shadow: var(--shadow-glass) !important;
                transition: var(--transition) !important;
            }
            
            .stChatInput button:hover {
                background: radial-gradient(circle at 50% 0%, rgba(79, 70, 229, 0.4), rgba(99, 102, 241, 0.3)), var(--glass-strong) !important;
                transform: translateY(-2px) scale(1.05) !important;
                box-shadow: var(--shadow-hover) !important;
            }
            
            /* Glass Sidebar */
            .css-1d391kg, 
            .css-1d391kg > div,
            .st-emotion-cache-1cyp6b2,
            .stSidebar > div {
                background: radial-gradient(circle at 30% 20%, rgba(219, 234, 254, 0.4), rgba(243, 232, 255, 0.3)), var(--glass-strong) !important;
                color: black !important;
                border-right: 1px solid var(--glass-rim) !important;
                backdrop-filter: blur(32px);
                -webkit-backdrop-filter: blur(32px);
            }
            
            /* Sidebar Headers with Glass Effect */
            .st-emotion-cache-1v0mbdj,
            .st-emotion-cache-1v0mbdj h1,
            .st-emotion-cache-1v0mbdj h2,
            .st-emotion-cache-1v0mbdj h3 {
                color: black !important;
                font-weight: 800;
                text-shadow: none;
            }
            
            /* Sidebar Text Elements */
            .stSidebar .stMarkdown,
            .stSidebar p,
            .stSidebar div {
                color: black !important;
                text-shadow: none;
                font-weight: 600;
            }
            
            /* Glass Links */
            a {
                color: var(--primary) !important;
                text-decoration: none;
                transition: var(--transition);
                font-weight: 500;
                padding: 0.25rem 0.5rem;
                border-radius: var(--radius-sm);
            }
            
            a:hover {
                background: var(--glass-subtle);
                text-decoration: none;
                transform: translateY(-1px);
                box-shadow: var(--shadow-float);
                color: var(--primary-light) !important;
            }
            
            a:active {
                opacity: 0.8;
                transform: translateY(0);
            }
            
            /* Additional Chat Input Targeting */
            .stChatInput div[data-testid="stBottom"],
            .stChatInput div[class*="bottom"],
            .stChatInput div[class*="Bottom"],
            .stChatInput > div > div,
            .stChatInput section,
            .stChatInput .stForm {
                background: radial-gradient(circle at 50% 0%, rgba(168, 237, 234, 0.1), rgba(254, 214, 227, 0.1)), rgba(255, 255, 255, 0.18) !important;
                backdrop-filter: blur(32px) !important;
                -webkit-backdrop-filter: blur(32px) !important;
                border: none !important;
                border-radius: var(--radius-lg) !important;
            }
            
            /* Override any remaining black backgrounds */
            .stChatInput * {
                background-color: transparent !important;
            }
            
            /* Ensure main app background extends everywhere */
            .main .block-container,
            .stApp > div,
            .stApp section {
                background: var(--page-bg) !important;
            }
            
            /* Mobile Responsiveness */
            @media (max-width: 768px) {
                .stChatMessage {
                    max-width: 90%;
                    margin-left: 5% !important;
                    margin-right: 5% !important;
                }
                
                .glass-container {
                    margin: 0.5rem;
                    padding: 1rem;
                }
                
                .stButton>button {
                    padding: 0.875rem 1.25rem;
                    font-size: 0.9rem;
                }
                
                .stChatInput {
                    margin: 0.5rem !important;
                    padding: 0.75rem !important;
                }
            }
            
            /* Dark mode compatibility */
            @media (prefers-color-scheme: dark) {
                :root {
                    --text: rgba(255, 255, 255, 0.95);
                    --text-secondary: rgba(203, 213, 225, 0.8);
                }
            }
        </style>
        """, unsafe_allow_html=True)
    
    def display_chat_messages(self):
        """Display chat messages from session state."""
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
    
    def display_quick_questions(self, on_question_click, questions: List[Dict] = None):
        """Display quick question buttons organized by medical categories."""
        if questions is None:
            # Default questions if none provided
            questions = [
                {"text": "What are the symptoms of COVID-19?", "category": "🤒 Common Illnesses"},
                {"text": "How to perform CPR?", "category": "🚨 Emergency Care"},
                {"text": "What foods help with digestion?", "category": "🍎 Nutrition & Diet"},
                {"text": "How to reduce stress and anxiety?", "category": "🧠 Mental Health"}
            ]
        
        st.markdown("### 💬 Quick Health Questions")
        
        # Group questions by category
        categories = {}
        for q in questions:
            cat = q.get("category", "General")
            if cat not in categories:
                categories[cat] = []
            categories[cat].append(q)
        
        # Display questions by category
        if len(categories) > 1:
            for category, cat_questions in categories.items():
                st.markdown(f"**{category}**")
                self._render_question_buttons(cat_questions, on_question_click)
        else:
            # If only one category, just show the buttons
            self._render_question_buttons(questions, on_question_click)
    
    def _render_question_buttons(self, questions: List[Dict], on_click):
        """Render question buttons with consistent styling."""
        cols = st.columns(2)
        for i, q in enumerate(questions):
            with cols[i % 2]:
                # Create unique key using hash of question text
                unique_key = f"quick_q_{hash(q['text']) % 10000}_{i}"
                if st.button(q["text"], key=unique_key):
                    on_click(q["text"])
    
    def display_health_tips(self, tips: List[str] = None):
        """Display health tips in an attractive card layout."""
        if tips is None:
            tips = [
                "🧴 Stay hydrated - aim for 8 glasses of water daily",
                "🚶‍♀️ Take a 10-minute walk after meals to improve digestion",
                "🧘‍♀️ Practice deep breathing: 4 seconds in, 4 seconds out",
                "🥗 Fill half your plate with vegetables at every meal",
                "😴 Maintain a consistent sleep schedule for better health",
                "🧼 Wash hands frequently to prevent illness",
                "🏃‍♂️ Exercise for at least 30 minutes most days",
                "🍎 Eat a variety of colorful fruits and vegetables"
            ]
        
        st.markdown("### 💡 Daily Health Tips")
        cols = st.columns(len(tips))
        for i, tip in enumerate(tips):
            with cols[i]:
                st.markdown(f"<div class='glass-container'>{tip}</div>", unsafe_allow_html=True)
    
    def display_emergency_buttons(self, on_emergency_click=None):
        """Display emergency assistance section."""
        st.markdown("### 🚨 Emergency Information")
        
        emergency_info = [
            {"emoji": "🚑", "title": "Call Emergency Services", "number": "108", "description": "For life-threatening emergencies", "action": "call_108"},
            {"emoji": "☎️", "title": "Poison Control", "number": "1-800-222-1222", "description": "For poisoning emergencies", "action": "poison_control"},
            {"emoji": "🏥", "title": "Find Nearest Hospital", "description": "Locate emergency care nearby", "action": "find_hospital"},
            {"emoji": "🩺", "title": "Urgent Care Centers", "description": "For non-life-threatening issues", "action": "urgent_care"},
            {"emoji": "📞", "title": "Telehealth Services", "description": "Speak with a healthcare provider", "action": "telehealth"}
        ]
        
        for i, info in enumerate(emergency_info):
            # Create a glass container for each emergency option
            st.markdown(f"""
            <div class='glass-container' style='margin: 1rem 0; padding: 1.5rem; border-radius: 20px;'>
                <div style='display: flex; align-items: center; gap: 1rem;'>
                    <div style='font-size: 2.5rem; text-align: center; min-width: 60px;'>{info['emoji']}</div>
                    <div style='flex: 1;'>
                        <h4 style='margin: 0 0 0.5rem 0; color: black; font-weight: 700; text-shadow: none;'>{info['title']}</h4>
                        {f"<p style='margin: 0 0 0.5rem 0; font-weight: 700; color: black; text-shadow: none;'>📞 {info['number']}</p>" if 'number' in info else ""}
                        <p style='margin: 0; color: black; font-size: 0.9rem; font-weight: 600; text-shadow: none;'>{info['description']}</p>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # Add clickable button if callback is provided
            if on_emergency_click:
                if st.button(f"Get {info['title']} Info", key=f"emergency_{i}", use_container_width=True):
                    on_emergency_click(info['action'])
    
    def get_user_input(self, placeholder: str = "Ask me about health...") -> str:
        """Get user input from chat interface."""
        return st.chat_input(placeholder=placeholder)
    
    def add_message(self, role: str, content: str):
        """Add a message to the chat."""
        st.session_state.messages.append({"role": role, "content": content})
    
    def display_response(self, response: Dict):
        """Display the assistant's response with rich medical formatting and dynamic elements."""
        with st.chat_message("assistant"):
            # Add urgency indicator at the top if high priority
            if response.get("urgency") == "high":
                st.error("🚨 **URGENT MEDICAL CONCERN DETECTED**")
                st.error("If this is a life-threatening emergency, please call 911 immediately!")
                st.markdown("---")
            
            # Display main content with typing effect simulation
            content = response.get("content", "")
            if content:
                # Add Dr. HealthBot signature if not present
                if not content.startswith("Dr. HealthBot") and not any(greeting in content.lower()[:50] for greeting in ['hello', 'hi', 'i understand']):
                    content = "👨‍⚕️ **Dr. HealthBot here!** " + content
                
                st.markdown(content)
            
            # Display suggestions in an interactive format
            if response.get("suggestions"):
                st.markdown("---")
                st.markdown("### 💭 Continue our conversation:")
                
                # Create columns for suggestions
                cols = st.columns(min(len(response["suggestions"][:3]), 3))
                for i, suggestion in enumerate(response["suggestions"][:3]):
                    with cols[i]:
                        if st.button(f"💬 {suggestion}", key=f"suggestion_btn_{hash(suggestion) % 10000}", use_container_width=True):
                            # Add the suggestion as a new user message
                            self.add_message("user", suggestion)
                            st.rerun()
            
            # Add helpful resources based on response type
            if response.get("type") == "enhanced":
                st.markdown("---")
                st.markdown("### 📚 Additional Resources:")
                
                resource_cols = st.columns(3)
                with resource_cols[0]:
                    if st.button("🏥 Find Healthcare Providers", key="find_providers", use_container_width=True):
                        st.info("💡 Consider searching for healthcare providers in your area using your insurance provider's website or calling your insurance company.")
                
                with resource_cols[1]:
                    if st.button("📞 Telehealth Options", key="telehealth_options", use_container_width=True):
                        st.info("💡 Many healthcare systems offer telehealth consultations. Check with your primary care provider or insurance for available options.")
                
                with resource_cols[2]:
                    if st.button("🆘 Emergency Guidance", key="emergency_guide", use_container_width=True):
                        st.session_state.show_emergency = True
                        st.rerun()
            
            # Add empathetic closing
            closing_messages = [
                "💙 Remember, I'm here to support you on your health journey.",
                "🤗 Feel free to ask me anything else about your health concerns.",
                "💪 Taking care of your health is important - you're doing great by asking questions!",
                "🌟 Your health matters, and I'm here to help however I can."
            ]
            
            import random
            if len(content) > 100:  # Only add closing for substantial responses
                st.markdown("---")
                st.markdown(f"*{random.choice(closing_messages)}*")

# Example usage with medical context
if __name__ == "__main__":
    import random
    
    # Initialize the chat interface
    chat_interface = ChatInterface()
    
    # Display the interface
    st.title("🏥 Medical Health Assistant")
    st.caption("Your AI-powered health companion")
    
    # Display health tips
    chat_interface.display_health_tips()
    
    # Display emergency buttons
    with st.sidebar:
        chat_interface.display_emergency_buttons()
    
    # Display chat messages
    chat_interface.display_chat_messages()
    
    # Display quick questions
    def handle_question_click(question):
        st.session_state.prefill = question
        st.rerun()
    
    chat_interface.display_quick_questions(handle_question_click)
    
    # Get user input
    user_input = chat_interface.get_user_input("Ask me about any health concern...")
    
    if user_input:
        # Add user message
        chat_interface.add_message("user", user_input)
        
        # Simulate assistant response
        sample_responses = [
            {
                "content": "Based on your question, here's some helpful health information...",
                "suggestions": ["What are the side effects?", "How long does treatment take?", "Are there alternatives?"],
                "urgency": "normal"
            }
        ]
        
        response = random.choice(sample_responses)
        chat_interface.display_response(response)
        
        st.rerun()
