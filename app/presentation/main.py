# uvicorn app.presentation.main:app --host 0.0.0.0 --port 8000 --reload

import logging

from fastapi import FastAPI

from app.core.settings import settings
from app.core.logging import configure_logging
from app.presentation.api.router import api_router

logger = logging.getLogger(__name__)

def create_app() -> FastAPI:
	configure_logging()
	app = FastAPI(title="Your Project", debug=settings.debug)
	app.include_router(api_router)
	return app


app = create_app() 