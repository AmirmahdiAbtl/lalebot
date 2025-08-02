from flask import Blueprint, render_template, request
from utils import create_story_service, create_audio_service, FormValidator

# Initialize services
story_service = create_story_service()
audio_service = create_audio_service()
validator = FormValidator()

by_word_bp = Blueprint('byword', __name__)

@by_word_bp.route("/", methods=["GET", "POST"])
def generate_story():
    """Generate story with vocabulary and audio."""
    if request.method == "POST":
        # Validate form data
        validation_result = validator.validate_story_form(request.form)
        
        if not validation_result["is_valid"]:
            return render_template("by_words.html", errors=validation_result["errors"])
        
        form_data = validation_result["data"]
        
        try:
            # Generate story using the service
            story_data = story_service.generate_story(
                max_words=form_data["max_words"],
                language_a=form_data["language_a"],
                language_b=form_data["language_b"],
                cefr_level=form_data["cefr_level"],
                vocab_list=form_data["vocab_list"]
            )
            
            # Extract story components
            original_story = story_data.get("original_story", "")
            translated_story = story_data.get("translated_story", "")
            vocab_table = story_data.get("vocabulary_table", [])
            
            # Generate audio files
            original_audio_path, translated_audio_path = audio_service.generate_audio_files(
                original_text=original_story,
                translated_text=translated_story,
                language_a=form_data["language_a"],
                language_b=form_data["language_b"]
            )
            
            return render_template("by_words.html",
                                 original_story=original_story,
                                 translated_story=translated_story, 
                                 vocab_table=vocab_table,
                                 org_speech=original_audio_path,
                                 trans_speech=translated_audio_path,
                                 language_a=form_data["language_a"],
                                 language_b=form_data["language_b"])
                                 
        except Exception as e:
            return render_template("by_words.html", error=str(e))

    return render_template("by_words.html")
            