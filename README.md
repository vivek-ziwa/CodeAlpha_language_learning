# Language Learning App

An interactive Language Learning web application built with Python, SQLite (`sqlite3`), and HTML/CSS/JS.

## Features

- **Multi-Language Curriculum**: Learn **English**, **Hindi to English**, **Spanish**, **French**, **German**, **Japanese**, and **Hindi** with built-in starter lessons.
- **Categories**: Organized into **Vocabulary**, **Phrases**, and **Grammar** cards.
- **Interactive Flashcards & Pronunciations**: Flip flashcards for translations, example sentences, and grammar notes, plus phonetic guides and browser audio pronunciation (`speechSynthesis`).
- **Practice Quizzes**: Take multiple-choice quizzes filtered by language and category, with instant feedback and score history.
- **SQLite Progress Tracking**: Mastery progress, daily review counts, custom cards, and quiz scores are stored locally in `language.db`.

## Run the App

```powershell
python app.py
```

Open [http://127.0.0.1:8001](http://127.0.0.1:8001) in your browser.

## Run Tests

```powershell
python -m unittest discover -s tests -v
```
