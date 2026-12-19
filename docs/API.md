# API summary
All mutations require X-Sunbul-Request: 1 header and same-origin request. Session cookie is returned by register/login.
POST /api/register, /api/login, /api/logout; GET /api/me
POST/GET /api/courses; POST/GET /api/lectures; GET/DELETE /api/lectures/{id}
PUT /api/lectures/{id}/chunk?offset=n (raw bytes; max 8 MiB); POST /complete, /retry
GET /media, /visuals/{name}, /versions; PUT /notes; POST /versions/{version}/restore
POST /share, /unshare, /api/join (student token)
POST /reviewers; PUT /evaluation, /commission; GET /report, /export/{fmt}
POST /delete-media (optional acknowledge_unreviewed=true), /quality
POST /api/extract-pdf (multipart field file), GET /api/rubric, /api/health
Enable FastAPI OpenAPI documentation with ENABLE_DOCS=1 in .env for local developer use.
