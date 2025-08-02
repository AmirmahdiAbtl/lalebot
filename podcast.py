from flask import Blueprint, render_template, request
from utils import create_podcast_service, create_audio_service

# Initialize services
podcast_service = create_podcast_service()
audio_service = create_audio_service()

podcast_bp = Blueprint('podcast', __name__)

@podcast_bp.route("/", methods=["GET", "POST"])
def generate_story():
    """Generate podcast script with audio."""
    if request.method == "POST":
        # Validate inputs
        try:
            duration = int(request.form.get("duration", 0))
            if duration <= 0:
                return render_template("podcast.html", error="Duration must be a positive number")
        except (ValueError, TypeError):
            return render_template("podcast.html", error="Duration must be a valid number")
        
        topic = request.form.get("topic", "").strip()
        language = request.form.get("language", "").strip()
        cefr_level = request.form.get("cefr_level", "").strip()
        
        if not topic:
            return render_template("podcast.html", error="Topic is required")
        if not language:
            return render_template("podcast.html", error="Language is required")
        if not cefr_level:
            return render_template("podcast.html", error="CEFR level is required")
        
        try:
            # Generate podcast
            podcast_data = podcast_service.generate_podcast(duration, topic, language, cefr_level)
            
            # Extract components
            title = podcast_data.get("title", "")
            script = podcast_data.get("script", "")
            duration_estimate = podcast_data.get("duration_estimate", "")
            key_vocabulary = podcast_data.get("key_vocabulary", [])
            
            # Generate audio
            try:
                from gtts import gTTS
                tts = gTTS(text=script, lang=audio_service.LANGUAGE_MAP.get(language, "en"))
                audio_path = "static/podcast.mp3"
                tts.save(audio_path)
            except Exception as audio_error:
                audio_path = None
                print(f"Audio generation failed: {audio_error}")
            
            return render_template("podcast.html",
                                 title=title,
                                 script=script,
                                 duration_estimate=duration_estimate,
                                 key_vocabulary=key_vocabulary,
                                 audio_path=audio_path,
                                 language=language)
                                 
        except Exception as e:
            return render_template("podcast.html", error=str(e))

    return render_template("podcast.html")
