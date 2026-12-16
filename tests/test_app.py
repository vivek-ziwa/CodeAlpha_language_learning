"""Unit and HTTP handler tests for the Language Learning App."""

from __future__ import annotations

import io
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

import app
import db


class _InMemoryHandler(app.LanguageRequestHandler):
    """Instantiate LanguageRequestHandler against in-memory buffers without sockets."""

    def __init__(self, method: str, target: str, server_obj: SimpleNamespace, body: bytes = b"") -> None:
        self.command = method
        self.path = target
        self.request_version = "HTTP/1.1"
        self.server = server_obj  # type: ignore[assignment]
        self.rfile = io.BytesIO(body)
        self.wfile = io.BytesIO()
        self.headers = {"Content-Length": str(len(body))}  # type: ignore[assignment]
        self.status_code: int | None = None
        self.response_headers: dict[str, str] = {}

    def send_response(self, code: int, message: str | None = None) -> None:  # noqa: ARG002
        self.status_code = int(code)

    def send_header(self, keyword: str, value: str) -> None:
        self.response_headers[keyword] = value

    def end_headers(self) -> None:
        return


class LanguageDatabaseTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmpdir.name) / "test_lang.db"
        db.init_db(self.db_path, seed_if_new=True)

    def tearDown(self) -> None:
        self.tmpdir.cleanup()

    def test_seed_and_filters(self) -> None:
        english = db.list_cards(db_path=self.db_path, language_code="en")
        self.assertGreaterEqual(len(english), 9)
        hindi_to_english = db.list_cards(db_path=self.db_path, language_code="hi-en")
        self.assertGreaterEqual(len(hindi_to_english), 9)
        spanish = db.list_cards(db_path=self.db_path, language_code="es")
        self.assertGreaterEqual(len(spanish), 9)
        grammar = db.list_cards(db_path=self.db_path, language_code="es", category="grammar")
        self.assertGreaterEqual(len(grammar), 2)
        self.assertTrue(all(c["category"] == "grammar" for c in grammar))

    def test_create_review_delete_card(self) -> None:
        created = db.create_card(
            {
                "language_code": "fr",
                "category": "phrases",
                "term": "Bonne nuit",
                "translation": "Good night",
                "pronunciation": "bun nwee",
                "example_sentence": "Bonne nuit, a demain!",
                "notes": "Said before going to sleep.",
            },
            db_path=self.db_path,
        )
        self.assertEqual(created["term"], "Bonne nuit")
        self.assertFalse(created["mastered"])

        reviewed = db.review_card(created["id"], mastered=True, db_path=self.db_path)
        self.assertIsNotNone(reviewed)
        self.assertTrue(reviewed["mastered"])
        self.assertEqual(reviewed["times_reviewed"], 1)

        self.assertTrue(db.delete_card(created["id"], db_path=self.db_path))
        self.assertFalse(db.delete_card(created["id"], db_path=self.db_path))

    def test_quiz_attempt_and_progress_summary(self) -> None:
        attempt = db.record_quiz_attempt(
            {
                "language_code": "de",
                "category": "vocabulary",
                "total_questions": 5,
                "correct_answers": 4,
            },
            db_path=self.db_path,
        )
        self.assertEqual(attempt["score_percent"], 80)

        summary = db.get_progress_summary(language_code="de", db_path=self.db_path)
        self.assertEqual(summary["quizzes_taken"], 1)
        self.assertEqual(summary["avg_quiz_score"], 80)
        self.assertIn("vocabulary", summary["categories"])

    def test_validation_errors(self) -> None:
        with self.assertRaises(ValueError):
            db.create_card({"language_code": "xx", "term": "Hi", "translation": "Hi"}, db_path=self.db_path)
        with self.assertRaises(ValueError):
            db.create_card({"language_code": "es", "term": "", "translation": "Hi"}, db_path=self.db_path)
        with self.assertRaises(ValueError):
            db.record_quiz_attempt(
                {"language_code": "es", "category": "all", "total_questions": 5, "correct_answers": 6},
                db_path=self.db_path,
            )


class LanguageHTTPHandlerTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmpdir.name) / "http_lang.db"
        db.init_db(self.db_path, seed_if_new=True)
        self.server_obj = SimpleNamespace(db_path=self.db_path, static_dir=app.STATIC_DIR)

    def tearDown(self) -> None:
        self.tmpdir.cleanup()

    def _dispatch(self, method: str, path: str, payload: dict | None = None) -> tuple[int, bytes]:
        body = json.dumps(payload).encode("utf-8") if payload is not None else b""
        handler = _InMemoryHandler(method, path, self.server_obj, body=body)
        getattr(handler, f"do_{method}")()
        assert handler.status_code is not None
        return handler.status_code, handler.wfile.getvalue()

    def _request_json(self, method: str, path: str, payload: dict | None = None) -> tuple[int, dict]:
        status, raw = self._dispatch(method, path, payload=payload)
        return status, json.loads(raw.decode("utf-8"))

    def test_static_and_api_lifecycle(self) -> None:
        status, html_bytes = self._dispatch("GET", "/")
        self.assertEqual(status, 200)
        self.assertIn("Language Learning", html_bytes.decode("utf-8"))

        status, langs = self._request_json("GET", "/api/languages")
        self.assertEqual(status, 200)
        self.assertEqual(len(langs["languages"]), 7)

        status, created = self._request_json(
            "POST",
            "/api/cards",
            payload={
                "language_code": "ja",
                "category": "vocabulary",
                "term": "Tomodachi",
                "translation": "Friend",
                "pronunciation": "toh-moh-dah-chee",
            },
        )
        self.assertEqual(status, 201)
        card_id = created["card"]["id"]

        status, reviewed = self._request_json(
            "POST",
            f"/api/cards/{card_id}/review",
            payload={"mastered": True},
        )
        self.assertEqual(status, 200)
        self.assertTrue(reviewed["card"]["mastered"])

        status, quiz = self._request_json(
            "POST",
            "/api/quizzes",
            payload={"language_code": "ja", "category": "all", "total_questions": 4, "correct_answers": 4},
        )
        self.assertEqual(status, 201)
        self.assertEqual(quiz["attempt"]["score_percent"], 100)

        status, progress = self._request_json("GET", "/api/progress?language=ja")
        self.assertEqual(status, 200)
        self.assertEqual(progress["avg_quiz_score"], 100)

        status, deleted = self._request_json("DELETE", f"/api/cards/{card_id}")
        self.assertEqual(status, 200)
        self.assertTrue(deleted["deleted"])


if __name__ == "__main__":
    unittest.main()
