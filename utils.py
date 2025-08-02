import os
import json
import re
from typing import Dict, List, Tuple, Optional
from openai import OpenAI
from gtts import gTTS
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class LLMClient:
    """GitHub OpenAI client for language model interactions."""
    
    def __init__(self):
        self.token = os.environ.get("GITHUB_TOKEN")
        if not self.token:
            raise ValueError("GITHUB_TOKEN environment variable is required")
        
        self.endpoint = "https://models.github.ai/inference"
        self.model = "openai/gpt-4.1"
        
        self.client = OpenAI(
            base_url=self.endpoint,
            api_key=self.token,
        )
    
    def generate_response(self, prompt: str, temperature: float = 0.8) -> str:
        """Generate a response using the GitHub OpenAI model."""
        try:
            response = self.client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": "You are a helpful language learning assistant specialized in creating stories and educational content.",
                    },
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ],
                temperature=temperature,
                top_p=1.0,
                model=self.model
            )
            return response.choices[0].message.content
        except Exception as e:
            raise Exception(f"Error generating response: {str(e)}")


class StoryGenerator:
    """Handles story generation and processing."""
    
    def __init__(self, llm_client: LLMClient):
        self.llm_client = llm_client
    
    def create_story_prompt(self, max_words: int, language_a: str, language_b: str, 
                          cefr_level: str, given_words: List[str]) -> str:
        """Create the prompt for story generation."""
        return f"""
        ### CRITICAL: Return ONLY valid JSON. No extra text before or after.
        
        ### Instruction
        Write a **new and unique** story with a maximum of {max_words} words in {language_a} at the {cefr_level} (A1, A2, B1, B2, C1, or C2)
        At first use all the words that exist in {given_words} list and try to use all of them in the content (priority 98%).proficiency level.
        Make sure the vocabulary, sentence structure, and complexity match the {cefr_level} chosen.
        After writing the story, translate it into {language_b}. 
        Every time you are asked, come up with **a completely different story** with fresh characters, setting, and plot.
        
        Then create a vocabulary table with the following structure for the vocabulary that you used in the story:
        **Include all significant words, excluding articles (e.g., "il", "la"), prepositions (e.g., "in", "con"), conjunctions (e.g., "e", "ma")**

        IMPORTANT: 
        - Escape all quotes in story text (use \\" for quotes inside strings)
        - Do not use quotes (") inside the story text - use alternative punctuation
        - Keep stories simple to avoid JSON formatting issues
    
        ### Structure of Output (Return EXACTLY this JSON format):
        {{
            "original_story": "Write the original story in {language_a} without quotes",
            "translated_story": "Write the translation of the story in {language_b} without quotes",
            "vocabulary_table": [
                {{
                    "word": "Significant word used in the story",
                    "definition": "Definition of the word in {language_a}",
                    "synonym": "Synonym of the word in {language_a}",
                    "example_1": "Example sentence 1 with the word in {language_a} (Translation in {language_b})",
                    "example_2": "Example sentence 2 with the word in {language_a} (Translation in {language_b})"
                }}
            ]
        }}
        
        ### OUTPUT RULES:
        1. Return ONLY the JSON object
        2. No markdown code blocks
        3. No extra text or explanations
        4. No quotes (") inside story text
        5. Use proper JSON escaping
        """
    
    def generate_story(self, max_words: int, language_a: str, language_b: str, 
                      cefr_level: str, vocab_list: str) -> Dict:
        """Generate a story with vocabulary and translations."""
        words = [word.strip() for word in vocab_list.split(',') if word.strip()]
        
        prompt = self.create_story_prompt(max_words, language_a, language_b, cefr_level, words)
        
        # Debug: Print prompt being sent
        print(f"🔍 DEBUG: Sending prompt for story generation...")
        print(f"Parameters: {max_words} words, {language_a}->{language_b}, {cefr_level}, words: {words}")
        
        response = self.llm_client.generate_response(prompt)
        
        # Debug: Print raw response
        print(f"🔍 DEBUG: Raw AI response length: {len(response)} characters")
        print(f"🔍 DEBUG: First 200 chars: {response[:200]}...")
        print(f"🔍 DEBUG: Last 200 chars: ...{response[-200:]}")
        
        try:
            result = self._extract_and_parse_json(response)
            print(f"🔍 DEBUG: JSON parsing successful!")
            return result
        except Exception as e:
            print(f"🔍 DEBUG: JSON parsing failed: {str(e)}")
            raise
    
    def extract_json_response(self, raw_content: str) -> Dict:
        """Extract JSON data from the model response with improved parsing."""
        return self._extract_and_parse_json(raw_content)
    
    def _extract_and_parse_json(self, raw_content: str) -> Dict:
        """Shared JSON extraction and parsing logic with enhanced error handling."""
        # Clean the content first
        cleaned_content = raw_content.strip()
        
        # Try to find JSON block with different patterns - more greedy matching
        patterns = [
            r"```json\s*(\{.*?\})\s*```",  # JSON in code blocks
            r"```\s*(\{.*?\})\s*```",      # JSON in plain code blocks
            r"(\{.*\})",                   # Direct JSON - greedy match
        ]
        
        json_part = None
        for pattern in patterns:
            match = re.search(pattern, cleaned_content, re.DOTALL)
            if match:
                json_part = match.group(1)
                break
        
        if not json_part:
            raise Exception(f"No JSON found in response. Raw content: {raw_content[:300]}...")
        
        # More aggressive JSON cleaning
        json_part = json_part.strip()
        
        # Remove trailing commas before closing braces/brackets
        json_part = re.sub(r',\s*}', '}', json_part)
        json_part = re.sub(r',\s*]', ']', json_part)
        
        # Try to fix incomplete JSON (if it ends abruptly)
        if not json_part.endswith('}'):
            # Count opening and closing braces
            open_braces = json_part.count('{')
            close_braces = json_part.count('}')
            
            # Add missing closing braces
            missing_braces = open_braces - close_braces
            if missing_braces > 0:
                json_part += '}' * missing_braces
                print(f"Fixed incomplete JSON by adding {missing_braces} closing braces")
        
        try:
            return json.loads(json_part)
        except json.JSONDecodeError as e:
            # Enhanced error handling with multiple recovery attempts
            print(f"Initial JSON parse failed: {e}")
            print(f"Attempting to fix JSON...")
            
            # Attempt 1: Fix quotes in string values
            try:
                fixed_json = self._fix_json_quotes_advanced(json_part)
                return json.loads(fixed_json)
            except Exception as e1:
                print(f"Quote fixing failed: {e1}")
                
                # Attempt 2: Try to extract individual fields manually
                try:
                    return self._manual_json_extraction(json_part)
                except Exception as e2:
                    print(f"Manual extraction failed: {e2}")
                    
                    # Final attempt: Return partial data
                    print("Returning partial data from failed JSON")
                    return {
                        "original_story": "Error: Could not parse story",
                        "translated_story": "Error: Could not parse translation",
                        "vocabulary_table": [],
                        "error": f"JSON parsing failed: {str(e)}",
                        "raw_content": raw_content[:500] + "..." if len(raw_content) > 500 else raw_content
                    }
    
    def _fix_json_quotes_advanced(self, json_str: str) -> str:
        """Advanced quote fixing for JSON strings."""
        # Replace problematic patterns
        # Fix unescaped quotes in Italian/other language text
        
        # First, protect already escaped quotes
        json_str = json_str.replace('\\"', '___ESCAPED_QUOTE___')
        
        # Find and fix quotes inside string values more carefully
        import re
        
        # Pattern to match string values with potential quote issues
        def fix_quotes_in_match(match):
            full_match = match.group(0)
            key = match.group(1)
            value = match.group(2)
            
            # Escape any unescaped quotes in the value
            fixed_value = value.replace('"', '\\"')
            
            return f'"{key}": "{fixed_value}"'
        
        # Match key-value pairs
        pattern = r'"([^"]+)":\s*"([^"]*(?:[^"\\]|\\.)*)(?="|\}|,)'
        json_str = re.sub(pattern, fix_quotes_in_match, json_str)
        
        # Restore escaped quotes
        json_str = json_str.replace('___ESCAPED_QUOTE___', '\\"')
        
        return json_str
    
    def _manual_json_extraction(self, json_str: str) -> Dict:
        """Manually extract data from malformed JSON."""
        result = {}
        
        # Extract original_story
        match = re.search(r'"original_story":\s*"([^"]*(?:[^"\\]|\\.)*)"', json_str, re.DOTALL)
        if match:
            result["original_story"] = match.group(1).replace('\\"', '"')
        
        # Extract translated_story
        match = re.search(r'"translated_story":\s*"([^"]*(?:[^"\\]|\\.)*)"', json_str, re.DOTALL)
        if match:
            result["translated_story"] = match.group(1).replace('\\"', '"')
        
        # Extract vocabulary_table (basic extraction)
        vocab_match = re.search(r'"vocabulary_table":\s*\[(.*?)\]', json_str, re.DOTALL)
        if vocab_match:
            # Basic vocabulary parsing - just return empty for now if complex
            result["vocabulary_table"] = []
        else:
            result["vocabulary_table"] = []
        
        # Fill in defaults for missing fields
        if "original_story" not in result:
            result["original_story"] = "Error: Could not extract original story"
        if "translated_story" not in result:
            result["translated_story"] = "Error: Could not extract translated story"
        
        return result


