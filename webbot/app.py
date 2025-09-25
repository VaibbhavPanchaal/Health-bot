import os
import sys
from pathlib import Path
import streamlit as st

# Set page config at the very top (before any other Streamlit commands)
st.set_page_config(
    page_title="Health Assistant",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Add the project root to the Python path
project_root = str(Path(__file__).parent.absolute())
if project_root not in sys.path:
    sys.path.append(project_root)

from ui.components.chat_interface import ChatInterface
from services.response_generator import ResponseGenerator
from knowledge.graph_db import MedicalKnowledgeGraph
from nlp.intent_recognizer import MedicalIntentRecognizer

class HealthAssistantApp:
    def __init__(self):
        """Initialize the Health Assistant application."""
        self.chat_ui = ChatInterface()
        self._initialize_components()
        self._setup_sidebar()
    
    def _initialize_components(self):
        """Initialize the core components with error handling."""
        try:
            # Initialize NLP components
            self.intent_recognizer = MedicalIntentRecognizer()
            
            # Initialize knowledge base
            kb_path = os.path.join(project_root, "kb")
            self.knowledge_graph = MedicalKnowledgeGraph(kb_path)
            
            # Initialize response generator
            self.response_generator = ResponseGenerator(
                knowledge_graph=self.knowledge_graph,
                intent_recognizer=self.intent_recognizer
            )
            
        except Exception as e:
            st.error(f"Failed to initialize components: {str(e)}")
            st.stop()
    
    def _setup_sidebar(self):
        """Setup the sidebar with quick actions and health tips."""
        with st.sidebar:
            st.title("Health Assistant")
            
            # Quick health questions
            quick_questions = [
                "What are the symptoms of COVID-19?",
                "How to manage stress and anxiety?",
                "What's a healthy diet plan?",
                "How much exercise do I need?",
                "What are the warning signs of a heart attack?"
            ]
            
            self.chat_ui.display_quick_questions(
                questions=quick_questions,
                on_click=self._handle_quick_question
            )
            
            st.markdown("---")
            
            # Health tips
            health_tips = [
                "Stay hydrated - drink at least 8 glasses of water daily",
                "Aim for 7-9 hours of quality sleep each night",
                "Take short breaks every hour if you sit for long periods"
            ]
            self.chat_ui.display_health_tips(health_tips)
            
            st.markdown("---")
            
            # Emergency contacts
            emergency_contacts = [
                {"emoji": "📞", "label": "Emergency Services", "query": "emergency services"},
                {"emoji": "🏥", "label": "Nearest Hospital", "query": "nearest hospital"},
                {"emoji": "💊", "label": "Poison Control", "query": "poison control"}
            ]
            self.chat_ui.display_emergency_buttons(
                emergencies=emergency_contacts,
                on_click=self._handle_emergency
            )
    
    def _handle_quick_question(self, question: str):
        """Handle quick question button clicks."""
        st.session_state.user_input = question
        st.rerun()
    
    def _handle_emergency(self, emergency_type: str):
        """Handle emergency button clicks."""
        response = self.response_generator.generate_response(f"Emergency: {emergency_type}")
        self.chat_ui.add_message("assistant", response["content"])
    
    def _process_user_input(self, user_input: str):
        """Process user input and generate a response."""
        try:
            # Add user message to chat
            self.chat_ui.add_message("user", user_input)
            
            # Generate response
            response = self.response_generator.generate_response(user_input)
            
            # Display response
            self.chat_ui.display_response(response)
            
            # Add to conversation history
            st.session_state.conversation_history.append({
                "user_input": user_input,
                "response": response
            })
            
        except Exception as e:
            st.error(f"An error occurred: {str(e)}")
    
    def run(self):
        """Run the main application loop."""
        # Display chat messages
        self.chat_ui.display_chat_messages()
        
        # Get user input
        if user_input := self.chat_ui.get_user_input():
            self._process_user_input(user_input)
            st.rerun()

def main():
    """Main entry point for the application."""
    try:
        app = HealthAssistantApp()
        app.run()
    except Exception as e:
        st.error(f"Application error: {str(e)}")
        st.stop()

if __name__ == "__main__":
    main()
