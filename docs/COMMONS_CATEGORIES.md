# Commons Category Filtering Contract(`GET /commons/files`)

## Overview

This document defines the API contract for filtering pronunciation audio files by Wikimedia Commons category in `GET /commons/files`. It aligns the backend helper (`list_lingua_libre_files` in `service/resources/commons/utils.py`) with the Home screen category control (`All` vs. a chosen category) and MediaWiki's [`API:Categorymembers`](https://www.mediawiki.org/wiki/API:Categorymembers).

## Endpoint Specification

```http
GET /commons/files
```


### Query Parameters

| Parameter | Type | Required | Default | Description |
| :--- | :--- | :--- | :--- | :--- |
| `iso3` *(existing)* | `string` | Yes | — | ISO 639-3 language code used to construct the default Lingua Libre category. |
| `category` *(new)* | `string` | No | `None` | Full Wikimedia Commons category title, including the `Category:` namespace prefix (e.g., `Category:Lingua Libre pronunciation-eng`). |
| `continue` *(existing)* | `string` | No | `None` | Pagination continuation token mapped to `gcmcontinue`. |
| `limit` *(existing)* | `integer` | No | `50` | Maximum number of file members requested per call (`gcmlimit`). |


## Behavior Rules

### 1. Default Behavior (`category` Omitted or Empty)

* When `category` is omitted, `null`, or an empty/whitespace-only string, `list_lingua_libre_files` uses the default category:

  ```text
  Category:Lingua Libre pronunciation-{iso3}
  ```
* This corresponds to the **`All`** option in the UI category selector.

### 2. Filtered Behavior (`category` Provided)

* When `category` is present and non-empty, its value is passed directly as `gcmtitle` to the Wikimedia Commons Action API using `generator=categorymembers`:

  ```python
  params = {
      "action": "query",
      "generator": "categorymembers",
      "gcmtitle": category or f"Category:Lingua Libre pronunciation-{iso3}",
      "gcmtype": "file",
      "gcmlimit": limit,
      "prop": "imageinfo",
      "iiprop": "url",
      "format": "json",
  }
  ```
* When a continuation token is provided, it is forwarded as `gcmcontinue`.
* Example request:

  ```http
  GET /commons/files?iso3=eng&category=Category:Lingua%20Libre%20pronunciation-eng
  ```

### 3. Unknown or Empty Categories

* When querying a `gcmtitle` that does not exist on Wikimedia Commons or contains no file members, MediaWiki omits `query.pages` (returning an empty result set with `200 OK`).
* `GET /commons/files` **must preserve this behavior**: an unknown, misspelled, or empty category returns `200 OK` with an empty `files` list rather than raising an unhandled exception or returning a `500 Internal Server Error`:

  ```json
  {
    "files": [],
    "continue": null
  }
  ```
* Only upstream request failures flagged by `_is_failed_request(payload)` (both `error` and `status_code` present) are passed through as errors.

## Response Shapes

### Standard Match (`200 OK`)

```json
{
  "files": [
    {
      "title": "File:LL-Q1860 (eng)-Vealhurl-albatross.wav",
      "url": "https://upload.wikimedia.org/wikipedia/commons/...",
      "iso3": "eng",
      "lang_qid": "Q1860",
      "speaker": "Vealhurl",
      "word": "albatross",
      "transcription": null
    }
  ],
  "continue": "file|4c4c..."
}
```

### Unknown or Empty Category (`200 OK`)

```json
{
  "files": [],
  "continue": null
}
```