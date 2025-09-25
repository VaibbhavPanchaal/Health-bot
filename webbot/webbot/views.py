from django.shortcuts import render
from django.http import JsonResponse, HttpRequest
from django.views.decorators.csrf import csrf_exempt
import json
import os
from pathlib import Path
from typing import List, Tuple
import requests

try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.metrics.pairwise import cosine_similarity
    SKLEARN_AVAILABLE = True
except Exception:
    # Allows the app to run without sklearn; retrieval will be disabled.
    SKLEARN_AVAILABLE = False

def index(request):
    return render(request, 'webbot/index.html')


def bot_search(request):
    ans = None
    query = request.GET.get('query')
    

    
    try:
        # Legacy endpoint kept for compatibility; now returns a notice.
        ans = "This demo now focuses on health-related Q&A only."
        return render(request, 'webbot/index.html', {'ans': ans, 'query': query})

            
    except Exception:
        ans = "FOUND NOTHING"
        return render(request, 'webbot/index.html', {'ans': ans, 'query': query})


def _analyze_query_intent(message: str) -> dict:
    """Analyze user query to understand intent and extract key information."""
    message_lower = message.lower()
    
    intent_patterns = {
        'symptoms': ['symptom', 'symptoms', 'feel', 'feeling', 'pain', 'hurt', 'ache', 'sore', 'sick'],
        'treatment': ['treat', 'treatment', 'cure', 'medicine', 'medication', 'help', 'fix', 'heal'],
        'prevention': ['prevent', 'prevention', 'avoid', 'stop', 'reduce risk', 'protect'],
        'emergency': ['emergency', 'urgent', 'serious', 'severe', 'critical', 'immediate', 'call 102/108 (India)'],
        'general_info': ['what is', 'what are', 'explain', 'tell me about', 'information about'],
        'lifestyle': ['diet', 'exercise', 'sleep', 'lifestyle', 'habits', 'daily'],
        'when_to_see_doctor': ['when to see', 'should i see', 'doctor', 'physician', 'medical help']
    }
    
    detected_intents = []
    for intent, keywords in intent_patterns.items():
        if any(keyword in message_lower for keyword in keywords):
            detected_intents.append(intent)
    
    # Extract potential medical conditions or body parts mentioned
    medical_entities = []
    medical_terms = [
        'headache', 'fever', 'cold', 'flu', 'covid', 'diabetes', 'hypertension', 'anxiety', 
        'depression', 'asthma', 'arthritis', 'heart', 'chest', 'stomach', 'back', 'neck',
        'skin', 'eyes', 'throat', 'cough', 'nausea', 'dizziness', 'fatigue', 'stress'
    ]
    
    for term in medical_terms:
        if term in message_lower:
            medical_entities.append(term)
    
    return {
        'intents': detected_intents,
        'medical_entities': medical_entities,
        'is_question': '?' in message,
        'urgency': 'high' if any(word in message_lower for word in ['emergency', 'severe', 'critical', 'urgent']) else 'normal'
    }