class AudioGenerator:
    """Handles text-to-speech generation."""
    
    LANGUAGE_MAP = {
        "English": "en",
        "Italian": "it",
        "Spanish": "es",
        "French": "fr",
        "Persian": "fa",
        "Arabic": "ar",
        "Chinese": "zh",
        "German": "de",
        "Dutch": "nl",
        "Russian": "ru",
        "Turkish": "tr"
    }
    
    def generate_audio_files(self, original_text: str, translated_text: str, 
                           language_a: str, language_b: str) -> Tuple[str, str]:
        """Generate audio files for original and translated text."""
        try:
            # Get language codes
            lang_a_code = self.LANGUAGE_MAP.get(language_a)
            lang_b_code = self.LANGUAGE_MAP.get(language_b)
            
            if not lang_a_code or not lang_b_code:
                raise ValueError(f"Unsupported language: {language_a} or {language_b}")
            
            # Generate TTS
            tts_org = gTTS(text=original_text, lang=lang_a_code)
            tts_trans = gTTS(text=translated_text, lang=lang_b_code)
            
            # Save audio files
            original_audio_path = "static/original_story.mp3"
            translated_audio_path = "static/translated_story.mp3"
            
            tts_org.save(original_audio_path)
            tts_trans.save(translated_audio_path)
            
            return original_audio_path, translated_audio_path
            
        except Exception as e:
            raise Exception(f"Error generating audio files: {str(e)}")


