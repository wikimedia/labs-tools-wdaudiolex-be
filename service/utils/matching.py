from difflib import SequenceMatcher
from functools import lru_cache

from service.utils.text import compare_key

CLOSE_RATIO = 0.78


def score_text(word, text):
    """Return exact, close, or None for one string against the search word."""
    target = compare_key(word)
    candidate = compare_key(text)
    if not target or not candidate:
        return None
    if target == candidate:
        return "exact"
    ratio = SequenceMatcher(None, target, candidate).ratio()
    if target.startswith(candidate) or candidate.startswith(target):
        ratio = max(ratio, 0.85)
    if ratio >= CLOSE_RATIO:
        return "close"
    return None


def best_confidence(word, texts):
    best = None
    for text in texts:
        score = score_text(word, text)
        if score == "exact":
            return "exact"
        if score == "close":
            best = "close"
    return best


def form_has_audio(form):
    claims = form.get("claims") or {}
    return bool(claims.get("P443"))


def _lemma_entry(lexeme, lang_code):
    lemmas = lexeme.get("lemmas") or {}
    if lang_code and lang_code in lemmas:
        return lemmas[lang_code]
    if lemmas:
        return next(iter(lemmas.values()))
    return {}


def lemma_value(lexeme, lang_code):
    return (_lemma_entry(lexeme, lang_code) or {}).get("value")


def lemma_language(lexeme, lang_code):
    entry = _lemma_entry(lexeme, lang_code) or {}
    return entry.get("language") or None


def lexeme_description(lexeme, lang_code):
    """First sense gloss, preferring the lexeme language, then any gloss."""
    preferred = None
    fallback = None
    for sense in lexeme.get("senses") or []:
        glosses = sense.get("glosses") or {}
        if lang_code and lang_code in glosses:
            value = (glosses[lang_code] or {}).get("value")
            if value and preferred is None:
                preferred = value
        for item in glosses.values():
            value = (item or {}).get("value")
            if value and fallback is None:
                fallback = value
        if preferred:
            break
    return preferred or fallback


def form_representation(form, lang_code):
    reps = form.get("representations") or {}
    if lang_code and lang_code in reps:
        return reps[lang_code].get("value")
    if reps:
        return next(iter(reps.values())).get("value")
    return None


def representation_values(form):
    return [
        item.get("value")
        for item in (form.get("representations") or {}).values()
        if item.get("value")
    ]


def lemma_values(lexeme):
    return [
        item.get("value")
        for item in (lexeme.get("lemmas") or {}).values()
        if item.get("value")
    ]


def sort_candidates(candidates):
    def key(item):
        confidence_rank = 0 if item.get("confidence") == "exact" else 1
        match_rank = 0 if item.get("matched_on") == "form" else 1
        audio_rank = 1 if item.get("already_has_audio") else 0
        return (
            confidence_rank,
            match_rank,
            audio_rank,
            item.get("form_id") or "",
        )

    return sorted(candidates, key=key)


@lru_cache(maxsize=512)
def _lexemes_for_spelling(spelling, lang_code):
    """Look up possible lexemes for a spelling, caching each lookup."""
    from service.resources.wikidata.utils import get_lexemes, search_lexeme_ids

    result = search_lexeme_ids(spelling, lang_code, limit=50)
    if not isinstance(result, dict) or result.get("error"):
        return ()

    lexemes = get_lexemes(result.get("ids") or [])
    if not isinstance(lexemes, list):
        return ()

    return tuple(
        (item.get("id"), item.get("language"),
         tuple(compare_key(value) for value in lemma_values(item)))
        for item in lexemes
    )


def find_own_lexeme_id(form, lexeme, language_qid, lang_code):
    """Find another same-language lexeme whose lemma matches this form."""
    spelling = form_representation(form, lang_code)
    key = compare_key(spelling)
    if not key or not lang_code or not language_qid:
        return None

    for other_id, other_language, other_lemmas in _lexemes_for_spelling(
        spelling, lang_code
    ):
        if other_id and other_id != lexeme.get("id") and other_language == language_qid and key in other_lemmas:
            return other_id
    return None


def candidates_from_lexeme(lexeme, word, language_qid, lang_code):
    """Build ranked form candidates for one lexeme in one language."""
    if language_qid and lexeme.get("language") != language_qid:
        return []

    lemma = lemma_value(lexeme, lang_code)
    lemma_score = best_confidence(word, lemma_values(lexeme))

    form_ids = [
        form.get("id")
        for form in lexeme.get("forms") or []
        if form.get("id")
    ]

    candidates = []
    for form in lexeme.get("forms") or []:
        form_score = best_confidence(word, representation_values(form))
        if form_score:
            confidence = form_score
            matched_on = "form"
        elif lemma_score:
            confidence = lemma_score
            matched_on = "lemma"
        else:
            continue

        candidate = {
            "lexeme_id": lexeme.get("id"),
            "form_id": form.get("id"),
            "form_ids": form_ids,
            "lemma": lemma,
            "lemma_language": lemma_language(lexeme, lang_code),
            "description": lexeme_description(lexeme, lang_code),
            "language_qid": lexeme.get("language"),
            "form_representation": form_representation(form, lang_code),
            "grammatical_features": form.get("grammaticalFeatures") or [],
            "confidence": confidence,
            "already_has_audio": form_has_audio(form),
            "matched_on": matched_on,
        }
        other_id = find_own_lexeme_id(
            form, lexeme, language_qid, lang_code
        )
        if other_id:
            candidate["own_lexeme_id"] = other_id
        candidates.append(candidate)

    return sort_candidates(candidates)
