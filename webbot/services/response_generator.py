from typing import Dict, List, Optional
from pathlib import Path
import re
from datetime import datetime

class ResponseGenerator:
    def __init__(self, knowledge_graph, intent_recognizer):
        self.knowledge_graph = knowledge_graph
        self.intent_recognizer = intent_recognizer
        self.conversation_history = []
    
    def generate_response(self, user_input: str) -> Dict:
        """Generate a response based on user input and conversation context."""
        # Analyze the user's input
        analysis = self.intent_recognizer.analyze_question(user_input)
        
        # Handle emergency case immediately
        if analysis.get('is_emergency', False):
            return self._generate_emergency_response()
        
        # Search for relevant knowledge
        search_query = self._build_search_query(user_input, analysis)
        search_results = self.knowledge_graph.search(search_query)
        
        # Generate response based on analysis and search results
        response = self._format_response(
            user_input=user_input,
            analysis=analysis,
            search_results=search_results
        )
        
        # Update conversation history
        self._update_conversation_history(user_input, response)
        
        return response
    
    def _build_search_query(self, user_input: str, analysis: Dict) -> str:
        """Build an effective search query from user input and analysis."""
        # Start with the original input
        query_terms = [user_input]
        
        # Add medical terms if any were identified
        if analysis.get('medical_terms'):
            query_terms.extend(analysis['medical_terms'])
        
        # Add intent-related terms
        if 'symptom' in analysis.get('intents', []):
            query_terms.append('symptoms')
        if 'treatment' in analysis.get('intents', []):
            query_terms.append('treatment')
        
        # Join terms and clean up
        query = ' '.join(term for term in query_terms if term)
        return self._clean_query(query)
    
    def _clean_query(self, query: str) -> str:
        """Clean and normalize the search query."""
        # Remove common words and punctuation
        stop_words = {'what', 'how', 'when', 'where', 'why', 'the', 'a', 'an', 'is', 'are', 'do', 'does'}
        words = [word for word in re.findall(r'\b\w+\b', query.lower()) 
                if word not in stop_words and len(word) > 2]
        return ' '.join(words)
    
    def _format_response(self, user_input: str, analysis: Dict, search_results: List[Dict]) -> Dict:
        """Format the response based on the analysis and search results."""
        # Handle common symptom queries with direct responses
        symptom_responses = {
            'headache': {
                'title': '🤕 Headache Relief',
                'content': """
                # Headache Relief Information
                
                ## Common Causes:
                - Tension or stress
                - Dehydration
                - Lack of sleep
                - Eye strain
                - Caffeine withdrawal
                
                ## Self-Care Tips:
                1. Drink plenty of water
                2. Rest in a quiet, dark room
                3. Apply a cold compress to your forehead
                4. Gently massage your neck and shoulders
                5. Try over-the-counter pain relief (if appropriate for you)
                
                ## When to Seek Medical Attention:
                - Severe, sudden headache (thunderclap headache)
                - Headache with fever, stiff neck, or rash
                - Head injury followed by headache
                - Worsening pain despite treatment
                - Headache with confusion, fainting, or vision changes
                
                *Note: If your headache is severe or persistent, please consult a healthcare professional.*
                """,
                'suggested_questions': [
                    "What are natural remedies for headaches?",
                    "When should I worry about a headache?",
                    "What medications help with headaches?"
                ]
            }
        }
        
        # Check if the query matches any common symptoms
        user_input_lower = user_input.lower()
        for symptom, response in symptom_responses.items():
            if symptom in user_input_lower:
                return response
        
        # Fall back to knowledge base search
        if not search_results:
            return {
                'title': "I'm here to help",
                'content': "I'll look up information about that for you. Could you provide a few more details about your concern?",
                'suggested_questions': [
                    "What are common symptoms of the flu?",
                    "How can I improve my sleep quality?",
                    "What foods help with digestion?"
                ]
            }
        
        # Get the most relevant result
        best_match = search_results[0]
        
        # Format the response
        return {
            'title': best_match['title'],
            'content': self._format_content(best_match['content'], analysis),
            'related_topics': [r['title'] for r in search_results[1:4]],
            'suggested_questions': self._generate_follow_ups(user_input, analysis)
        }
    
    def _format_content(self, content: str, analysis: Dict) -> str:
        """Format the content based on the user's intent."""
        # This is a simplified version - in a real app, you'd want more sophisticated formatting
        lines = content.split('\n')
        formatted_lines = []
        
        # Find relevant sections based on intent
        current_section = None
        for line in lines:
            if line.startswith('## '):
                current_section = line.lower()
                
            # Include sections based on intent
            if any(intent in current_section for intent in analysis.get('intents', [])) or \
               not analysis.get('intents') or line.startswith('#'):
                formatted_lines.append(line)
        return '\n'.join(formatted_lines) if formatted_lines else content
    
    def _generate_follow_ups(self, user_input: str, analysis: Dict) -> List[str]:
        """Generate relevant follow-up questions."""
        follow_ups = []
        user_input_lower = user_input.lower()
        
        # Symptom-specific follow-ups
        if 'headache' in user_input_lower:
            return [
                "What are natural remedies for headaches?",
                "When should I worry about a headache?",
                "What medications help with headaches?"
            ]
            
        # General symptom follow-ups
        if 'symptom' in analysis.get('intents', []):
            follow_ups.extend([
                f"What causes {user_input}?",
                f"How is {user_input} treated?",
                f"When should I see a doctor about {user_input}?",
                f"Are there home remedies for {user_input}?"
            ])
        # Treatment follow-ups
        elif 'treatment' in analysis.get('intents', []):
            follow_ups.extend([
                f"What are the side effects of {user_input}?",
                f"Are there natural alternatives to {user_input}?",
                f"How effective is {user_input}?",
                f"What's the dosage for {user_input}?"
            ])
        
        # Add general health questions if we don't have enough
        health_topics = [
            "How can I improve my sleep quality?",
            "What are signs of dehydration?",
            "How to manage stress and anxiety?",
            "What are the symptoms of COVID-19?",
            "How to boost immune system naturally?"
        ]
        
        # Ensure we have exactly 3 unique follow-up questions
        unique_follow_ups = list(dict.fromkeys(follow_ups))
        while len(unique_follow_ups) < 3 and health_topics:
            topic = health_topics.pop(0)
            if topic not in unique_follow_ups:
                unique_follow_ups.append(topic)
        
        return unique_follow_ups[:3]  # Remove duplicates
    
    def _update_conversation_history(self, user_input: str, response: Dict):
        """Update the conversation history."""
        self.conversation_history.append({
            'timestamp': datetime.now().isoformat(),
            'user_input': user_input,
            'response': response,
            'context': {
                'intents': self.intent_recognizer.analyze_question(user_input).get('intents', []),
                'medical_terms': self.intent_recognizer.analyze_question(user_input).get('medical_terms', [])
            }
        })
    
    def _generate_emergency_response(self) -> Dict:
        """Generate a response for emergency situations."""
        return {
            'title': '🚨 Emergency Assistance',
            'content': """
            # Emergency Medical Assistance
            
            **Please call your local emergency number immediately.**
            
            If you're experiencing a medical emergency, please:
            
            1. Call your local emergency number (911, 999, 112, etc.)
            2. Stay on the line and follow their instructions
            3. Don't drive yourself to the hospital if you're in severe condition
            
            This is an automated response. For immediate medical attention, please contact emergency services.
            """,
            'is_emergency': True
        }

# Example usage
if __name__ == "__main__":
    from nlp.intent_recognizer import MedicalIntentRecognizer
    from knowledge.graph_db import MedicalKnowledgeGraph
    
    # Initialize components
    intent_recognizer = MedicalIntentRecognizer()
    knowledge_graph = MedicalKnowledgeGraph("kb")
    
    # Create response generator
    response_gen = ResponseGenerator(knowledge_graph, intent_recognizer)
    
    # Test some queries
    test_queries = [
        "What are the symptoms of diabetes?",
        "I have a severe headache and chest pain",
        "How do you treat high blood pressure?"
    ]
    
    for query in test_queries:
        print(f"\n{'='*50}")
        print(f"QUERY: {query}")
        response = response_gen.generate_response(query)
        print(f"TITLE: {response['title']}")
        print(f"CONTENT: {response['content'][:200]}...")