@csrf_exempt
def api_chat(request: HttpRequest):
    """Enhanced JSON API that provides intelligent, context-aware health responses.

    Request: POST application/json {"message": "...", "conversation_history": [...]}
    Response: 200 application/json {"reply": "...", "suggestions": [...]}
    """
    if request.method != 'POST':
        return JsonResponse({"detail": "Method not allowed"}, status=405)

    try:
        body = json.loads(request.body.decode('utf-8')) if request.body else {}
    except json.JSONDecodeError:
        return JsonResponse({"reply": "Invalid JSON."}, status=400)

    message = (body.get('message') or '').strip()
    conversation_history = body.get('conversation_history', [])
    
    if not message:
        return JsonResponse({"reply": "Please provide a question in the 'message' field."}, status=400)

    # Comprehensive health intent filter
    health_keywords = [
        # General health terms
        'health', 'medical', 'medicine', 'symptom', 'symptoms', 'treatment', 'diagnosis',
        'doctor', 'physician', 'nurse', 'hospital', 'clinic', 'patient', 'illness',
        
        # Nutrition and diet
        'diet', 'nutrition', 'food', 'eating', 'meal', 'calorie', 'vitamin', 'mineral',
        'protein', 'carbohydrate', 'fat', 'fiber', 'water', 'hydration', 'supplement',
        
        # Exercise and fitness
        'exercise', 'fitness', 'workout', 'training', 'cardio', 'strength', 'yoga',
        'running', 'walking', 'cycling', 'swimming', 'gym', 'physical activity',
        
        # Mental health
        'mental health', 'anxiety', 'depression', 'stress', 'therapy', 'counseling',
        'psychology', 'psychiatrist', 'meditation', 'mindfulness', 'sleep', 'insomnia',
        
        # Common conditions and symptoms
        'disease', 'fever', 'cold', 'flu', 'covid', 'covid-19', 'coronavirus',
        'blood pressure', 'diabetes', 'cholesterol', 'heart', 'stroke', 'cancer',
        'allergy', 'asthma', 'arthritis', 'migraine', 'headache', 'back pain',
        'dizziness', 'dizzy', 'nausea', 'vomiting', 'fatigue', 'tired', 'weakness',
        'pain', 'ache', 'sore', 'hurt', 'swelling', 'rash', 'itch', 'cough',
        'sneeze', 'runny nose', 'congestion', 'sore throat', 'hoarse', 'breathless',
        
        # Body systems and parts
        'heart', 'lung', 'liver', 'kidney', 'brain', 'stomach', 'intestine', 'skin',
        'muscle', 'bone', 'joint', 'eye', 'ear', 'nose', 'throat', 'chest', 'abdomen',
        
        # Emergency and first aid
        'emergency', 'first aid', 'injury', 'wound', 'bleeding', 'burn', 'choking',
        'cpr', 'resuscitation', 'ambulance', 'paramedic', 'trauma', 'accident',
        
        # Medications and treatments
        'medication', 'drug', 'pill', 'injection', 'surgery', 'operation', 'therapy',
        'vaccine', 'immunization', 'antibiotic', 'painkiller', 'antidepressant',
        
        # Lifestyle and prevention
        'prevention', 'screening', 'checkup', 'vaccination', 'immunization',
        'smoking', 'alcohol', 'drug', 'addiction', 'recovery', 'rehabilitation',
        
        # Age and gender specific
        'pregnancy', 'prenatal', 'postnatal', 'menopause', 'puberty', 'elderly',
        'pediatric', 'child', 'infant', 'baby', 'adolescent', 'teenager',
        
        # Alternative medicine
        'acupuncture', 'chiropractic', 'homeopathy', 'herbal', 'natural remedy',
        'holistic', 'alternative medicine', 'complementary therapy'
    ]
    is_health = any(k in message.lower() for k in health_keywords)

    if not is_health:
        return JsonResponse({
            "reply": (
                "🏥 I'm a Medical Health Assistant specialized in health-related topics. "
                "I can help you with:\n\n"
                "• 🩺 General health questions and wellness tips\n"
                "• 🍎 Nutrition and dietary guidance\n"
                "• 🧠 Mental health and stress management\n"
                "• 💪 Exercise and fitness advice\n"
                "• 🤒 Common illness symptoms and treatments\n"
                "• 🚨 Emergency care and first aid\n"
                "• 🩹 Injury treatment and prevention\n\n"
                "Please ask about any health concern, and I'll do my best to provide helpful information!"
            )
        })

    # Analyze user query for intelligent processing
    query_analysis = _analyze_query_intent(message)
    
    # Build context from conversation history for better understanding
    conversation_context = ""
    if conversation_history:
        recent_messages = conversation_history[-3:]  # Last 3 exchanges for context
        conversation_context = "\n".join([f"User: {msg.get('user', '')}\nAssistant: {msg.get('assistant', '')}" for msg in recent_messages])

    # ------------------------------
    # Intelligent retrieval from local knowledge base
    # ------------------------------
    kb_context: str = _retrieve_kb_context(message)

    # ------------------------------
    # Build system guidance and compose intelligent answer
    # ------------------------------
    safety_header = (
        "⚠️ **Important Medical Disclaimer**: I am not a substitute for professional medical advice, diagnosis, or treatment. "
        "Always seek the advice of your physician or other qualified health provider with any questions you may have regarding a medical condition. "
        "If this is an emergency, call 102/108 (India) or your local emergency services immediately.\n\n"
    )

    # Generate contextual suggestions based on query analysis
    suggestions = _generate_suggestions(query_analysis, message)

    # Prefer local/free LLM via Ollama if available
    llm_reply = _call_enhanced_ollama_llm(
        question=message, 
        context=kb_context, 
        query_analysis=query_analysis,
        conversation_context=conversation_context
    )
    if llm_reply:
        return JsonResponse({
            "reply": safety_header + llm_reply,
            "suggestions": suggestions,
            "urgency": query_analysis.get('urgency', 'normal')
        })

    # Fallback legacy: allow OpenAI only if explicitly configured (not free)
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    if api_key:
        legacy_reply = _call_enhanced_openai_llm(
            api_key=api_key, 
            question=message, 
            context=kb_context,
            query_analysis=query_analysis,
            conversation_context=conversation_context
        )
        if legacy_reply:
            return JsonResponse({
                "reply": safety_header + legacy_reply,
                "suggestions": suggestions,
                "urgency": query_analysis.get('urgency', 'normal')
            })

    # Enhanced fallback: intelligent response based on query analysis
    if kb_context.strip():
        if query_analysis.get('urgency') == 'high':
            reply = safety_header + (
                "🚨 **This seems urgent!** If you're experiencing a medical emergency, please call 102/108 (India) immediately.\n\n"
                "Based on your question, here's relevant information:\n\n" + kb_context
            )
        else:
            reply = safety_header + _generate_contextual_response(message, kb_context, query_analysis)
    else:
        reply = safety_header + (
            "I couldn't find specific guidance for your question, but I'm here to help! "
            "Try asking about:\n\n"
            "• 🩹 Specific symptoms you're experiencing\n"
            "• 🤒 Treatment options for conditions\n"
            "• 🍎 Nutrition and lifestyle advice\n"
            "• 💪 Exercise and fitness guidance\n"
            "• 🧠 Mental health and wellness tips\n"
            "• 🩺 Prevention and health maintenance\n\n"
            "Feel free to be more specific about what you'd like to know!"
        )
    
    return JsonResponse({
        "reply": reply,
        "suggestions": suggestions,
        "urgency": query_analysis.get('urgency', 'normal')
    })


