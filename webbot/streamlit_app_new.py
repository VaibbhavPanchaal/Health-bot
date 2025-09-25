import os
import time
import json
from typing import Dict, List, Optional, Any, Tuple

import requests
import streamlit as st
from dotenv import load_dotenv

# Import our custom components
from ui.components.chat_interface import ChatInterface

# ------------------------------
# Environment & Configuration
# ------------------------------
load_dotenv()

# App Configuration
DEFAULT_BACKEND_URL = os.getenv("WEBBOT_BACKEND_URL", "http://127.0.0.1:8000/api/chat/")
APP_TITLE = os.getenv("WEBBOT_APP_TITLE", "🏥 Medical Health Assistant")
APP_DESCRIPTION = os.getenv(
    "WEBBOT_APP_DESCRIPTION",
    "Your comprehensive health companion. Get expert guidance on symptoms, treatments, nutrition, fitness, mental health, and emergency care.",
)

# Constants
HEALTH_TOPICS = [
    "🩺 General Health",
    "🍎 Nutrition & Diet",
    "🧠 Mental Health",
    "💪 Exercise & Fitness",
    "🤒 Common Illnesses",
    "🚨 Emergency Care",
    "🩹 First Aid",
    "👩‍⚕️ Women's Health",
    "💊 Chronic Disease Management",
    "💊 Medication Safety",
    "😴 Sleep Disorders",
    "🫄 Digestive Health",
    "🫁 Respiratory & Allergies",
    "🧴 Skin Conditions",
    "👁️ Eye & Vision Health",
    "🦴 Musculoskeletal & Pain",
    "🧠 Neurological Conditions"
]

EMERGENCY_ACTIONS = [
    {"label": "🚑 Call Emergency Services", "query": "emergency contact information"},
    {"label": "🫁 Choking First Aid", "query": "how to help someone who is choking"},
    {"label": "🩸 Severe Bleeding", "query": "how to stop severe bleeding"},
    {"label": "🔥 Burn Treatment", "query": "first aid for burns"},
    {"label": "💊 Poisoning Help", "query": "what to do in case of poisoning"},
    {"label": "🫀 CPR Instructions", "query": "how to perform CPR"}
]

HEALTH_TIPS = [
    "💧 Stay hydrated - aim for 8 glasses of water daily",
    "🍎 Eat a rainbow of fruits and vegetables for optimal nutrition",
    "😴 Get 7-9 hours of quality sleep each night",
    "🏃‍♂️ Aim for 150 minutes of moderate exercise weekly",
    "🧘 Practice stress-reduction techniques like meditation",
    "🧴 Wear sunscreen daily to protect your skin",
    "🦷 Brush and floss twice daily for good oral health",
    "🚭 Avoid smoking and limit alcohol consumption",
    "🧠 Challenge your brain with puzzles and learning",
    "👥 Maintain strong social connections for mental health",
    "🧂 Limit processed foods and added sugars",
    "🧘 Practice good posture to prevent back pain"
]

# ------------------------------
# Helper Functions
# ------------------------------

def fetch_bot_reply(
    backend_url: str,
    payload: Dict[str, Any],
    timeout_seconds: int = 60,
) -> Dict[str, Any]:
    """Send the user message to the backend and return the assistant's response.
    
    Args:
        backend_url: The URL of the backend API endpoint
        payload: Dictionary containing the message and any additional context
        timeout_seconds: Request timeout in seconds
        
    Returns:
        Dict containing the response data with at least a 'content' key
    """
    try:
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
        
        response = requests.post(
            backend_url,
            json=payload,
            headers=headers,
            timeout=timeout_seconds,
        )
        response.raise_for_status()
        
        data = response.json()
        
        # Ensure the response has the expected format
        if not isinstance(data, dict):
            return {
                "title": "Response",
                "content": str(data),
                "suggested_questions": [
                    "Can you rephrase your question?",
                    "I need more information about this topic",
                    "Could you clarify what you're looking for?"
                ]
            }
            
        # Map common response formats to our standard format
        if "content" in data:
            return data
        elif "reply" in data:
            return {"content": data["reply"], "title": "Response"}
        elif "message" in data:
            return {"content": data["message"], "title": "Response"}
        elif "answer" in data:
            return {"content": data["answer"], "title": "Answer"}
        else:
            return {
                "title": "Response",
                "content": str(data),
                "suggested_questions": [
                    "Can you provide more details?",
                    "I'm not sure I understand. Could you rephrase?",
                    "Would you like me to explain this differently?"
                ]
            }
            
    except requests.RequestException as error:
        error_msg = f"Backend request failed: {error}"
        st.error(error_msg)
        return {
            "title": "Error",
            "content": error_msg,
            "is_error": True,
            "suggested_questions": [
                "Try again in a moment",
                "Check your internet connection",
                "Contact support if the problem persists"
            ]
        }
    except ValueError as error:
        error_msg = "Invalid response from the server"
        if 'response' in locals():
            error_msg = f"Invalid response format: {response.text[:200]}"
        
        st.error(error_msg)
        return {
            "title": "Error",
            "content": error_msg,
            "is_error": True,
            "suggested_questions": [
                "Try asking again",
                "Contact support if the problem continues",
                "Check the backend service status"
            ]
        }

