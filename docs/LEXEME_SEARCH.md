# Lexeme Search API
## Overview
The lexeme search endpoint allows clients to search Wikidata for lexemes matching a word in a specified language. It returns matching lexemes and their forms, including grammatical information and whether each form already has an audio recording.
**Endpoint:** `POST /search-lexemes`
## Request
The endpoint accepts a JSON request body with the following fields:
| Field | Type | Required | Description |
|---|---|---|---|
| `lang` | String | Yes | Language code, such as `ig` for Igbo. |
| `word` | String | Yes | The word to search for. |
### Example request
```json
{
  "lang": "ig",
  "word": "ụlọ"
}
```
## Response
A successful request returns HTTP `200` and a list of matching lexemes and their forms.
Each matching form includes:
| Field | Type | Description |
|---|---|---|
| `form_id` | String | Wikidata form identifier, such as `L123-F1`. |
| `representation` | String | Written representation of the form. |
| `grammatical_features` | Array | Grammatical features associated with the form. |
| `already_has_audio` | Boolean | Indicates whether the form already has an audio recording. |
### Example response
```json
{
  "results": [
    {
      "lexeme_id": "L123",
      "form_id": "L123-F1",
      "representation": "ụlọ",
      "grammatical_features": [],
      "already_has_audio": false
    }
  ]
}
```
The identifiers and values above are illustrative examples.
## No matching lexemes
If the supplied word does not match any lexemes, the endpoint returns HTTP `200` with an empty results list.
Example:
```json
{
  "results": []
}
```
An empty result does not indicate a server error. It simply means that no matching lexemes were found.
## Wikidata interaction
The endpoint searches Wikidata for matching lexemes and retrieves their forms and associated information.
**Searching is read-only.** It does not create, edit, or otherwise write any data to Wikidata.
Audio recordings are not uploaded or added as part of the search operation.