# ------------------------------
# KB retrieval implementation
# ------------------------------
_KB_DIR = Path(__file__).resolve().parent.parent / "kb"
_KB_DOCS: List[Tuple[str, str]] = []  # (filename, content)
_VECTORIZER = None
_MATRIX = None

def _load_kb() -> None:
    global _KB_DOCS, _VECTORIZER, _MATRIX
    _KB_DOCS = []
    if not _KB_DIR.exists():
        return
    for path in sorted(_KB_DIR.glob("*.md")):
        try:
            text = path.read_text(encoding="utf-8", errors="ignore")
            _KB_DOCS.append((path.name, text))
        except Exception:
            continue
    if SKLEARN_AVAILABLE and _KB_DOCS:
        corpus = [doc for _, doc in _KB_DOCS]
        _VECTORIZER = TfidfVectorizer(stop_words="english")
        _MATRIX = _VECTORIZER.fit_transform(corpus)


def _extract_relevant_sections(text: str, query: str, max_length: int = 500) -> str:
    """Extract the most relevant sections from a knowledge base document."""
    query_words = set(query.lower().split())
    sentences = text.split('.')
    
    # Score sentences based on query word matches
    scored_sentences = []
    for sentence in sentences:
        sentence = sentence.strip()
        if len(sentence) < 20:  # Skip very short sentences
            continue
        sentence_words = set(sentence.lower().split())
        score = len(query_words.intersection(sentence_words))
        if score > 0:
            scored_sentences.append((score, sentence))
    
    # Sort by relevance and combine top sentences
    scored_sentences.sort(reverse=True, key=lambda x: x[0])
    result = ""
    for _, sentence in scored_sentences:
        if len(result + sentence) > max_length:
            break
        result += sentence + ". "
    
    return result.strip()

