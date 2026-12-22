# Zip.AiStudy

<<<<<<< HEAD
A Flask-based study assistant with note-taking, quiz generation, and AI chat powered by Google Gemini (`gemini-3.5-flash-lite`).
=======
A Flask-based study assistant with note-taking, quiz generation, and AI chat powered by Ollama.
>>>>>>> 96b8f9fc2a7d5aa65f736ef95f38af71a3826073

## Features
- User authentication and session-based access
- Personal notes with PDF export
- AI chat for study questions
- Quiz generation and quiz history

## Setup
1. Create and activate a virtual environment.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Copy .env.example to .env and adjust the values.
<<<<<<< HEAD
4. Configure Google Gemini in `.env`:
   ```dotenv
   LLM_PROVIDER=gemini
   GEMINI_API_KEY=your_google_ai_studio_api_key
   LLM_MODEL=gemini-3.5-flash-lite
   ```
   Create an API key in Google AI Studio. Alternatively, configure an OpenAI-compatible provider such as Groq or OpenRouter.
=======
4. Start Ollama and ensure the configured model is available.
>>>>>>> 96b8f9fc2a7d5aa65f736ef95f38af71a3826073
5. Run the app:
   ```bash
   python app.py
   ```

## Environment variables
- SECRET_KEY: Flask session secret key
<<<<<<< HEAD
- LLM_PROVIDER: `gemini` by default; `openai_compatible` is also supported
- LLM_FALLBACK_PROVIDER: optional provider used only when the selected provider returns HTTP 402 or 429
- GEMINI_API_KEY: Google AI Studio API key
- LLM_MODEL: defaults to `gemini-3.5-flash-lite` for Gemini
- OPENAI_API_KEY and OPENAI_BASE_URL: optional credentials and compatible endpoint for Groq or OpenRouter
- AI_MAX_RETRIES: Number of AI retries before failing

The `.env.example` file contains configuration comments and placeholders only.

=======
- OLLAMA_URL: Ollama server URL
- OLLAMA_MODEL: Model name used for chat and quiz generation
- AI_MAX_RETRIES: Number of AI retries before failing

>>>>>>> 96b8f9fc2a7d5aa65f736ef95f38af71a3826073
## Testing
Run:
```bash
python -m unittest discover -s tests
```
