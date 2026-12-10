# LearnMate AI — Notes-to-Quiz Generator

A hackathon-ready Streamlit prototype that converts study notes into quizzes and flashcards.

## Features
- Upload PDF or TXT notes, or paste text
- Generate AI MCQs at Easy / Medium / Hard levels
- Take quizzes, receive scores and explanations
- Generate interactive flashcards
- Store quiz history in SQLite
- View progress and create a spaced-revision schedule

## Requirements
- Windows 10/11
- Python 3.10 or newer
- Gemini API key (AI features)

## Setup on Windows

1. Extract the ZIP file.
2. Open the extracted `LearnMate_AI` folder.
3. Click the folder address bar, type `cmd`, and press Enter.
4. Create a virtual environment:

   ```powershell
   python -m venv .venv
   .venv\Scripts\activate
   ```

5. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

6. Copy `.env.example` to a new file named `.env`.
7. Get a Gemini API key from Google AI Studio:
   https://aistudio.google.com/app/apikey
8. Open `.env` in Notepad and replace `your_gemini_api_key_here` with your key.
   Keep the key private; do not upload `.env` to GitHub.

9. Run:

   ```powershell
   streamlit run app.py
   ```

10. Your browser should open the LearnMate AI app. If not, open:
    http://localhost:8501

## Important
- The AI features require an internet connection and a valid API key.
- The app processes up to 24,000 characters per AI request to keep prompts manageable.
- Scanned/image-only PDFs may not contain extractable text; run OCR first or use a text-based PDF.
- AI-generated content may be inaccurate. Verify important answers against the original notes.
- Do not upload confidential or sensitive personal data.

## Project structure

```text
LearnMate_AI/
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```
