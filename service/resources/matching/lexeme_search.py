from flask import abort, request
from flask_restful import Resource

from service.resources.wikidata.utils import get_lexemes, search_lexeme_ids
from service.utils.languages import (
    LanguageNotResolved,
    resolve_language,
    wikidata_lang_code,
)
from service.utils.matching import form_has_audio, form_representation
from service.utils.request_lang import get_ui_lang


class LexemeSearchPost(Resource):
    def post(self):
        body = request.get_json(silent=True) or {}
        lang = body.get("lang")
        word = body.get("word")

        if not isinstance(lang, str) or not lang.strip():
            abort(400, "lang is required")

        if not isinstance(word, str) or not word.strip():
            abort(400, "word is required")

        try:
            language = resolve_language(lang.strip(), body.get("ui_lang") or get_ui_lang(request))
        except LanguageNotResolved as error:
            abort(400, str(error))

        lang_code = wikidata_lang_code(language)
        search_result = search_lexeme_ids(word.strip(), lang_code)

        if isinstance(search_result, dict):
            if search_result.get("error"):
                abort(502, str(search_result["error"]))
            lexeme_ids = search_result.get("ids") or []
        else:
            lexeme_ids = search_result or []

        if not lexeme_ids:
            return {"results": []}, 200

        lexemes = get_lexemes(lexeme_ids)
        if isinstance(lexemes, dict) and lexemes.get("error"):
            abort(502, str(lexemes["error"]))

        results = []
        for lexeme in lexemes:
            for form in lexeme.get("forms") or []:
                results.append({
                    "lexeme_id": lexeme.get("id"),
                    "form_id": form.get("id"),
                    "representation": form_representation(form, lang_code),
                    "grammatical_features": form.get("grammaticalFeatures") or [],
                    "already_has_audio": form_has_audio(form),
                })

        return {"results": results}, 200
