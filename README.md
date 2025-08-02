# Language Learning App

A Flask web application for language learning with AI-powered features including story generation, vocabulary analysis, podcast creation, and chatbot interactions.

## 🎯 **Features**

- 📚 **Story Generation with Vocabulary** - Create stories using specific words
- 📖 **Dictionary & Word Analysis** - Comprehensive word definitions and analysis  
- 🎙️ **Podcast Script Generation** - AI-generated podcast scripts
- 🤖 **Chatbot Stories** - Interactive story creation through chat
- 🔊 **Text-to-Speech** - Audio generation for multiple languages
- 🎨 **Modern Web Interface** - Clean and responsive UI

## 📁 **Project Structure**

```
flast_app/
├── app.py                # Main Flask application
├── utils.py              # Core services & utilities
├── bywords.py            # Story generation with vocabulary
├── dictionary.py         # Word analysis and definitions
├── podcast.py            # Podcast script creation
├── lale_bot.py           # Chatbot story generation
├── requirements.txt      # Python dependencies
├── .env.template         # Environment variables template
├── static/               # CSS, JS, images
├── templates/            # HTML templates
└── README.md             # This file
```

## 🏗️ **Core Services**

The `utils.py` module provides:
- **`LLMClient`** - GitHub OpenAI API integration
- **`StoryGenerator`** - Story creation with vocabulary
- **`AudioGenerator`** - Text-to-speech functionality
- **`DictionaryService`** - Word analysis & definitions
- **`PodcastService`** - Podcast script generation
- **`ChatBotService`** - Interactive story creation
- **`FormValidator`** - Input validation

## 📱 **Available Routes**

- **`/`** - Main page
- **`/by_word`** - Story generation with specific vocabulary
- **`/dictionary`** - Word analysis and definitions
- **`/podcast`** - Podcast script creation
- **`/lale_bot`** - Chatbot story generation

## 🚀 **Quick Setup & Test**

### 1. Create Conda Environment
```powershell
# Create a new conda environment with Python 3.10+
conda create -n language-learning python=3.10

# Activate the environment
conda activate language-learning
```

### 2. Create Environment Configuration
```powershell
# Copy the template file to create your .env file
Copy-Item .env.template .env

# Edit .env file and replace 'your_github_token_here' with your actual GitHub token
# Get your GitHub token from: https://github.com/settings/tokens
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the Application
```bash
python app.py
```

### 5. Test Routes
- http://localhost:5000/ (Main page)
- http://localhost:5000/by_word (Story with vocabulary)
- http://localhost:5000/dictionary (Word analysis)
- http://localhost:5000/podcast (Podcast generation)
- http://localhost:5000/lale_bot (Chatbot stories)

## ⚡ **Supported Languages**

English, Italian, Spanish, French, Persian, Arabic, Chinese, German, Dutch, Russian, Turkish

## 🆘 **Troubleshooting**

### ❌ "GITHUB_TOKEN environment variable is required"
**Solution:** Make sure you created the .env file from the template and set your GitHub token as shown in step 2


### ❌ Audio generation fails
**Solution:** This is normal if language mapping fails. The app will continue without audio.
