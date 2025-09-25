import os
import time
from typing import Dict, List, Optional, Any

import requests
import streamlit as st
from dotenv import load_dotenv

# Import the ChatInterface component
from ui.components.chat_interface import ChatInterface

# ------------------------------
# Environment & Defaults
# ------------------------------
load_dotenv()

DEFAULT_BACKEND_URL = os.getenv("WEBBOT_BACKEND_URL", "http://127.0.0.1:8000/api/chat/")
APP_TITLE = os.getenv("WEBBOT_APP_TITLE", "🏥 Medical Health Assistant")
APP_DESCRIPTION = os.getenv(
    "WEBBOT_APP_DESCRIPTION",
    "Your AI-powered health assistant for reliable medical information and guidance",
)

def fetch_bot_reply(
    backend_url: str,
    payload: Dict[str, Any],
    timeout_seconds: int = 60,
) -> Dict[str, Any]:
    """Send the user message to the backend and return the enhanced response."""
    try:
        response = requests.post(
            backend_url,
            json=payload,
            timeout=timeout_seconds,
            headers={"Content-Type": "application/json"},
        )
        response.raise_for_status()
        data = response.json()
        
        # Handle both old and new API response formats
        if isinstance(data, dict) and "reply" in data:
            return {
                "content": data.get("reply", "I'm sorry, I couldn't process that request."),
                "suggestions": data.get("suggestions", []),
                "urgency": data.get("urgency", "normal"),
                "type": "enhanced"
            }
        else:
            # Legacy format
            return {
                "content": data.get("message", data.get("reply", "I'm sorry, I couldn't process that request.")),
                "suggestions": [],
                "urgency": "normal",
                "type": "legacy"
            }
    except requests.exceptions.RequestException as e:
        st.error(f"Error connecting to backend: {str(e)}")
        return {
            "content": "I'm having trouble connecting to the server. Please try again later.",
            "suggestions": [],
            "urgency": "normal",
            "type": "error"
        }

def render_streamed_text(text: str, delay_seconds: float = 0.015):
    """Render text with a simple streaming/typing effect."""
    import time
    from streamlit import empty

    container = empty()
    current_text = ""
    for char in text:
        current_text += char
        container.markdown(current_text)
        time.sleep(delay_seconds)

def init_session_state():
    """Initialize the session state variables."""
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "backend_url" not in st.session_state:
        st.session_state.backend_url = DEFAULT_BACKEND_URL
    if "context_blobs" not in st.session_state:
        st.session_state.context_blobs = []
    if "prefill" not in st.session_state:
        st.session_state.prefill = ""
    if "theme" not in st.session_state:
        st.session_state.theme = "Light"
    if "font_size" not in st.session_state:
        st.session_state.font_size = 16

def add_message(role: str, content: str):
    """Add a message to the chat history."""
    st.session_state.messages.append({"role": role, "content": content})

def clear_conversation():
    """Clear the conversation history."""
    st.session_state.messages = []
    st.session_state.context_blobs = []

