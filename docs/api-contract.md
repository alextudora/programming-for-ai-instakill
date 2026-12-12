# API Contract: Create Post

## Endpoint
`POST /api/posts`

## Description
Creates a new post authored by an existing user. This endpoint coordinates with the `PostService` boundary to validate business rules before interacting with the persistence layer.

## Request

**Headers:**
- `Content-Type: application/json`

**Body:**
```json
{
  "user_id": 123,
  "content": "This is my first post on InstaKill!"
}
```

## Successful Response

**Status Code:** `201 Created`

**Body:**
```json
{
  "id": 456,
  "user_id": 123,
  "content": "This is my first post on InstaKill!",
  "created_at": "2026-10-19T20:00:00Z"
}
```

## Expected Validation / Error Cases

- **400 Bad Request:**
  - If the `content` string is empty, missing, or consists only of whitespace.
  - If the `content` string exceeds the maximum allowed length of 500 characters.
- **404 Not Found:**
  - If the provided `user_id` does not correspond to an existing user in the database.
- **422 Unprocessable Entity:**
  - If the payload schema is invalid (e.g., `user_id` is an object/string instead of an integer, or required fields are missing).

# API Contract: Search Posts

## Endpoint
`GET /search`

## Description
Performs a semantic search over the existing posts using a pretrained embedding model and pure NumPy cosine similarity. Returns up to `limit` results ordered by similarity score (descending) and post ID (ascending) as a deterministic tie-breaker.

## Request

**Query Parameters:**
- `q` (string): Required. The semantic query to search for.
- `limit` (integer): Required. The maximum number of results to return.

## Successful Response

**Status Code:** `200 OK`

**Body:**
```json
{
  "query": "cheap dinner",
  "results": [
    {
      "post_id": 6,
      "user_id": 5,
      "content": "red-team week is going to be brutal, good luck everyone",
      "score": 0.10695818811655045
    }
  ]
}
```
## Expected Validation / Error Cases

- **400 Bad Request:**
  - If the `q` query parameter is missing or empty.
- **422 Unprocessable Entity:**
  - If required parameters (q, limit) are missing.
  - If limit is out of the allowed 1-20 range.


# API Contract: Get Feed

## Endpoint
`GET /feed`

## Description
Retrieves a customized feed of posts for a given user based on the selected strategy (`for_you` or `chronological`), avoiding the user's own posts and posts they have already liked.
## Request

**Query Parameters:**
- `user_id` (integer): Required. The ID of the user requesting the feed.
- `limit` (integer): Optional (default 20). Maximum number of posts to return (1 to 50).
- `strategy` (string): Optional (default `for_you`). Ranking strategy: `for_you` or `chronological`.

## Successful Response

**Status Code:** `200 OK`

**Body:**
```json
{
  "user_id": 1,
  "strategy": "for_you",
  "results": [
    {
      "post_id": 3,
      "user_id": 2,
      "content": "just shipped a cosine similarity search, feels great",
      "created_at": "2026-10-19T20:00:00Z",
      "score": 2.65
    }
  ]
}
```
## Expected Validation / Error Cases

- **404 Not Found:**
  - If the provided user_id does not exist in the database.
- **422 Unprocessable Entity:**
  - If limit is out of the allowed 1-50 range.
  - If an unknown strategy is provided.

# Week 9 moderation APIs

## `POST /funnyfy`

Request: `{"text":"<1..500 characters>"}`. Returns `{"original":"...","rewritten":"...","style":"pun|sarcasm|absurd","model":"..."}`. The local model must call the schema generated for `propose_rewrite`; the returned suggestion is never persisted. Invalid input returns `422`, an unavailable or timed out local server returns `503`, and a missing/invalid tool call after one retry returns `502`.

## Posts and spam status

`POST /posts` accepts `{"user_id":1,"content":"..."}` and returns the post with `spam_status`, one of `ok`, `spam`, or `unchecked`. Moderation never rejects or hides a post. `PATCH /posts/{id}?content=...` rechecks changed content and returns the new status. A filter error results in `unchecked`. Seeded and migrated posts default to `unchecked`. Feed and search ranking do not use this field.

## `POST /moderation/check`

Request is `{"text":"<1..500 characters>"}`. Runs both the specialist and LLM filters without saving. Each result contains `verdict` (the structured verdict or `null`) and `latency_ms`; LLM verdicts include `is_spam`, `category`, and `reason`. A failed filter returns a null verdict without suppressing the other result.