class FormValidator:
    """Validates form inputs."""
    
    @staticmethod
    def validate_story_form(form_data: Dict) -> Dict:
        """Validate form data for story generation."""
        errors = []
        
        try:
            max_words = int(form_data.get("max_words", 0))
            if max_words <= 0:
                errors.append("Max words must be a positive integer")
        except (ValueError, TypeError):
            errors.append("Max words must be a valid number")
            max_words = 0
        
        language_a = form_data.get("language_a", "").strip()
        language_b = form_data.get("language_b", "").strip()
        cefr_level = form_data.get("cefr_level", "").strip()
        vocab_list = form_data.get("vocab_list", "").strip()
        
        if not language_a:
            errors.append("Source language is required")
        if not language_b:
            errors.append("Target language is required")
        if not cefr_level:
            errors.append("CEFR level is required")
        if not vocab_list:
            errors.append("Vocabulary list is required")
        
        return {
            "is_valid": len(errors) == 0,
            "errors": errors,
            "data": {
                "max_words": max_words,
                "language_a": language_a,
                "language_b": language_b,
                "cefr_level": cefr_level,
                "vocab_list": vocab_list
            }
        }


class DictionaryService:
    """Handles dictionary word analysis and definitions."""
    
    def __init__(self, llm_client: LLMClient):
        self.llm_client = llm_client
        self.story_generator = StoryGenerator(llm_client)  # Use shared JSON parsing
    
    def create_dictionary_prompt(self, word: str) -> str:
        """Create the prompt for word analysis."""
        return f"""
        ### Instruction
            You are a **Word Wizard**, a creative expert in understanding language and uncovering deep meanings behind words. 
            Your task is to analyze the word provided below and offer a **comprehensive dictionary entry** enriched with extra information.
            You should return the information in a structured format (JSON-style), while maintaining a creative and engaging tone.

            Analyze the word: {word}

            1. **Meaning**: Provide a clear, concise definition of the word.
            2. **Synonyms**: Suggest creative alternatives that could be used in place of this word in various contexts (at least 3).
            3. **Antonyms**: Include opposite words (at least 2).
            4. **Part of Speech**: Indicate the grammatical category (e.g., noun, verb).
            5. **Example Sentences**: Provide four unique example sentences showcasing the word in different contexts.
            6. **Etymology**: Briefly explain the origin of the word, including any interesting historical or cultural facts.
            7. **Cultural/Creative Insight**: Offer a fun or intriguing fact about how this word is used creatively in literature, film, music, or pop culture.
            8. **Related Words**: Suggest other words that are commonly associated with the meaning of the given word.
            
            Make sure the information is provided in a friendly tone, as if you were teaching someone with excitement about the wonders of language! Return the information in this JSON-like structure:
            All the details must be provided in the same language as the given word. For example, if the word is Italian, ensure the meaning, synonyms, antonyms, example sentences, etymology, and other details are also written in Italian. Similarly, if the word is in English, all output should be in English.
            
            ### Structure of Output (Return as JSON):
            {{
                "word": "{word}",
                "meaning": "A concise definition of the word",
                "synonyms": ["synonym1", "synonym2", "synonym3"],
                "antonyms": ["antonym1", "antonym2"],
                "part_of_speech": "noun/verb/adjective/etc.",
                "example_sentences": [
                    "Example sentence 1",
                    "Example sentence 2",
                    "Example sentence 3",
                    "Example sentence 4"
                ],
                "etymology": "Brief origin of the word",
                "cultural_insight": "Fun fact or cultural significance",
                "related_words": ["related_word1", "related_word2", "related_word3"]
            }}

            ### OUTPUT (RETURN AS JSON ONLY)
        """
    
    def analyze_word(self, word: str) -> Dict:
        """Analyze a word and return comprehensive dictionary information."""
        if not word or not word.strip():
            raise ValueError("Word cannot be empty")
        
        word = word.strip()
        prompt = self.create_dictionary_prompt(word)
        response = self.llm_client.generate_response(prompt)
        
        return self.story_generator._extract_and_parse_json(response)


