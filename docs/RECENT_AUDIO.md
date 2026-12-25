# Recent Audio API

## Overview

This is the contract for a planned endpoint. It is not implemented yet.

The endpoint lists pronunciation audio added in one language during the last 7 days.

**Endpoint:** `GET /contributions/recent`

**Login:** Not required.

## Request

| Query parameter | Type | Required | Description |
|---|---|---|---|
| `lang_code` | String | Yes | Language code, such as `ig` for Igbo. |

### Example request

```
GET /contributions/recent?lang_code=ig
```

## Response

A successful request returns HTTP `200` and a list of items.

| Field | Type | Description |
|---|---|---|
| `form_id` | String | Wikidata form identifier, such as `L123-F1`. |
| `spelling` | String | Written representation of the form. |
| `audio_filename` | String | Name of the audio file. |
| `date` | String | Date and time the audio was added (ISO 8601, UTC). |

The response does not include the contributor's username.

### Example response

```json
[
  {
    "form_id": "L123-F1",
    "spelling": "ụlọ",
    "audio_filename": "example.wav",
    "date": "2026-12-24T10:30:00Z"
  }
]
```
