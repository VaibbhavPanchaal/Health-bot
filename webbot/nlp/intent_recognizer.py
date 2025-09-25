import spacy
import re
from typing import Dict, List, Tuple

class MedicalIntentRecognizer:
    def __init__(self):
        self.nlp = spacy.load("en_core_web_sm")
        self.medical_terms = self._load_medical_terms()
        
    def _load_medical_terms(self) -> Dict[str, List[str]]:
        """Load medical terms and their variations."""
        return {
            'symptom': ['symptom', 'sign', 'indication', 'manifestation'],
            'treatment': ['treat', 'cure', 'therapy', 'medication', 'medicine'],
            'cause': ['cause', 'reason', 'why', 'how do you get'],
            'prevention': ['prevent', 'avoid', 'stop', 'protection'],
            'diagnosis': ['diagnose', 'test', 'identify', 'recognize'],
            'emergency': ['emergency', 'urgent', 'immediately', '911', '999']
        }
    
    def analyze_question(self, question: str) -> Dict:
        """Analyze the user's question and extract intents and entities."""
        doc = self.nlp(question.lower())
        
        # Initialize result
        result = {
            'intents': [],
            'entities': [],
            'is_emergency': False,
            'medical_terms': []
        }
        
        # Check for emergency
        if any(token.text in question.lower() for token in doc if token.text in self.medical_terms['emergency']):
            result['is_emergency'] = True
            result['intents'].append('emergency')
            return result
        
        # Extract intents
        for intent, terms in self.medical_terms.items():
            if any(term in question.lower() for term in terms):
                result['intents'].append(intent)
        
        # Extract medical entities (simple version)
        for chunk in doc.noun_chunks:
            if any(term in chunk.text for terms in self.medical_terms.values() for term in terms):
                result['medical_terms'].append(chunk.text)
        
        return result

# Example usage
if __name__ == "__main__":
    recognizer = MedicalIntentRecognizer()
    test_questions = [
        "What are the symptoms of diabetes?",
        "How can I prevent heart disease?",
        "I need emergency help with chest pain!"
    ]
    
    for q in test_questions:
        print(f"\nQuestion: {q}")
        print("Analysis:", recognizer.analyze_question(q))
