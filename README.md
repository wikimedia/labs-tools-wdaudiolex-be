# WDAudioLex Backend

Flask-RESTful service that matches Lingua Libre pronunciation files on
Wikimedia Commons to Wikidata lexeme forms and adds **P443** statements.

## Docs

- [Backend plan](docs/BACKEND_PLAN.md)
- [Phase tasks](docs/TASKS.md)
- [Authentication](docs/AUTHENTICATION.md)
- [Wikidata Lexeme Pronunciation Queries](docs/wikidata_lexeme_pronunciation_queries.md)
- Swagger UI: `http://localhost:5000/api` after the server is running
- OpenAPI: [swagger/config.json](swagger/config.json)
- Postman: [postman/WDAudioLex-BE.postman_collection.json](postman/WDAudioLex-BE.postman_collection.json)
(import this file, not the environment file). Optional env:
[postman/WDAudioLex-BE.postman_environment.json](postman/WDAudioLex-BE.postman_environment.json)

## Requirements

- Python 3.12 or newer

## Setup

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
cp .env.example .env
python create_db.py
python app.py
```

If port 5000 is busy:

```bash
python app.py -p 5001
```

Or set `PORT=5001` in `.env`. Then open `http://localhost:5001/api`.

The API prefix is `/api`. `GET /` redirects there. `GET /api/health` is the
liveness check.

By default, `GET /commons/files` retrieves audio files from the Lingua Libre
pronunciation category for the requested language. You can specify a different
Wikimedia Commons category using the `category` parameter. See the
[Commons Category Filtering Contract](docs/COMMONS_CATEGORIES.md) for details.

`GET /commons/files` accepts the following query parameters:

- `lang` (required): Specifies the language whose audio files should be retrieved.
- `limit` (optional): Sets the maximum number of files to return; defaults to 50 and must be between 1 and 100.
- `continue` (optional): Supplies the continuation token returned by a previous response to retrieve the next page of results.
- `speaker` (optional): Filters the results to files whose speaker name contains the supplied text, without regard to letter case.
- `category` (optional): Specifies a Wikimedia Commons category title beginning with `Category:`; when omitted, the language's default Lingua Libre pronunciation category is used, as explained in [the Commons Category Filtering Contract](docs/COMMONS_CATEGORIES.md).

## Tests

Run the backend tests from the backend repository root (`wdaudiolex-be/`):

```bash
pytest
```

## Toolforge

The API deploys: checkout in `~/www/python/src`, virtualenv in `~/www/python/venv`, and an interactive `toolforge/deploy.sh`, `python3.13`.

See [toolforge/README.md](toolforge/README.md).

## Layout

```bash
app.py                 # resource registration
common.py              # environment
create_db.py
service/               # Flask app, models, resources
swagger/config.json
postman/
docs/
tests/
```

Phase 3 is live: languages, Commons files, matching, OAuth, and
`POST /lexeme/audio/add`. Quality guards and engagement APIs land in later
phases listed in [docs/TASKS.md](docs/TASKS.md).

## Matching workflows

WDAudioLex supports two ways to connect a pronunciation recording to a Wikidata lexeme form:

1. **Audio-first:** Select an audio recording from Wikimedia Commons, then find and select the Wikidata lexeme form that matches the recording.
2. **Word-first:** Search for a word, select the appropriate Wikidata lexeme form from the results, then choose the pronunciation recording to associate with it.

Both workflows save the association through `POST /lexeme/audio/add`. The request identifies the selected lexeme form using its form ID.
