from flask import Blueprint, render_template, request
from utils import create_dictionary_service

# Initialize services
dictionary_service = create_dictionary_service()

# Create a blueprint
dictionary_bp = Blueprint('dictionary', __name__)

@dictionary_bp.route("/", methods=["GET", "POST"])
def generate_story():
    """Analyze a word and provide comprehensive dictionary information."""
    if request.method == "POST":
        # Get input data
        vocab = request.form.get("vocab")

        # Validate input
        if not vocab or not vocab.strip():
            return render_template("dictionary.html", error="Please enter a word to analyze")

        # Generate dictionary entry
        try:
            word_data = dictionary_service.analyze_word(vocab.strip())
            return render_template("dictionary.html", word_data=word_data)
        except Exception as e:
            return render_template("dictionary.html", error=str(e))

    return render_template("dictionary.html")
