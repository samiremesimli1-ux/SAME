# Production release checklist
Functional single-server pilot codebase, not an audited production service. Public deployment requires infrastructure configuration and testing. No unlimited free infrastructure or guaranteed AI accuracy.

## Validation
- Process consented Azerbaijani lectures: clean/noisy, accents, 90-minute math, chemistry, code, slides, handwritten boards, low light. Compare ASR WER/CER with human reference; evaluate formulas symbol-by-symbol.
- Calibrate rubric proposals against experts, measure evidence precision and inter-rater agreement. Do not make personnel decisions solely from AI proposals. Assess bias, accessibility and privacy. Missing evidence must not become zero; don't normalize partial scores to 100.
- Test 5 GB upload, interruptions, resume, malformed media, overload, disk-full, provider timeout, restart, GPU compatibility, model context and processing latency. Configured size/time limits are enforced; throughput is not certified.
- Verify keyframe clarity/coverage. Audio-only cannot reveal visual content; use additional documents and human observations.

## Security
Implemented: salted scrypt passwords, opaque hashed server-side sessions, HttpOnly SameSite cookies, production Secure cookies, same-origin/CSRF checks, login throttling, object-level authorization, role separation, restricted reviewer assignment, hashed share tokens, private media routes, per-file and account quotas, parameterized SQL, CSP, notes version history, audit events.
Not provided: institutional SSO/email verification, email password recovery, MFA, malware scanning, comprehensive audit UI, application-level encryption at rest, formal compliance or independent penetration test. Reset passwords with backend.manage reset-password. Restrict server access, encrypt volumes/backups, verify model licenses and data-processing obligations before commercialization. 
Treat media and PDF as untrusted. Run FFmpeg/PDF parsing in restricted, patched nonroot isolated processes; Docker is basic containment, not complete sandbox. Set reverse-proxy body/read/rate/concurrency limits and total job quotas, tenant storage and secret management. SQLite pilot separates objects by authenticated ownership, not complete multi-organization enterprise tenancy. Do not expose Ollama or database ports. Maintain dependencies and pin reviewed versions/images in actual rollout.

## Operations / scale
Pilot is single instance with single worker. For multi-node commercialization migrate SQLite → PostgreSQL with migrations, queue → Redis/Celery or equivalent durable claims/retries, local disk → encrypted S3-compatible private storage with signed URLs/lifecycle, workers → separate GPU instances, persistent metrics/logging/alerts. Add distributed rate limits, abuse monitoring, account deletion flow, retention policies and audit retention.
Stop server before full backup for consistent DB/media snapshot; run python scripts/backup.py (or copy named Docker volume while containers stopped). Test restore in separate isolated data directory. Backups and model caches can contain sensitive data; use access control and encryption. Restore by copying verified backup DB/media to new empty data folder while stopped.
Included Compose deploy uses CPU by default and assumes a controlled host. Docker images are not production-pinned; validate exact versions, network, proxy trust, and deployment before external access.

## Known scope limitations
- EN/RU navigation translated; some domain-specific labels and server feedback remain Azerbaijani.
- No guarantee of every board mark, handwriting or continuous gaze/behavior, correct math symbols, biometric identity, or speaker identity.
- Q&A uses language context and optional anonymous speaker tags; actual role needs review.
- PDF extraction does not OCR scanned syllabus PDFs. No external fact verification crawler; supplied references are used.
- No automatic emails, billing, LMS, YouTube downloader, avatar/TTS or chatbot/flashcards/quiz expansion in this pilot. Main scope is transcription, notes, extraction, academic evaluation and sharing.
- Administrator maintenance is CLI. Reviewer can record criterion review and distinct commission score. Formal institution workflow/signatures require additional implementation.
- ZIP includes built frontend but not model weights, GPU runtime or Python/node dependencies. Installation requires downloads. No real long-media AI performance benchmark performed.
