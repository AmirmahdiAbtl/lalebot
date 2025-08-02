from flask import Flask, render_template
from lale_bot import lale_bot_bp  # Import the blueprint
from bywords import by_word_bp  # Import the blueprint
from dictionary import dictionary_bp 
from podcast import podcast_bp
def create_app():
    app = Flask(__name__)

    # Register blueprints
    app.register_blueprint(lale_bot_bp, url_prefix='/lale_bot')
    app.register_blueprint(by_word_bp, url_prefix='/by_word')
    app.register_blueprint(dictionary_bp, url_prefix='/dictionary')
    app.register_blueprint(podcast_bp, url_prefix='/podcast')
    return app

# Define routes after creating the app
app = create_app()  # Create the app instance

@app.route("/")
def index():
    return render_template("index.html")

if __name__ == "__main__":
    app.run(debug=True)