def init_session_state() -> None:
    """Initialize the session state with default values."""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "backend_url" not in st.session_state:
        st.session_state.backend_url = DEFAULT_BACKEND_URL
    if "theme" not in st.session_state:
        st.session_state.theme = "Dark"  # Default to dark theme
    if "font_size" not in st.session_state:
        st.session_state.font_size = 16
    if "context_blobs" not in st.session_state:
        st.session_state.context_blobs = []
    if "is_processing" not in st.session_state:
        st.session_state.is_processing = False
    if "quick_questions" not in st.session_state:
        st.session_state.quick_questions = [
            "What are common cold symptoms?",
            "How can I improve my sleep?",
            "What foods help with digestion?",
            "How to manage stress?"
        ]

def add_message(role: str, content: str, **kwargs) -> None:
    """Add a message to the chat history."""
    message = {"role": role, "content": content, **kwargs}
    st.session_state.messages.append(message)
    return message

def clear_conversation() -> None:
    """Clear the conversation history."""
    st.session_state.messages = []
    st.session_state.context_blobs = []
    st.session_state.is_processing = False

def handle_quick_question(question: str) -> None:
    """Handle quick question button click."""
    st.session_state.user_input = question
    st.session_state.is_processing = True

def handle_emergency_query(query: str) -> None:
    """Handle emergency button click."""
    st.session_state.user_input = query
    st.session_state.is_processing = True

def process_user_input() -> None:
    """Process the user's input and get a response from the bot."""
    if not getattr(st.session_state, 'user_input', None) or st.session_state.is_processing:
        return
    
    user_message = st.session_state.user_input.strip()
    if not user_message:
        return
    
    # Add user message to chat
    add_message("user", user_message)
    
    # Show typing indicator
    with st.spinner("Processing your question..."):
        try:
            # Prepare the payload for the backend
            payload = {
                "message": user_message,
                "context": {
                    "conversation_history": st.session_state.messages[-10:],  # Send last 10 messages for context
                    "user_preferences": {
                        "theme": st.session_state.theme,
                        "font_size": st.session_state.font_size
                    }
                }
            }
            
            # Get bot response
            response = fetch_bot_reply(st.session_state.backend_url, payload)
            
            # Add bot response to chat
            add_message(
                role="assistant",
                content=response.get("content", "I'm not sure how to respond to that."),
                title=response.get("title", "Response"),
                suggested_questions=response.get("suggested_questions", []),
                related_topics=response.get("related_topics", []),
                is_error=response.get("is_error", False)
            )
            
        except Exception as e:
            error_msg = f"An error occurred: {str(e)}"
            st.error(error_msg)
            add_message(
                role="assistant",
                content=error_msg,
                title="Error",
                is_error=True
            )
    
    # Reset processing state and clear input
    st.session_state.is_processing = False
    st.session_state.user_input = ""

# ------------------------------
# Main Application
# ------------------------------

