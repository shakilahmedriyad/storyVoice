# API structure

The API uses a feature package with a small HTTP composition layer:

- `main.py` creates the FastAPI application and configures middleware.
- `router.py` mounts feature routers under `/api`.
- `converter/` owns the audio book request schema, route, database models, and application service.
- `common/audio_converter/` contains the audio processing workflow and its nodes.
- `common/chapter_separator/` contains PDF chapter extraction and extraction strategies.

The older `audio_book_converter/`, `server/`, and misspelled `common/chapter_seperator/` paths remain as compatibility imports for existing code. New code should use `converter/` and the correctly spelled `common/chapter_separator/` paths.
