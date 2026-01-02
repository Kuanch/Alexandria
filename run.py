#!/usr/bin/env python3
"""Run the Knowledge Map application."""
import uvicorn

from app.config import settings

if __name__ == "__main__":
    print(f"Starting {settings.app_name}")
    print(f"Open http://{settings.host}:{settings.port} in your browser")
    print()

    uvicorn.run(
        "app.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
    )