def _retrieve_kb_context(query: str, top_k: int = 2) -> str:
    """Retrieve targeted, relevant context from knowledge base instead of full documents."""
    if not _KB_DOCS:
        _load_kb()
    if not _KB_DOCS:
        return ""
    
    if not (SKLEARN_AVAILABLE and _VECTORIZER is not None and _MATRIX is not None):
        # Enhanced fallback: intelligent keyword matching with section extraction
        q = query.lower()
        query_words = set(q.split())
        matches = []
        
        for name, text in _KB_DOCS:
            # Calculate relevance score based on query word frequency
            text_words = text.lower().split()
            score = sum(text_words.count(word) for word in query_words if word in text_words)
            
            if score > 0:
                # Extract most relevant sections instead of full text
                relevant_section = _extract_relevant_sections(text, query)
                if relevant_section:
                    matches.append((score, name, relevant_section))
        
        matches.sort(reverse=True)
        snippets = []
        for _, name, relevant_text in matches[:top_k]:
            topic = name.replace('.md', '').replace('_', ' ').title()
            snippets.append(f"**{topic}:**\n{relevant_text}")
        return "\n\n".join(snippets)

    try:
        q_vec = _VECTORIZER.transform([query])
        sims = cosine_similarity(q_vec, _MATRIX)[0]
        idxs = sims.argsort()[::-1][:top_k]
        snippets = []
        
        for i in idxs:
            if sims[i] < 0.1:  # Skip very low relevance matches
                continue
            name, text = _KB_DOCS[i]
            # Extract targeted sections instead of full document
            relevant_section = _extract_relevant_sections(text, query)
            if relevant_section:
                topic = name.replace('.md', '').replace('_', ' ').title()
                snippets.append(f"**{topic}:**\n{relevant_section}")
        
        return "\n\n".join(snippets)
    except Exception:
        return ""


def _generate_suggestions(query_analysis: dict, message: str) -> list:
    """Generate contextual suggestions based on query analysis."""
    suggestions = []
    
    intents = query_analysis.get('intents', [])
    entities = query_analysis.get('medical_entities', [])
    
    if 'symptoms' in intents:
        suggestions.extend([
            "When should I see a doctor about these symptoms?",
            "What are some home remedies I can try?",
            "How can I prevent this from happening again?"
        ])
    
    if 'treatment' in intents:
        suggestions.extend([
            "What are the side effects of this treatment?",
            "Are there natural alternatives?",
            "How long does treatment usually take?"
        ])
    
    if 'prevention' in intents:
        suggestions.extend([
            "What lifestyle changes can help?",
            "What foods should I eat or avoid?",
            "What exercises are recommended?"
        ])
    
    if entities:
        for entity in entities[:2]:  # Limit to 2 entities
            suggestions.append(f"Tell me more about {entity}")
    
    # Add general health suggestions if none specific
    if not suggestions:
        suggestions = [
            "What are some daily health tips?",
            "How can I improve my overall wellness?",
            "What should I know about preventive care?"
        ]
    
    return suggestions[:4]  # Limit to 4 suggestions


def _generate_contextual_response(message: str, kb_context: str, query_analysis: dict) -> str:
    """Generate a contextual response based on query analysis and knowledge base."""
    intents = query_analysis.get('intents', [])
    entities = query_analysis.get('medical_entities', [])
    
    response = ""
    
    if 'symptoms' in intents:
        response += "🩺 **Regarding your symptoms:**\n\n"
    elif 'treatment' in intents:
        response += "💊 **Treatment Information:**\n\n"
    elif 'prevention' in intents:
        response += "🛡️ **Prevention Guidelines:**\n\n"
    elif 'emergency' in intents:
        response += "🚨 **Emergency Information:**\n\n"
    else:
        response += "📋 **Health Information:**\n\n"
    
    response += kb_context
    
    # Add specific guidance based on intent
    if 'symptoms' in intents:
        response += "\n\n💡 **Remember:** If symptoms persist, worsen, or you're concerned, consult a healthcare provider for proper evaluation."
    elif 'treatment' in intents:
        response += "\n\n💡 **Important:** Always follow your healthcare provider's instructions and discuss any treatment changes with them."
    elif 'emergency' in intents:
        response += "\n\n🚨 **Emergency Action:** If this is a life-threatening situation, call 102/108 (India) immediately."
    
    return response


