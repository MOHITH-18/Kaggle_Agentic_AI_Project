"""Re-export of backend settings so pipeline scripts under `src/` can be
run standalone (`python -m src.youtube_pipeline`) without importing the
whole FastAPI app."""
from backend.utils.config import get_settings  # noqa: F401
