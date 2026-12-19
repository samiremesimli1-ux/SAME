# Architecture
React (static build, same-origin API and session cookie) → FastAPI → SQLite WAL (sessions, users, courses, lectures, note_versions, access, review_access, commission, audit). One background job worker claims queued jobs durably. On restart unfinished processing gets queued again; uploads resume from committed bytes. Avoid multiple Uvicorn workers with this single-process startup recovery.

Media: a lecture ID determines a private directory. Upload is ordered 8 MiB chunks; server does not trust extension/declared duration. Media is never served by StaticFiles; routes verify ownership and reviewer role. Derived WAV ASR audio is temporary. Retained snapshots and notes have an independent lifecycle; deleting original media removes the ability to recheck the full recording. Visual images can include identifiable information; teacher must inspect shared materials. No identity inference.

Pipeline: ffprobe → original PCM + denoised copy → Faster-Whisper/VAD → optional diarization → periodic + scene frames → local Ollama vision → per-chunk text AI → corrected transcript + structured notes → evidence observations → criterion-specific rubric suggestion → validation → human review. No model API key on frontend. AI URL is server configured.

PDF source: BDU YENİ mühazirə qiymətləndirmə İsmayıl - bal şərhi ilə.pdf, pp. 1–9. Criteria and band maxima in rubric.py, comparison rows pp. 1–2, levels pp. 4,8–9, commission average p. 5. Text condensed; numeric ranges checked individually. Counts: 4 + 4 + 3 + 2 + 3 = 16.