class PodcastService:
    """Handles podcast script generation."""
    
    def __init__(self, llm_client: LLMClient):
        self.llm_client = llm_client
        self.story_generator = StoryGenerator(llm_client)  # Use shared JSON parsing
    
    def create_podcast_prompt(self, duration: int, topic: str, language: str, cefr_level: str) -> str:
        """Create the prompt for podcast generation."""
        return f"""
        ### Instruction
        Write a **new and unique** podcast script on the topic of **{topic}** in {language} at the {cefr_level} (A1, A2, B1, B2, C1, or C2) proficiency level. The script should have an approximate duration of {duration} seconds.

        Ensure that the vocabulary, sentence structure, and complexity match the {cefr_level} chosen. Use engaging and clear language that would appeal to learners at this level.

        ### Structure of Output (Return as JSON):
        {{
            "title": "An engaging title for the podcast episode",
            "script": "The complete podcast script in {language}",
            "duration_estimate": "Estimated duration in seconds",
            "key_vocabulary": ["word1", "word2", "word3", "word4", "word5"]
        }}

        ### OUTPUT (RETURN AS JSON ONLY NO PREAMBLE)
        """
    
    def generate_podcast(self, duration: int, topic: str, language: str, cefr_level: str) -> Dict:
        """Generate a podcast script."""
        if not topic or not topic.strip():
            raise ValueError("Topic cannot be empty")
        if duration <= 0:
            raise ValueError("Duration must be positive")
        
        prompt = self.create_podcast_prompt(duration, topic.strip(), language, cefr_level)
        response = self.llm_client.generate_response(prompt)
        
        return self.story_generator._extract_and_parse_json(response)


