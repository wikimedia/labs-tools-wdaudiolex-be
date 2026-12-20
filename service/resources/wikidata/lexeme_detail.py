from flask import abort, request
from flask_restful import Resource

from common import base_url
from service.resources.utils import make_api_request
from service.resources.wikidata.utils import LEXEME_ID_RE, QID_RE, get_lexemes
from service.utils.request_lang import get_ui_lang


def _entity_labels(lexeme, ui_lang):
    qids = [lexeme.get("language"), lexeme.get("lexicalCategory")]
    for form in lexeme.get("forms") or []:
        qids.extend(form.get("grammaticalFeatures") or [])
    qids = list(dict.fromkeys(
        qid for qid in qids if isinstance(qid, str) and QID_RE.fullmatch(qid)
    ))
    if not qids:
        return {}

    languages = "|".join(dict.fromkeys((ui_lang, "en")))
    payload = make_api_request(base_url, {
        "action": "wbgetentities",
        "ids": "|".join(qids),
        "props": "labels",
        "languages": languages,
        "format": "json",
    })
    if payload.get("error"):
        return {}

    labels = {}
    for qid, entity in (payload.get("entities") or {}).items():
        entity_labels = entity.get("labels") or {}
        label = entity_labels.get(ui_lang) or entity_labels.get("en")
        if label and label.get("value"):
            labels[qid] = label["value"]
    return labels


class LexemeDetailGet(Resource):
    def get(self, lexeme_id):
        if not LEXEME_ID_RE.fullmatch(lexeme_id):
            abort(400, "Invalid lexeme ID")

        lexeme_id = lexeme_id.upper()
        result = get_lexemes([lexeme_id])
        if isinstance(result, dict) and result.get("error"):
            abort(502, str(result["error"]))
        if not result:
            abort(404, "Lexeme not found")

        lexeme = result[0]
        return {
            "lexeme": lexeme,
            "labels": _entity_labels(lexeme, get_ui_lang(request)),
        }, 200