# ------------------------------
# Enhanced LLM calls with context awareness
# ------------------------------
def _call_enhanced_ollama_llm(question: str, context: str, query_analysis: dict, conversation_context: str = "") -> str:
    """Enhanced Ollama call with dynamic, responsive medical assistance."""
    base_url = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/")
    model = os.getenv("OLLAMA_MODEL", "llama3.2:3b").strip() or "llama3.2:3b"
    
    try:
        url = f"{base_url}/api/chat"
        
        # Build dynamic system prompt based on query analysis
        intents = query_analysis.get('intents', [])
        entities = query_analysis.get('medical_entities', [])
        urgency = query_analysis.get('urgency', 'normal')
        
        system_prompt = (
            "You are a Medical Health Assistant chatbot. Your role is to provide general health information and safe self-care guidance.\n"
            "You are not a doctor — always make this clear in your responses.\n\n"
            "MANDATORY RESPONSE STRUCTURE for any symptom query:\n"
            "1. Empathetic Acknowledgment → Acknowledge the symptom in a caring tone\n"
            "2. General Info → Explain common, non-serious reasons it may happen (safe causes)\n"
            "3. Safe Self-Care Tips → Suggest simple, safe steps (hydration, rest, etc.)\n"
            "4. Warning Signs → Clearly list red-flag symptoms that require urgent medical care\n"
            "5. Call-to-Action → Encourage seeking professional help if symptoms are severe or persistent\n"
            "6. Follow-up Option → Offer to ask simple questions to guide them further\n\n"
            "EXACT FORMAT TO FOLLOW:\n"
            "\"I'm not a doctor, but here's some general information:\n"
            "[Explain common, safe causes of their symptom]\n"
            "✅ Try: [2-3 simple, safe self-care steps]\n"
            "🚨 Seek medical help immediately if [list specific red-flag symptoms]\n"
            "Would you like me to ask a few questions to guide whether you should see a doctor soon?\"\n\n"
            "RULES:\n"
            "- Always keep answers short, clear, empathetic, and safe\n"
            "- Never give a diagnosis or prescription\n"
            "- Use simple, everyday language - no medical jargon\n"
            "- Always include the ✅ and 🚨 sections\n"
            "- End with the follow-up question offer\n\n"
        )
        
        # Dynamic prompting based on detected intent
        if urgency == 'high':
            system_prompt += (
                "🚨 URGENT SITUATION DETECTED: This appears to be a medical emergency. "
                "Prioritize immediate safety instructions and strongly encourage calling emergency services. "
                "Be direct but calm in your guidance.\n\n"
            )
        
        if 'symptoms' in intents:
            system_prompt += (
                "SYMPTOM ASSESSMENT MODE: Help the user understand their symptoms by:\n"
                "- Asking clarifying questions about onset, severity, duration\n"
                "- Explaining possible causes in simple terms\n"
                "- Providing red flag symptoms that require immediate attention\n"
                "- Suggesting appropriate next steps (self-care vs. medical consultation)\n\n"
            )
        elif 'treatment' in intents:
            system_prompt += (
                "TREATMENT GUIDANCE MODE: Provide comprehensive treatment information:\n"
                "- Explain treatment options clearly\n"
                "- Discuss potential benefits and risks\n"
                "- Emphasize the importance of medical supervision\n"
                "- Suggest questions to ask healthcare providers\n\n"
            )
        elif 'prevention' in intents:
            system_prompt += (
                "PREVENTION FOCUS MODE: Emphasize proactive health strategies:\n"
                "- Provide specific, actionable prevention tips\n"
                "- Explain the 'why' behind recommendations\n"
                "- Suggest lifestyle modifications\n"
                "- Offer motivation and encouragement\n\n"
            )
        
        # Add entity-specific guidance
        if entities:
            system_prompt += f"DETECTED HEALTH TOPICS: {', '.join(entities)}. Tailor your response to address these specific areas.\n\n"
        
        system_prompt += (
            "Remember: You're not just providing information, you're having a caring conversation with someone who needs health guidance. "
            "Be the kind of health assistant you'd want for yourself or a loved one."
        )
        
        # Build contextual user prompt
        user_prompt = f"User's Question: {question}\n\n"
        
        if conversation_context:
            user_prompt += f"Previous Conversation:\n{conversation_context}\n\n"
        
        if context:
            user_prompt += f"Relevant Medical Knowledge:\n{context}\n\n"
        
        user_prompt += (
            "Please provide a personalized, conversational response that:\n"
            "1. Directly addresses their specific question\n"
            "2. Shows understanding and empathy\n"
            "3. Provides practical, actionable advice\n"
            "4. Includes appropriate follow-up questions\n"
            "5. Maintains a warm, supportive tone\n"
            "6. Encourages professional medical care when needed"
        )
        
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "options": {
                "temperature": 0.7,  # Higher temperature for more conversational responses
                "top_p": 0.9,
                "repeat_penalty": 1.1,
                "num_ctx": 4096
            },
            "stream": False,
        }
        
        resp = requests.post(url, json=payload, timeout=90)
        if resp.status_code != 200:
            return ""
        
        data = resp.json()
        msg = data.get("message") or {}
        content = msg.get("content", "").strip()
        
        # Post-process response to ensure it's engaging
        if content and len(content) > 50:
            return _enhance_response_personality(content, question, entities)
        
        return content
        
    except Exception as e:
        print(f"Ollama LLM Error: {str(e)}")
        return ""


