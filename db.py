"""SQLite storage and curriculum seed layer for the Language Learning App."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import date, datetime
from pathlib import Path
from typing import Any, Iterator

DEFAULT_DB_PATH = Path(__file__).resolve().parent / "language.db"

LANGUAGES: dict[str, dict[str, str]] = {
    "en": {"code": "en", "name": "English", "speech_lang": "en-US", "native_name": "English"},
    "hi-en": {"code": "hi-en", "name": "Hindi to English", "speech_lang": "hi-IN", "native_name": "हिन्दी -> English"},
    "es": {"code": "es", "name": "Spanish", "speech_lang": "es-ES", "native_name": "Espanol"},
    "fr": {"code": "fr", "name": "French", "speech_lang": "fr-FR", "native_name": "Francais"},
    "de": {"code": "de", "name": "German", "speech_lang": "de-DE", "native_name": "Deutsch"},
    "ja": {"code": "ja", "name": "Japanese", "speech_lang": "ja-JP", "native_name": "Nihongo"},
    "hi": {"code": "hi", "name": "Hindi", "speech_lang": "hi-IN", "native_name": "Hindi"},
}

VALID_CATEGORIES = {"vocabulary", "phrases", "grammar"}

ENGLISH_SEED_CARDS: list[tuple[str, str, str, str, str, str, str, str]] = [
    ("en", "vocabulary", "Resilient", "Able to recover quickly from difficulties", "rih-ZIL-yunt", "She stayed resilient after the setback.", "Adjective describing strength and adaptability.", "Lesson 1"),
    ("en", "vocabulary", "Eloquent", "Fluent and persuasive in speaking or writing", "EL-uh-kwunt", "He gave an eloquent speech at graduation.", "Useful word for describing clear communication.", "Lesson 1"),
    ("en", "vocabulary", "Diligent", "Showing careful and persistent effort", "DIL-ih-junt", "Diligent practice leads to steady progress.", "Describes consistent, focused hard work.", "Lesson 2"),
    ("en", "vocabulary", "Gratitude", "The feeling of being thankful and appreciative", "GRAT-ih-tood", "We expressed our gratitude for their help.", "Common noun in polite conversation and writing.", "Lesson 2"),
    ("en", "phrases", "Could you please clarify?", "Polite request asking someone to explain more clearly", "kood yoo pleez KLAIR-uh-fy", "Could you please clarify the last step?", "Great for meetings, classes, and workplace emails.", "Lesson 1"),
    ("en", "phrases", "Looking forward to it", "Excited about something happening in the future", "LOOK-ing FOR-wurd too it", "Thank you for the invite—looking forward to it!", "Use a noun or -ing verb after 'to' (e.g., 'looking forward to meeting you').", "Lesson 1"),
    ("en", "phrases", "Break the ice", "Start a friendly conversation in a quiet or formal setting", "brayk thee ays", "A quick joke helped break the ice.", "Common English idiom used in social and team settings.", "Lesson 2"),
    ("en", "grammar", "Articles: A / An / The", "'A/An' for non-specific singular nouns; 'The' for specific ones", "uh / an / thuh", "I saw a dog. The dog was friendly.", "Use 'an' before vowel sounds (an hour, an apple).", "Lesson 1"),
    ("en", "grammar", "Present Perfect (have/has + past participle)", "Connects a past action to the present moment", "have + verb-ed", "I have studied English for two years.", "Use 'for' with durations and 'since' with starting points.", "Lesson 2"),
]

HINDI_TO_ENGLISH_CARDS: list[tuple[str, str, str, str, str, str, str, str]] = [
    ("hi-en", "vocabulary", "सुप्रभात (Suprabhaat)", "Good morning", "Good MOR-ning", "Good morning! Have a great day.", "Used as a polite greeting before noon.", "Lesson 1"),
    ("hi-en", "vocabulary", "धन्यवाद (Dhanyavaad)", "Thank you", "THANK yoo", "Thank you for helping me today.", "Add 'very much' to express extra gratitude.", "Lesson 1"),
    ("hi-en", "vocabulary", "क्षमा करें (Kshama karein)", "Excuse me / Sorry", "ek-SKYOOZ mee / SOR-ee", "Excuse me, could you tell me the way?", "Use 'Excuse me' to get attention and 'Sorry' to apologize.", "Lesson 1"),
    ("hi-en", "vocabulary", "मदद (Madad)", "Help", "HELP", "Can you help me with this task?", "Works both as a noun and a verb in English.", "Lesson 2"),
    ("hi-en", "phrases", "आप कैसे हैं? (Aap kaise hain?)", "How are you?", "how ahr YOO", "Hi Amit, how are you doing today?", "Common reply: 'I am doing well, thank you!'", "Lesson 1"),
    ("hi-en", "phrases", "क्या आप धीरे बोल सकते हैं?", "Could you speak slowly?", "kood yoo speek SLOH-lee", "Please, could you speak slowly so I can follow?", "Polite way to ask someone to slow down.", "Lesson 1"),
    ("hi-en", "phrases", "मुझे समझ नहीं आया", "I did not understand", "eye did not un-der-STAND", "Sorry, I did not understand that part.", "Polite phrase for asking someone to repeat.", "Lesson 2"),
    ("hi-en", "grammar", "वाक्य क्रम: SVO (Subject + Verb + Object)", "English puts the verb before the object", "Subject -> Verb -> Object", "I drink water. (Hindi: Main paani peeta hoon.)", "Hindi uses SOV order, while English places the verb in the middle.", "Lesson 1"),
    ("hi-en", "grammar", "मैं कर रहा हूँ -> Present Continuous", "am / is / are + verb-ing", "am/is/are + -ing", "I am learning English right now.", "Use for actions happening at this moment.", "Lesson 2"),
]

SEED_CARDS: list[tuple[str, str, str, str, str, str, str, str]] = [
    *ENGLISH_SEED_CARDS,
    *HINDI_TO_ENGLISH_CARDS,
    # Spanish
    ("es", "vocabulary", "Hola", "Hello", "OH-lah", "Hola, buenos dias!", "Common greeting used at any time of day.", "Lesson 1"),
    ("es", "vocabulary", "Gracias", "Thank you", "GRAH-syahs", "Muchas gracias por tu ayuda.", "Add 'muchas' before gracias for 'thank you very much'.", "Lesson 1"),
    ("es", "vocabulary", "Agua", "Water", "AH-gwah", "Un vaso de agua, por favor.", "Essential noun; uses 'el agua' in singular despite ending in -a.", "Lesson 1"),
    ("es", "vocabulary", "Amigo", "Friend", "ah-MEE-goh", "Mi amigo vive en Madrid.", "Changes to 'amiga' for a female friend.", "Lesson 2"),
    ("es", "phrases", "Como estas?", "How are you?", "KOH-moh ehs-TAHS", "Hola Maria, como estas hoy?", "Informal greeting; use 'Como esta usted?' formally.", "Lesson 1"),
    ("es", "phrases", "Cuanto cuesta esto?", "How much does this cost?", "KWAHN-toh KWEHS-tah EHS-toh", "Disculpa, cuanto cuesta esto?", "Very useful when shopping or ordering.", "Lesson 2"),
    ("es", "phrases", "No entiendo", "I do not understand", "noh ehn-TYEHN-doh", "Lo siento, no entiendo rapido.", "Combine with 'mas despacio, por favor' (slower, please).", "Lesson 2"),
    ("es", "grammar", "Ser vs. Estar (To be)", "Permanent traits vs. temporary states/locations", "sehr / ehs-TAHR", "Soy estudiante. / Estoy en casa.", "Use 'ser' for identity/origin and 'estar' for feelings/location.", "Lesson 1"),
    ("es", "grammar", "Me gusta + infinitive", "I like to [verb]", "meh GOOS-tah", "Me gusta aprender idiomas.", "Literally 'it pleases me'; use 'me gustan' for plural nouns.", "Lesson 2"),
    # French
    ("fr", "vocabulary", "Bonjour", "Hello / Good day", "bohn-ZHOOR", "Bonjour, comment allez-vous?", "Standard polite greeting throughout the daytime.", "Lesson 1"),
    ("fr", "vocabulary", "Merci", "Thank you", "mehr-SEE", "Merci beaucoup pour le cafe.", "Add 'beaucoup' for 'thank you very much'.", "Lesson 1"),
    ("fr", "vocabulary", "Livre", "Book", "LEE-vruh", "Je lis un bon livre.", "Masculine noun: 'le livre' (the book).", "Lesson 2"),
    ("fr", "phrases", "S'il vous plait", "Please (formal)", "seel voo PLEH", "Un the, s'il vous plait.", "Use 's'il te plait' with friends and family.", "Lesson 1"),
    ("fr", "phrases", "Ou est la gare?", "Where is the train station?", "oo eh lah GAHR", "Excusez-moi, ou est la gare?", "Polite question starter when asking directions.", "Lesson 2"),
    ("fr", "phrases", "Je ne comprends pas", "I do not understand", "zhuh nuh kohm-PRAHN pah", "Desole, je ne comprends pas.", "Standard negative frame 'ne ... pas' around the verb.", "Lesson 2"),
    ("fr", "grammar", "Ne ... pas (Negation)", "Wraps around the conjugated verb to negate", "nuh ... pah", "Je parle. -> Je ne parle pas.", "Place 'ne' before the verb and 'pas' immediately after it.", "Lesson 1"),
    ("fr", "grammar", "Articles: Le / La / Les", "Definite articles ('the') by gender & plural", "luh / lah / lay", "Le chat, la maison, les amis.", "French nouns have grammatical gender: masculine (le) or feminine (la).", "Lesson 2"),
    # German
    ("de", "vocabulary", "Guten Tag", "Good day / Hello", "GOO-ten tahk", "Guten Tag, wie geht es Ihnen?", "Polite daytime greeting in German-speaking countries.", "Lesson 1"),
    ("de", "vocabulary", "Danke", "Thank you", "DAHN-kuh", "Danke schon fur die Hilfe.", "Use 'Vielen Dank' to express warm thanks.", "Lesson 1"),
    ("de", "vocabulary", "Kaffee", "Coffee", "KAH-feh", "Ich trinke morgens Kaffee.", "Masculine noun: 'der Kaffee'.", "Lesson 2"),
    ("de", "phrases", "Wie geht es dir?", "How are you? (informal)", "vee gayt ehs deer", "Hallo Lukas, wie geht es dir?", "Reply with 'Mir geht es gut, danke!'", "Lesson 1"),
    ("de", "phrases", "Ich mochte bestellen", "I would like to order", "ikh MUKH-tuh beh-SHTEL-en", "Entschuldigung, ich mochte bestellen.", "Polite restaurant phrase using 'mochte' (would like).", "Lesson 2"),
    ("de", "grammar", "V2 Word Order", "Conjugated verb always sits in 2nd position", "verb-second rule", "Heute lerne ich Deutsch.", "When a time word starts the sentence, the subject moves after the verb.", "Lesson 1"),
    ("de", "grammar", "Noun Capitalization", "All German nouns begin with a capital letter", "capitalized nouns", "Der Hund schlaft im Haus.", "Capitalizing nouns makes subjects and objects easy to spot.", "Lesson 2"),
    # Japanese
    ("ja", "vocabulary", "Konnichiwa", "Hello / Good afternoon", "kohn-nee-chee-wah", "Konnichiwa! Genki desu ka?", "Daytime greeting written in Hiragana as こんにちは.", "Lesson 1"),
    ("ja", "vocabulary", "Arigatou", "Thank you", "ah-ree-gah-toh", "Arigatou gozaimasu.", "Add 'gozaimasu' to make it polite.", "Lesson 1"),
    ("ja", "vocabulary", "Mizu", "Water", "mee-zoo", "Mizu o kudasai.", "Essential word for dining and daily life.", "Lesson 2"),
    ("ja", "phrases", "Ogenki desu ka?", "How are you?", "oh-gen-kee des-kah", "Tanaka-san, ogenki desu ka?", "Polite check-in; reply 'Genki desu' (I'm well).", "Lesson 1"),
    ("ja", "phrases", "Sumimasen", "Excuse me / Sorry", "soo-mee-mah-sen", "Sumimasen, kore wa ikura desu ka?", "Used to get attention, apologize, or say thanks.", "Lesson 2"),
    ("ja", "grammar", "Topic Particle 'wa'", "Marks the topic of the sentence", "wah (written ha)", "Watashi wa gakusei desu.", "Translates roughly to 'As for [topic], ...'.", "Lesson 1"),
    ("ja", "grammar", "Verb at the End (SOV)", "Subject-Object-Verb sentence structure", "S-O-V order", "Watashi wa nihongo o benkyou shimasu.", "Verbs always appear at the end of a Japanese clause.", "Lesson 2"),
    # Hindi
    ("hi", "vocabulary", "Namaste", "Hello / Greetings", "nuh-mus-TEH", "Namaste, aap kaise hain?", "Respectful greeting used at any time of day.", "Lesson 1"),
    ("hi", "vocabulary", "Dhanyavaad", "Thank you", "dhun-yuh-VAAD", "Aapki madad ke liye dhanyavaad.", "Formal word for 'thank you' ('Shukriya' is also common).", "Lesson 1"),
    ("hi", "vocabulary", "Paani", "Water", "PAA-nee", "Mujhe ek gilaas paani chahiye.", "Everyday essential word.", "Lesson 2"),
    ("hi", "phrases", "Aap kaise hain?", "How are you? (polite)", "aap KAY-seh hain", "Namaste, aaj aap kaise hain?", "Use 'kaisi hain' when addressing a woman.", "Lesson 1"),
    ("hi", "phrases", "Iska daam kya hai?", "What is the price of this?", "is-kaa daam kyaa hai", "Bhaiya, iska daam kya hai?", "Useful phrase when shopping at markets.", "Lesson 2"),
    ("hi", "grammar", "Postpositions (mein, par, se)", "Come after the noun instead of before", "post-position", "Main ghar mein hoon. (I am at home.)", "English uses prepositions ('in home'), Hindi uses postpositions ('home in').", "Lesson 1"),
    ("hi", "grammar", "SOV Sentence Order", "Subject + Object + Verb ordering", "S-O-V order", "Main Hindi seekh raha hoon.", "The main verb and auxiliary sit at the end of the sentence.", "Lesson 2"),
]


@contextmanager
def get_connection(db_path: Path | str = DEFAULT_DB_PATH) -> Iterator[sqlite3.Connection]:
    """Open a SQLite connection with row dictionary access and close it on exit."""
    conn = sqlite3.connect(str(db_path))
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


def init_db(db_path: Path | str = DEFAULT_DB_PATH, seed_if_new: bool = True) -> None:
    """Create schema tables and seed starter lessons if the database is new."""
    db_file = Path(db_path)
    is_new_db = not db_file.exists()

    with get_connection(db_file) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS cards (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                language_code TEXT NOT NULL,
                category TEXT NOT NULL CHECK (category IN ('vocabulary', 'phrases', 'grammar')),
                term TEXT NOT NULL,
                translation TEXT NOT NULL,
                pronunciation TEXT NOT NULL DEFAULT '',
                example_sentence TEXT NOT NULL DEFAULT '',
                notes TEXT NOT NULL DEFAULT '',
                lesson_name TEXT NOT NULL DEFAULT 'Lesson 1',
                mastered INTEGER NOT NULL DEFAULT 0 CHECK (mastered IN (0, 1)),
                times_reviewed INTEGER NOT NULL DEFAULT 0 CHECK (times_reviewed >= 0),
                last_reviewed_at TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS quiz_attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                language_code TEXT NOT NULL,
                category TEXT NOT NULL,
                total_questions INTEGER NOT NULL CHECK (total_questions > 0),
                correct_answers INTEGER NOT NULL CHECK (correct_answers >= 0),
                score_percent INTEGER NOT NULL CHECK (score_percent BETWEEN 0 AND 100),
                attempted_date TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        conn.commit()

    if is_new_db and seed_if_new:
        seed_curriculum(db_file)
    elif seed_if_new:
        ensure_missing_seeds(db_file)


def ensure_missing_seeds(db_path: Path | str = DEFAULT_DB_PATH) -> int:
    """Backfill newly added starter language packs if missing from an existing database."""
    packs = [("en", ENGLISH_SEED_CARDS), ("hi-en", HINDI_TO_ENGLISH_CARDS)]
    inserted = 0
    with get_connection(db_path) as conn:
        for lang_code, rows in packs:
            existing = conn.execute(
                "SELECT COUNT(*) FROM cards WHERE language_code = ?",
                (lang_code,),
            ).fetchone()[0]
            if existing == 0:
                conn.executemany(
                    """
                    INSERT INTO cards (
                        language_code, category, term, translation, pronunciation,
                        example_sentence, notes, lesson_name
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    rows,
                )
                inserted += len(rows)
        conn.commit()
    return inserted