class ChatBotService:
    """Handles chatbot story generation."""
    
    def __init__(self, llm_client: LLMClient):
        self.llm_client = llm_client
        self.story_generator = StoryGenerator(llm_client)  # Use shared JSON parsing
    
    def create_chatbot_prompt(self, max_words: int, language_a: str, language_b: str, cefr_level: str) -> str:
        """Create the prompt for chatbot story generation."""
        return f"""
        ### Instruction
        Write a **new and unique** story with a maximum of {max_words} words in {language_a} at the {cefr_level} (A1, A2, B1, B2, C1, or C2) proficiency level.
        Make sure the vocabulary, sentence structure, and complexity match the {cefr_level} chosen.
        After writing the story, translate it into {language_b}. 
        Every time you are asked, come up with **a completely different story** with fresh characters, setting, and plot.
        
        Then create a vocabulary table with the following structure for the vocabulary that you used in the story:
        **Include all significant words, excluding articles (e.g., "il", "la"), prepositions (e.g., "in", "con"), conjunctions (e.g., "e", "ma")**

        ### Structure of Output (Return as JSON):
        {{
            "original_story": "Write the original story in {language_a}",
            "translated_story": "Write the translation of the story in {language_b}",
            "vocabulary_table": [
                {{
                    "word": "Significant word used in the story",
                    "definition": "Definition of the word in {language_a}",
                    "synonym": "Synonym of the word in {language_a}",
                    "example_1": "Example sentence 1 with the word in {language_a} (Translation in {language_b})",
                    "example_2": "Example sentence 2 with the word in {language_a} (Translation in {language_b})"
                }}
            ]
        }}
        ### OUTPUT (RETURN AS JSON ONLY NO PREAMBLE)
        """
    
    def generate_story(self, max_words: int, language_a: str, language_b: str, cefr_level: str) -> Dict:
        """Generate a story with vocabulary and translations."""
        if max_words <= 0:
            raise ValueError("Max words must be positive")
        
        prompt = self.create_chatbot_prompt(max_words, language_a, language_b, cefr_level)
        response = self.llm_client.generate_response(prompt)
        
        return self.story_generator._extract_and_parse_json(response)


def create_story_service():
    """Factory function to create story generation service."""
    llm_client = LLMClient()
    return StoryGenerator(llm_client)


def create_audio_service():
    """Factory function to create audio generation service."""
    return AudioGenerator()


def create_dictionary_service():
    """Factory function to create dictionary service."""
    llm_client = LLMClient()
    return DictionaryService(llm_client)


def create_podcast_service():
    """Factory function to create podcast service."""
    llm_client = LLMClient()
    return PodcastService(llm_client)


def create_chatbot_service():
    """Factory function to create chatbot service."""
    llm_client = LLMClient()
    return ChatBotService(llm_client)