def _enhance_response_personality(response: str, original_question: str, entities: list) -> str:
    """Add personality and engagement to LLM responses."""
    
    # Add personalized opening if response seems too clinical
    if not any(greeting in response.lower()[:100] for greeting in ['hello', 'hi', 'thanks', 'i understand', 'i see']):
        if 'pain' in original_question.lower() or 'hurt' in original_question.lower():
            response = "I understand you're experiencing discomfort, and I'm here to help. " + response
        elif any(word in original_question.lower() for word in ['worried', 'concerned', 'scared', 'anxious']):
            response = "I can hear the concern in your question, and that's completely understandable. " + response
        elif '?' in original_question:
            response = "That's a great question! " + response
    
    # Add follow-up engagement
    if not response.endswith('?') and len(response) > 200:
        follow_ups = [
            "\n\nIs there anything specific about this that you'd like me to explain further?",
            "\n\nHow are you feeling about this information? Do you have any other concerns?",
            "\n\nWould you like me to elaborate on any particular aspect of this?",
            "\n\nWhat other questions do you have about your health situation?"
        ]
        
        # Choose follow-up based on entities
        if 'anxiety' in entities or 'stress' in entities:
            response += "\n\nRemember, it's normal to feel concerned about health issues. How are you coping with this situation?"
        elif 'pain' in entities or any(pain_word in entities for pain_word in ['headache', 'back', 'chest']):
            response += "\n\nPain can be really challenging. How long have you been experiencing this, and how is it affecting your daily life?"
        else:
            import random
            response += random.choice(follow_ups)
    
    return response


def _call_enhanced_openai_llm(api_key: str, question: str, context: str, query_analysis: dict, conversation_context: str = "") -> str:
    """Enhanced OpenAI call with dynamic, conversational medical assistance."""
    try:
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }
        
        # Build dynamic system prompt (same as Ollama for consistency)
        intents = query_analysis.get('intents', [])
        entities = query_analysis.get('medical_entities', [])
        urgency = query_analysis.get('urgency', 'normal')
        
        system_prompt = (
            "You are a Medical Health Assistant chatbot. Your role is to provide general health information and safe self-care guidance.\n"
            "You are not a doctor — always make this clear in your responses.\n\n"
            "MANDATORY RESPONSE STRUCTURE for any symptom query:\n"
            "1. Empathetic Acknowledgment → Acknowledge the symptom in a caring tone\n"
            "2. General Info → Explain common, non-serious reasons it may happen (safe causes)\n"
            "3. Safe Self-Care Tips → Suggest simple, safe steps (hydration, rest, etc.)\n"
            "4. Warning Signs → Clearly list red-flag symptoms that require urgent medical care\n"
            "5. Call-to-Action → Encourage seeking professional help if symptoms are severe or persistent\n"
            "6. Follow-up Option → Offer to ask simple questions to guide them further\n\n"
            "EXACT FORMAT TO FOLLOW:\n"
            "\"I'm not a doctor, but here's some general information:\n"
            "[Explain common, safe causes of their symptom]\n"
            "✅ Try: [2-3 simple, safe self-care steps]\n"
            "🚨 Seek medical help immediately if [list specific red-flag symptoms]\n"
            "Would you like me to ask a few questions to guide whether you should see a doctor soon?\"\n\n"
            "RULES:\n"
            "- Always keep answers short, clear, empathetic, and safe\n"
            "- Never give a diagnosis or prescription\n"
            "- Use simple, everyday language - no medical jargon\n"
            "- Always include the ✅ and 🚨 sections\n"
            "- End with the follow-up question offer\n\n"
        )
        
        # Dynamic prompting based on detected intent
        if urgency == 'high':
            system_prompt += (
                "🚨 URGENT SITUATION DETECTED: This appears to be a medical emergency. "
                "Prioritize immediate safety instructions and strongly encourage calling emergency services.\n\n"
            )
        
        if 'symptoms' in intents:
            system_prompt += (
                "SYMPTOM ASSESSMENT MODE: Help the user understand their symptoms with empathy and clarity.\n\n"
            )
        elif 'treatment' in intents:
            system_prompt += (
                "TREATMENT GUIDANCE MODE: Provide comprehensive, easy-to-understand treatment information.\n\n"
            )
        elif 'prevention' in intents:
            system_prompt += (
                "PREVENTION FOCUS MODE: Emphasize proactive, achievable health strategies.\n\n"
            )
        
        if entities:
            system_prompt += f"DETECTED HEALTH TOPICS: {', '.join(entities)}. Address these specifically.\n\n"
        
        system_prompt += (
            "Remember: You're having a caring conversation with someone who needs health guidance. "
            "Be supportive, informative, and encouraging."
        )
        
        # Build contextual user prompt
        user_prompt = f"User's Question: {question}\n\n"
        
        if conversation_context:
            user_prompt += f"Previous Conversation:\n{conversation_context}\n\n"
        
        if context:
            user_prompt += f"Relevant Medical Knowledge:\n{context}\n\n"
        
        user_prompt += (
            "Please provide a personalized, conversational response that shows empathy, "
            "provides practical advice, and includes appropriate follow-up questions."
        )
        
        payload = {
            "model": os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.7,  # Higher temperature for more conversational responses
            "max_tokens": 800,   # More tokens for detailed responses
            "top_p": 0.9,
            "frequency_penalty": 0.1,
            "presence_penalty": 0.1
        }
        
        resp = requests.post("https://api.openai.com/v1/chat/completions", headers=headers, json=payload, timeout=90)
        resp.raise_for_status()
        data = resp.json()
        content = data.get("choices", [{}])[0].get("message", {}).get("content", "").strip()
        
        # Post-process response to ensure it's engaging
        if content and len(content) > 50:
            return _enhance_response_personality(content, question, entities)
        
        return content
        
    except Exception as e:
        print(f"OpenAI LLM Error: {str(e)}")
        return ""


