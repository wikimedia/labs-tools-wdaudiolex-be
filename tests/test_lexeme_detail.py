import unittest
from unittest.mock import patch

from app import app


class TestLexemeDetailRoute(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    @patch("service.resources.wikidata.lexeme_detail.make_api_request")
    @patch("service.resources.wikidata.lexeme_detail.get_lexemes")
    def test_returns_lexeme_data(self, mock_get_lexemes, mock_api_request):
        lexeme = {
            "id": "L123",
            "language": "Q33578",
            "lexicalCategory": "Q24905",
            "lemmas": {"ig": {"value": "ụlọ"}},
            "senses": [{"id": "L123-S1", "glosses": {"ig": {"value": "house"}}}],
            "forms": [{
                "id": "L123-F1",
                "representations": {"ig": {"value": "ụlọ"}},
                "grammaticalFeatures": ["Q110786"],
                "claims": {"P443": [{"mainsnak": {"datavalue": {"value": "ulo.ogg"}}}]},
            }],
        }
        mock_get_lexemes.return_value = [lexeme]
        mock_api_request.return_value = {"entities": {
            "Q33578": {"labels": {"en": {"value": "Igbo"}}},
            "Q24905": {"labels": {"en": {"value": "noun"}}},
            "Q110786": {"labels": {"en": {"value": "singular"}}},
        }}

        response = self.client.get("/api/lexeme/L123")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["lexeme"], lexeme)
        self.assertEqual(response.get_json()["labels"]["Q24905"], "noun")

    @patch("service.resources.wikidata.lexeme_detail.make_api_request")
    @patch("service.resources.wikidata.lexeme_detail.get_lexemes")
    def test_normalizes_lowercase_lexeme_id(self, mock_get_lexemes, mock_api_request):
        mock_get_lexemes.return_value = [{"id": "L123"}]
        mock_api_request.return_value = {"entities": {}}

        response = self.client.get("/api/lexeme/l123")

        self.assertEqual(response.status_code, 200)
        mock_get_lexemes.assert_called_once_with(["L123"])

    def test_rejects_invalid_lexeme_id(self):
        response = self.client.get("/api/lexeme/not-a-lexeme")
        self.assertEqual(response.status_code, 400)

    @patch("service.resources.wikidata.lexeme_detail.get_lexemes")
    def test_returns_404_for_missing_lexeme(self, mock_get_lexemes):
        mock_get_lexemes.return_value = []

        response = self.client.get("/api/lexeme/L123")

        self.assertEqual(response.status_code, 404)
