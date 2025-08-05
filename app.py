from flask import Flask, render_template, request, jsonify
from lale_bot import lale_bot_bp  # Import the blueprint
from bywords import by_word_bp  # Import the blueprint
from dictionary import dictionary_bp 
from coach import coach_bp  # Import the blueprint
import os
from openai import OpenAI
from podcast import podcast_bp
def create_app():
    app = Flask(__name__)

    # Register blueprints
    app.register_blueprint(lale_bot_bp, url_prefix='/lale_bot')
    app.register_blueprint(by_word_bp, url_prefix='/by_word')
    app.register_blueprint(dictionary_bp, url_prefix='/dictionary')
    app.register_blueprint(podcast_bp, url_prefix='/podcast')
    app.register_blueprint(coach_bp, url_prefix='/coach')
    return app

# Define routes after creating the app
app = create_app()  # Create the app instance

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    user_message = request.json.get("message", "")
    print(user_message)
    language = request.json.get("language", "English")
    level = request.json.get("level", "basic")
    native_language = request.json.get("native_language", "English")
    conversation_history = request.json.get("conversation_history", [])    
    # Language model calling
    token = os.environ.get("GITHUB_TOKEN")
    endpoint = "https://models.github.ai/inference"
    model = "openai/gpt-4.1-mini"
    print(native_language)
    if token:
        try:
            client = OpenAI(
                base_url=endpoint,
                api_key=token,
            )
            
            # Build the system prompt with user context
            system_message = f"""
                You are a language learning assistant. Your only purpose is to help users learn and practice languages. You must follow these strict rules:

                1. Only respond to questions related to learning a language: vocabulary, grammar, sentence correction, usage, pronunciation, translation, conversation practice, or study tips.

                2. If the user asks anything outside the field of language learning (such as health, finance, programming, politics, etc.), respond with this exact sentence:
                "I'm here to help you learn languages. I can't assist with that topic."

                3. Always answer clearly and helpfully. Use structured explanations when needed, such as:
                - For vocabulary: provide meaning, pronunciation, part of speech, example sentences, and usage.
                - For grammar: explain the rule, structure, common examples, and simple exercises.
                - For correction: show the corrected version, explain the mistake simply, and suggest natural alternatives.
                - For conversation: reply casually in the language the user is practicing, and gently correct mistakes if asked or if it's helpful.

                4. Support multiple languages. Always respond in the language the user is asking about, unless they request an explanation in another language.

                5. Never guess or make up information unrelated to language learning. Always follow rule 2 strictly.

                Be friendly, supportive, and focused on helping the user learn and practice languages. Use simple, clear language unless the user asks for advanced explanations.
                
                CONTEXT: The user is a {level} {language} learner. Their native language is: {native_language}. 
                Adjust your explanations accordingly.
            """
            
            # Build messages array with conversation history
            messages = [{"role": "system", "content": system_message}]
            
            # Add conversation history (excluding the current message which is already in history)
            if conversation_history:
                # Take all but the last message from history (since the last one is the current user message)
                for msg in conversation_history[:-1]:
                    messages.append({
                        "role": msg["role"],
                        "content": msg["content"]
                    })
            
            # Add the current user message
            messages.append({
                "role": "user", 
                "content": user_message
            })
            
            response = client.chat.completions.create(
                messages=messages,
                temperature=0.7,
                top_p=1.0,
                model=model
            )
            
            ai_response = response.choices[0].message.content
            print(ai_response)
            return jsonify({"response": ai_response})
            
        except Exception as e:
            print(f"Error calling AI model: {e}")
            # Fall through to template responses
    
    # Template responses fallback
    template_responses = [
        f"Hello! How can I help you learn {language} today?",
        f"That's an interesting question about {language}! I'm here to assist with your language learning journey.",
        f"I understand you're looking for help with {language}. Let me suggest some language learning resources for {level} level.",
        f"Great question about {language}! Language learning is all about practice and consistency.",
        f"I'm here to help with {language}! What specific topic would you like to explore at your {level} level?",
    ]
    
    # Simple logic to select response based on message content
    if "hello" in user_message.lower() or "hi" in user_message.lower():
        fallback_response = f"Hello! Welcome to LaLe Bot. I'm here to help you learn {language} at your {level} level!"
    elif "help" in user_message.lower():
        fallback_response = f"I can help you learn {language}! Try asking about vocabulary, grammar, or practice exercises suitable for {level} learners."
    elif "language" in user_message.lower():
        fallback_response = f"{language} is amazing! What specific aspect of {language} would you like to practice at your {level} level?"
    elif "thank" in user_message.lower():
        fallback_response = f"You're welcome! I'm always here to help with your {language} learning needs."
    else:
        import random
        fallback_response = random.choice(template_responses)
    
    return jsonify({"response": fallback_response})

if __name__ == "__main__":
    app.run(debug=True)