# ------------------------------
# Page Configuration
# ------------------------------
st.set_page_config(
    page_title=APP_TITLE,
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Initialize session state
init_session_state()

# Sidebar with settings and navigation
with st.sidebar:
    st.subheader("Settings")
    backend_url = st.text_input(
        label="Backend URL",
        value=st.session_state.backend_url,
        help="Django endpoint for health Q&A (POST JSON: {message: str}).",
        placeholder="http://127.0.0.1:8000/api/chat/",
    )
    st.session_state.backend_url = backend_url.strip() or DEFAULT_BACKEND_URL
    
    st.caption("💡 Tip: The backend should accept POST requests with a JSON body like {\"message\": \"your question\"}")

    st.divider()
    
    # Theme and font size controls
    col1, col2 = st.columns(2)
    with col1:
        st.selectbox(
            "Theme",
            ["Light", "Dark"],
            index=0 if st.session_state.theme == "Light" else 1,
            key="theme_selector",
            on_change=lambda: setattr(st.session_state, "theme", st.session_state.theme_selector),
        )
    with col2:
        st.selectbox(
            "Font Size",
            [14, 16, 18, 20],
            index=[14, 16, 18, 20].index(st.session_state.font_size) if st.session_state.font_size in [14, 16, 18, 20] else 1,
            key="font_selector",
            on_change=lambda: setattr(st.session_state, "font_size", st.session_state.font_selector),
        )
    
    st.divider()
    
    # Emergency contacts section
    if st.button("🚨 Emergency Contacts", use_container_width=True, type="primary"):
        st.session_state.show_emergency = True
    
    if st.button("🔄 New Chat", use_container_width=True):
        clear_conversation()

# ------------------------------
# Main Content
# ------------------------------
st.title(APP_TITLE)
st.caption(APP_DESCRIPTION)

# Initialize chat interface
chat_interface = ChatInterface()

# Display emergency section if needed
if st.session_state.get('show_emergency', False):
    # Display emergency buttons
    chat_interface.display_emergency_buttons()
    if st.button("← Back to Chat", use_container_width=True):
        st.session_state.show_emergency = False
        st.rerun()
else:
    # Display chat messages
    chat_interface.display_chat_messages()
    
    # Quick questions section removed per user request
    # Users can directly type their questions in the chat input
    
    # Get user input with enhanced placeholder
    user_input = chat_interface.get_user_input("💬 Ask Dr. HealthBot anything about your health...")
    
    # Process user input
    if user_input:
        # Add user message to chat
        chat_interface.add_message("user", user_input)
        
        # Show dynamic typing indicator based on query type
        if any(word in user_input.lower() for word in ['emergency', 'urgent', 'severe', 'critical']):
            spinner_text = "🚨 Analyzing urgent health concern..."
        elif any(word in user_input.lower() for word in ['pain', 'hurt', 'ache', 'sore']):
            spinner_text = "🩺 Assessing your symptoms..."
        elif any(word in user_input.lower() for word in ['treatment', 'medicine', 'medication']):
            spinner_text = "💊 Researching treatment options..."
        elif any(word in user_input.lower() for word in ['prevent', 'prevention', 'avoid']):
            spinner_text = "🛡️ Finding prevention strategies..."
        else:
            spinner_text = "🤔 Dr. HealthBot is thinking..."
        
        with st.spinner(spinner_text):
            try:
                # Prepare enhanced payload with conversation history
                conversation_history = []
                if "messages" in st.session_state and len(st.session_state.messages) > 1:
                    # Get last few exchanges for context
                    messages = st.session_state.messages[-6:]  # Last 6 messages (3 exchanges)
                    for i in range(0, len(messages), 2):
                        if i + 1 < len(messages):
                            conversation_history.append({
                                "user": messages[i].get("content", ""),
                                "assistant": messages[i + 1].get("content", "")
                            })
                
                payload = {
                    "message": user_input,
                    "conversation_history": conversation_history
                }
                
                # Show progress indicator
                progress_bar = st.progress(0)
                status_text = st.empty()
                
                status_text.text("🔍 Analyzing your question...")
                progress_bar.progress(25)
                
                # Get enhanced response from backend
                status_text.text("🧠 Consulting medical knowledge...")
                progress_bar.progress(50)
                
                response_data = fetch_bot_reply(st.session_state.backend_url, payload)
                
                status_text.text("✨ Preparing personalized response...")
                progress_bar.progress(75)
                
                # Clear progress indicators
                progress_bar.progress(100)
                status_text.empty()
                progress_bar.empty()
                
                # Format the response for the chat interface
                formatted_response = {
                    "content": response_data["content"],
                    "type": "enhanced" if response_data["urgency"] == "high" else "info",
                    "suggestions": response_data.get("suggestions", []),
                    "urgency": response_data.get("urgency", "normal")
                }
                
                # Add assistant response to chat history
                chat_interface.add_message("assistant", response_data["content"])
                
                # Display the formatted response
                chat_interface.display_response(formatted_response)
                
                # Display suggestions if available
                if response_data.get("suggestions"):
                    st.markdown("### 💡 You might also want to ask:")
                    cols = st.columns(min(len(response_data["suggestions"]), 2))
                    for i, suggestion in enumerate(response_data["suggestions"][:4]):
                        col_idx = i % 2
                        if cols[col_idx].button(f"💬 {suggestion}", key=f"suggestion_{i}"):
                            st.session_state.prefill = suggestion
                            st.rerun()
                
                # Trigger rerun to show the new messages
                st.rerun()
                
            except Exception as e:
                st.error(f"Error getting response: {str(e)}")
                chat_interface.add_message("assistant", "I'm sorry, I encountered an error processing your request. Please try again later.")

# Add some spacing at the bottom
st.markdown("<br><br>", unsafe_allow_html=True)