def seed_curriculum(db_path: Path | str = DEFAULT_DB_PATH) -> int:
    """Insert built-in multi-language lessons if the cards table is empty."""
    with get_connection(db_path) as conn:
        count = conn.execute("SELECT COUNT(*) FROM cards").fetchone()[0]
        if count > 0:
            return 0
        conn.executemany(
            """
            INSERT INTO cards (
                language_code, category, term, translation, pronunciation,
                example_sentence, notes, lesson_name
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            SEED_CARDS,
        )
        conn.commit()
        return len(SEED_CARDS)


def _row_to_dict(row: sqlite3.Row) -> dict[str, Any]:
    data = {key: row[key] for key in row.keys()}
    if "mastered" in data:
        data["mastered"] = bool(data["mastered"])
    return data


def _validate_language(language_code: str | None) -> str:
    code = str(language_code or "es").strip().lower()
    if code not in LANGUAGES:
        raise ValueError(f"Unsupported language '{code}'. Choose from: {', '.join(LANGUAGES)}.")
    return code


def list_languages() -> list[dict[str, str]]:
    """Return supported language metadata."""
    return list(LANGUAGES.values())


def list_cards(
    db_path: Path | str = DEFAULT_DB_PATH,
    language_code: str | None = None,
    category: str | None = None,
    lesson_name: str | None = None,
    search: str | None = None,
) -> list[dict[str, Any]]:
    """Return learning cards filtered by language, category, lesson, or search term."""
    clauses: list[str] = []
    params: list[Any] = []

    if language_code:
        clauses.append("language_code = ?")
        params.append(_validate_language(language_code))
    if category:
        cat = category.strip().lower()
        if cat not in VALID_CATEGORIES:
            raise ValueError("category must be 'vocabulary', 'phrases', or 'grammar'.")
        clauses.append("category = ?")
        params.append(cat)
    if lesson_name:
        clauses.append("lesson_name = ?")
        params.append(lesson_name.strip())
    if search:
        term = f"%{search.strip()}%"
        clauses.append("(term LIKE ? OR translation LIKE ? OR notes LIKE ?)")
        params.extend([term, term, term])

    where_sql = f"WHERE {' AND '.join(clauses)}" if clauses else ""
    with get_connection(db_path) as conn:
        rows = conn.execute(
            f"""
            SELECT * FROM cards
            {where_sql}
            ORDER BY lesson_name ASC, id ASC
            """,
            params,
        ).fetchall()
    return [_row_to_dict(r) for r in rows]


def create_card(payload: dict[str, Any], db_path: Path | str = DEFAULT_DB_PATH) -> dict[str, Any]:
    """Create a custom flashcard / lesson item."""
    if not isinstance(payload, dict):
        raise ValueError("Request body must be a JSON object.")

    language_code = _validate_language(payload.get("language_code"))
    category = str(payload.get("category") or "vocabulary").strip().lower()
    if category not in VALID_CATEGORIES:
        raise ValueError("category must be 'vocabulary', 'phrases', or 'grammar'.")

    term = str(payload.get("term") or "").strip()
    translation = str(payload.get("translation") or "").strip()
    if not term or not translation:
        raise ValueError("Both 'term' and 'translation' are required.")

    pronunciation = str(payload.get("pronunciation") or "").strip()[:120]
    example_sentence = str(payload.get("example_sentence") or "").strip()[:240]
    notes = str(payload.get("notes") or "").strip()[:300]
    lesson_name = str(payload.get("lesson_name") or "Custom").strip()[:40] or "Custom"

    with get_connection(db_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO cards (
                language_code, category, term, translation, pronunciation,
                example_sentence, notes, lesson_name
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (language_code, category, term[:120], translation[:200], pronunciation, example_sentence, notes, lesson_name),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM cards WHERE id = ?", (cursor.lastrowid,)).fetchone()
    return _row_to_dict(row)


def review_card(card_id: int, mastered: bool, db_path: Path | str = DEFAULT_DB_PATH) -> dict[str, Any] | None:
    """Update a card's mastery flag and increment review counter."""
    now_iso = datetime.now().isoformat(timespec="seconds")
    with get_connection(db_path) as conn:
        existing = conn.execute("SELECT id FROM cards WHERE id = ?", (card_id,)).fetchone()
        if existing is None:
            return None
        conn.execute(
            """
            UPDATE cards
            SET mastered = ?,
                times_reviewed = times_reviewed + 1,
                last_reviewed_at = ?
            WHERE id = ?
            """,
            (1 if mastered else 0, now_iso, card_id),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM cards WHERE id = ?", (card_id,)).fetchone()
    return _row_to_dict(row)


def delete_card(card_id: int, db_path: Path | str = DEFAULT_DB_PATH) -> bool:
    """Delete a card by id."""
    with get_connection(db_path) as conn:
        cursor = conn.execute("DELETE FROM cards WHERE id = ?", (card_id,))
        conn.commit()
        return cursor.rowcount > 0


def record_quiz_attempt(payload: dict[str, Any], db_path: Path | str = DEFAULT_DB_PATH) -> dict[str, Any]:
    """Validate and save a completed quiz attempt."""
    if not isinstance(payload, dict):
        raise ValueError("Request body must be a JSON object.")

    language_code = _validate_language(payload.get("language_code"))
    category = str(payload.get("category") or "all").strip().lower()
    if category != "all" and category not in VALID_CATEGORIES:
        raise ValueError("category must be 'all', 'vocabulary', 'phrases', or 'grammar'.")

    try:
        total_questions = int(payload.get("total_questions", 0))
        correct_answers = int(payload.get("correct_answers", 0))
    except (TypeError, ValueError) as exc:
        raise ValueError("total_questions and correct_answers must be integers.") from exc

    if total_questions <= 0:
        raise ValueError("total_questions must be positive.")
    if correct_answers < 0 or correct_answers > total_questions:
        raise ValueError("correct_answers must be between 0 and total_questions.")

    score_percent = round((correct_answers / total_questions) * 100)
    attempted_date = str(payload.get("attempted_date") or date.today().isoformat()).strip()

    with get_connection(db_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO quiz_attempts (
                language_code, category, total_questions, correct_answers, score_percent, attempted_date
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            (language_code, category, total_questions, correct_answers, score_percent, attempted_date),
        )
        conn.commit()
        row = conn.execute("SELECT * FROM quiz_attempts WHERE id = ?", (cursor.lastrowid,)).fetchone()
    return _row_to_dict(row)


def get_progress_summary(
    language_code: str = "es",
    db_path: Path | str = DEFAULT_DB_PATH,
) -> dict[str, Any]:
    """Return card mastery stats, category breakdown, and quiz progress for a language."""
    lang = _validate_language(language_code)

    with get_connection(db_path) as conn:
        card_rows = conn.execute(
            """
            SELECT category, mastered, times_reviewed, last_reviewed_at
            FROM cards
            WHERE language_code = ?
            """,
            (lang,),
        ).fetchall()

        quiz_rows = conn.execute(
            """
            SELECT * FROM quiz_attempts
            WHERE language_code = ?
            ORDER BY id DESC
            LIMIT 15
            """,
            (lang,),
        ).fetchall()

        all_quiz_stats = conn.execute(
            """
            SELECT COUNT(*) AS count, COALESCE(AVG(score_percent), 0) AS avg_score
            FROM quiz_attempts
            WHERE language_code = ?
            """,
            (lang,),
        ).fetchone()

    total_cards = len(card_rows)
    mastered_cards = sum(1 for r in card_rows if r["mastered"] == 1)
    total_reviews = sum(int(r["times_reviewed"]) for r in card_rows)
    today_prefix = date.today().isoformat()
    reviewed_today = sum(1 for r in card_rows if str(r["last_reviewed_at"]).startswith(today_prefix))

    categories_map: dict[str, dict[str, int]] = {
        "vocabulary": {"total": 0, "mastered": 0},
        "phrases": {"total": 0, "mastered": 0},
        "grammar": {"total": 0, "mastered": 0},
    }
    for r in card_rows:
        cat = r["category"]
        if cat in categories_map:
            categories_map[cat]["total"] += 1
            if r["mastered"] == 1:
                categories_map[cat]["mastered"] += 1

    return {
        "language": LANGUAGES[lang],
        "total_cards": total_cards,
        "mastered_cards": mastered_cards,
        "mastery_percent": round((mastered_cards / total_cards) * 100) if total_cards else 0,
        "total_reviews": total_reviews,
        "reviewed_today": reviewed_today,
        "categories": categories_map,
        "quizzes_taken": int(all_quiz_stats["count"]),
        "avg_quiz_score": round(float(all_quiz_stats["avg_score"])),
        "recent_quizzes": [_row_to_dict(r) for r in quiz_rows],
    }