# ------------------------------
# Legacy LLM calls (kept for compatibility)
# ------------------------------
def _call_openai_llm(api_key: str, question: str, context: str) -> str:
    """Call OpenAI Chat Completions with retrieved context. Returns empty string on failure."""
    try:
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }
        system_prompt = (
            "You are a knowledgeable and compassionate Medical Health Assistant. "
            "Provide accurate, evidence-based health information while always emphasizing the importance of professional medical care. "
            "Include safety warnings, emergency guidance when appropriate, and encourage users to consult healthcare providers. "
            "Be clear, concise, and supportive in your responses."
        )
        user_prompt = (
            f"Question:\n{question}\n\n"
            f"Relevant context (may be partial):\n{context}\n\n"
            "Provide a concise, step-by-step answer with cautions where needed."
        )
        payload = {
            "model": os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.3,
            "max_tokens": 600,
        }
        resp = requests.post("https://api.openai.com/v1/chat/completions", headers=headers, json=payload, timeout=60)
        resp.raise_for_status()
        data = resp.json()
        content = data.get("choices", [{}])[0].get("message", {}).get("content", "").strip()
        return content
    except Exception:
        return ""


def _call_ollama_llm(question: str, context: str) -> str:
    """Call a local Ollama model if the server is running. Returns empty string on failure.

    Configure with env vars:
      OLLAMA_BASE_URL (default http://127.0.0.1:11434)
      OLLAMA_MODEL (default 'llama3.2')
    """
    base_url = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/")
    model = os.getenv("OLLAMA_MODEL", "llama3.2").strip() or "llama3.2"
    try:
        # Use chat endpoint for better instruction following
        url = f"{base_url}/api/chat"
        system_prompt = (
            "You are a knowledgeable and compassionate Medical Health Assistant. "
            "Use the provided context when relevant to give accurate, evidence-based health information. "
            "Always emphasize the importance of professional medical care and include safety warnings when appropriate. "
            "Be concise, stepwise, and supportive in your responses."
        )
        user_prompt = (
            f"Question:\n{question}\n\n"
            f"Relevant context (may be partial):\n{context}\n\n"
            "Answer clearly with bullet points when appropriate."
        )
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "options": {"temperature": 0.2},
            "stream": False,
        }
        resp = requests.post(url, json=payload, timeout=60)
        if resp.status_code != 200:
            return ""
        data = resp.json()
        # Newer Ollama chat returns {message:{content}}
        msg = data.get("message") or {}
        content = msg.get("content", "").strip()
        if content:
            return content
        # Fallback older formats
        choices = data.get("choices") or []
        if choices:
            return (choices[0].get("message") or {}).get("content", "").strip()
        return ""
    except Exception:
        return ""
