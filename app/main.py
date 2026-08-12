import uvicorn

from app.core.config import settings
from app.core.startup import ensure_directories


def main():
    ensure_directories()

    print(f"Starting {settings.app_name} ...")
    print(f"Environment : {settings.app_env}")
    print(f"LLM Provider: {settings.llm_provider} / {settings.llm_model}")
    print(f"API docs    : http://localhost:8000/docs")

    uvicorn.run(
        "app.api:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level=settings.log_level.lower(),
    )


if __name__ == "__main__":
    main()