from flask import Blueprint, render_template, request
from utils import create_chatbot_service, create_audio_service

# Initialize services
chatbot_service = create_chatbot_service()
audio_service = create_audio_service()

# Create a blueprint
lale_bot_bp = Blueprint('lale_bot', __name__)

@lale_bot_bp.route("/", methods=["GET", "POST"])
def generate_story():
    """Generate story with vocabulary and audio for chatbot."""
    if request.method == "POST":
        # Validate inputs
        try:
            max_words = int(request.form.get("max_words", 0))
            if max_words <= 0:
                return render_template("lale_bot.html", error="Max words must be a positive number")
        except (ValueError, TypeError):
            return render_template("lale_bot.html", error="Max words must be a valid number")
        
        language_a = request.form.get("language_a", "").strip()
        language_b = request.form.get("language_b", "").strip()
        cefr_level = request.form.get("cefr_level", "").strip()
        
        if not language_a:
            return render_template("lale_bot.html", error="Source language is required")
        if not language_b:
            return render_template("lale_bot.html", error="Target language is required")
        if not cefr_level:
            return render_template("lale_bot.html", error="CEFR level is required")
        
        try:
            # Generate story
            story_data = chatbot_service.generate_story(max_words, language_a, language_b, cefr_level)
            
            # Extract components
            original_story = story_data.get("original_story", "")
            translated_story = story_data.get("translated_story", "")
            vocab_table = story_data.get("vocabulary_table", [])
            
            # Generate audio files
            original_audio_path, translated_audio_path = audio_service.generate_audio_files(
                original_text=original_story,
                translated_text=translated_story,
                language_a=language_a,
                language_b=language_b
            )
            
            return render_template("lale_bot.html",
                                 original_story=original_story,
                                 translated_story=translated_story,
                                 vocab_table=vocab_table,
                                 org_speech=original_audio_path,
                                 trans_speech=translated_audio_path,
                                 language_a=language_a,
                                 language_b=language_b)
                                 
        except Exception as e:
            return render_template("lale_bot.html", error=str(e))

    return render_template("lale_bot.html")