def main():
    """Main application entry point."""
    # Initialize session state
    init_session_state()
    
    # Configure page
    st.set_page_config(
        page_title=APP_TITLE,
        page_icon="🏥",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    
    # Initialize chat interface
    if "chat_interface" not in st.session_state:
        st.session_state.chat_interface = ChatInterface()
    
    # Sidebar
    with st.sidebar:
        st.subheader("Settings")
        
        # Backend URL input
        backend_url = st.text_input(
            label="Backend URL",
            value=st.session_state.backend_url,
            help="Django endpoint for health Q&A (POST JSON: {message: str}).",
            placeholder="http://127.0.0.1:8000/api/chat/",
        )
        st.session_state.backend_url = backend_url.strip() or DEFAULT_BACKEND_URL

        st.caption("💡 Tip: Set WEBBOT_BACKEND_URL env var to change default.")
        st.caption("🤖 If Ollama is running locally, answers will use a free local LLM.")
        
        st.divider()
        
        # Emergency notice
        st.subheader("🚨 Emergency Notice")
        st.warning(
            "**This is not a substitute for professional medical advice.** "
            "For emergencies, call your local emergency number immediately."
        )
        
        # Appearance settings
        st.divider()
        st.subheader("Appearance")
        
        # Theme selector
        theme_col1, theme_col2 = st.columns(2)
        with theme_col1:
            st.session_state.theme = st.radio(
                "Theme",
                options=["Light", "Dark"],
                index=1 if st.session_state.theme == "Dark" else 0,
                key="theme_selector"
            )
        
        # Font size slider
        with theme_col2:
            st.session_state.font_size = st.slider(
                "Font size",
                min_value=12,
                max_value=22,
                value=int(st.session_state.font_size),
                key="font_size_slider"
            )
        
        # Clear chat button
        st.divider()
        if st.button("🔄 New Chat", use_container_width=True, key="new_chat_btn"):
            clear_conversation()
            st.rerun()
        
        # Health topics
        st.divider()
        st.subheader("📚 Health Topics")
        
        # Display health topics in a scrollable container
        with st.container():
            cols = st.columns(2)
            for i, topic in enumerate(HEALTH_TOPICS):
                with cols[i % 2]:
                    if st.button(
                        topic,
                        key=f"topic_{i}",
                        use_container_width=True,
                        help=f"Ask about {topic}",
                        on_click=handle_quick_question,
                        args=(f"Tell me about {topic}",)
                    ):
                        pass  # Handled by the callback
        
        # Emergency quick access
        st.divider()
        st.subheader("🚨 Emergency Quick Access")
        
        # Display emergency buttons in a grid
        for i in range(0, len(EMERGENCY_ACTIONS), 2):
            cols = st.columns(2)
            for j, action in enumerate(EMERGENCY_ACTIONS[i:i+2]):
                with cols[j]:
                    if st.button(
                        action["label"],
                        key=f"emergency_{i+j}",
                        use_container_width=True,
                        type="secondary",
                        on_click=handle_emergency_query,
                        args=(action["query"],)
                    ):
                        pass  # Handled by the callback
    
    # Main content area
    st.title(APP_TITLE)
    st.caption(APP_DESCRIPTION)
    
    # Display chat messages
    st.session_state.chat_interface.display_chat_messages()
    
    # Display quick questions if no messages yet
    if not st.session_state.messages:
        st.session_state.chat_interface.display_quick_questions(
            st.session_state.quick_questions,
            on_click=handle_quick_question
        )
    
    # Display health tips
    st.session_state.chat_interface.display_health_tips(HEALTH_TIPS)
    
    # Emergency buttons
    st.session_state.chat_interface.display_emergency_buttons(
        [{"emoji": e["label"][0], "label": e["label"][2:], "query": e["query"]} for e in EMERGENCY_ACTIONS],
        on_click=handle_emergency_query
    )
    
    # User input
    user_input = st.chat_input("Ask me about health...", key="user_input")
    
    # Process user input
    if user_input:
        st.session_state.user_input = user_input
        process_user_input()
        st.rerun()
    
    # Process any pending actions
    if "prefill" in st.session_state:
        st.session_state.user_input = st.session_state.prefill
        del st.session_state.prefill
        st.rerun()
    
    # Add some spacing at the bottom
    st.markdown("<br>" * 5, unsafe_allow_html=True)

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        st.error(f"An unexpected error occurred: {str(e)}")
        st.error("Please refresh the page and try again.")
        if st.button("Clear Session"):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()
