# Token-Based Authentication

This application now uses token-based authentication instead of cookies/sessions. Here's how to use it:

## TL:DR

1. `GET /api/auth/login` returns `redirect_string` and `request_token`.
2. The frontend sends the user to Wikimedia. Wikidata returns the browser to
   the frontend `/oauth-callback`, which `POST`s `/api/oauth-callback` with
   the request token and the callback query string.
3. The API returns a JWT. Send it as `Authorization: Bearer <token>`.
4. `POST /api/auth/logout` invalidates the stored `temp_token`.

Writes (`POST /lexeme/audio/add`, `PATCH /users/<id>`) require a token.
The JWT embeds the MediaWiki OAuth access token so the backend can
`wbcreateclaim` P443 on a lexeme form as that user. Commons and Wikidata
**reads** do not need a token.

`POST /lexeme/audio/add` body:

```json
{
  "formid": "L123-F1",
  "filename": "LL-Q33578 (ibo)-Ada-ulo.wav",
  "lang_wdqid": "Q33578",
  "variety_qid": "Q123"
}
```

`filename` is an existing Commons file (no upload). Optional `variety_qid`
is stored as qualifier P5237. Language is stored as qualifier P407.
A local contribution row is written only after the P443 claim succeeds.

Password `action=login` / `clientlogin` is not supported.

OAuth consumer: **Wikidata**, so `wbcreateclaim` can add P443 on a lexeme form.
Set `CONSUMER_KEY` and `CONSUMER_SECRET` in `.env`. The consumer callback
already registered on Wikidata is
`https://wdaudiolex-api.toolforge.org/api/oauth-callback`. Leave it there.

## Authentication Flow

### 1. Initiate Login

**GET** `/api/auth/login`

Returns:

```json
{
  "redirect_string": "https://meta.wikimedia.org/w/index.php?title=Special:OAuth/authorize&oauth_token=...",
  "request_token": "{\"key\":\"...\",\"secret\":\"...\"}"
}
```

### 2. OAuth Callback

Wikidata's Allow button sends the browser to the registered callback,
`GET /api/oauth-callback?oauth_verifier=...&oauth_token=...`. That GET
redirects to the frontend `/oauth-callback` with the same query string.
The frontend reads `oauth_token` and `oauth_verifier` and POSTs them,
together with the request token stored before the redirect.

**GET** `/api/oauth-callback`

This is the Wikidata consumer callback. The response is a `302` to
`{frontend origin}/oauth-callback` with the same query string. The
request token lives in the browser, so this GET redirects and leaves the
exchange to the POST below. A missing verifier is the frontend's error.
`DEV_FE_URL` is used when `IS_DEV=true`; otherwise `PROD_FE_URL`. On
Toolforge, `IS_DEV=false` so the browser returns to
`https://wdaudiolex.toolforge.org/oauth-callback`.

**POST** `/api/oauth-callback`

Request body:

```json
{
  "request_token": "{\"key\":\"...\",\"secret\":\"...\"}",
  "query_string": "oauth_token=...&oauth_verifier=..."
}
```

Returns:

```json
{
  "token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "username": "your_username",
  "pref_langs": "de,en"
}
```

### 3. Using the Token

Include the token in your API requests using one of these methods:

#### Option A: Authorization Header (Recommended)

```bash
Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...
```

#### Option B: Custom Header (Backward Compatibility)

```bash
x-access-tokens: eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...
```

### 4. Logout

**POST** `/api/auth/logout`

Request body:

```json
{
  "token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

## Example Usage

### Frontend (Next.js/React)

```javascript
// Login flow
const loginResponse = await fetch('/api/auth/login');
const { redirect_string, request_token } = await loginResponse.json();

// Redirect user to OAuth
window.location.href = redirect_string;

// After OAuth callback, exchange for token
const tokenResponse = await fetch('/api/oauth-callback', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    request_token: request_token,
    query_string: window.location.search.substring(1)
  })
});
const { token } = await tokenResponse.json();

// Store token (localStorage, sessionStorage, etc.)
localStorage.setItem('auth_token', token);

// Use token for authenticated requests
const usersResponse = await fetch('/api/users/', {
  headers: {
    'Authorization': `Bearer ${token}`
  }
});
```

### Backend API Calls

```python
import requests

# Make authenticated request
headers = {
    'Authorization': f'Bearer {token}'
}
response = requests.get('http://localhost:5000/api/users/', headers=headers)
```

## Token Structure

The JWT token contains:

- `token`: User's temporary token for database lookup
- `access_token`: OAuth access token for Wikidata API calls
- `exp`: Expiration time (45 minutes from creation)

## Security Notes

- Tokens expire after 45 minutes
- Tokens are invalidated on logout
- Always use HTTPS in production
- Store tokens securely on the client side
- Never expose tokens in URLs or logs

## Local OAuth Configuration

To enable local OAuth login, the backend requires the following environment variables:

- `CONSUMER_KEY`
- `CONSUMER_SECRET`

Obtain both values from the maintainer responsible for the WDAudioLex Wikidata OAuth consumer. Do not generate new credentials or reuse credentials from another environment without the maintainer's guidance.

These values are loaded from the backend `.env` file. Keep them private and never include their actual values in documentation, source code, or commits.

For local development, set `IS_DEV=true` and configure `DEV_FE_URL` to point to the running frontend.
