from pathlib import Path
from typing import Literal
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


BACKEND_DIR = Path(__file__).resolve().parent.parent
DEFAULT_PROJECT_ROOT = BACKEND_DIR.parent


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(BACKEND_DIR / ".env"),
        env_file_encoding="utf-8",
        extra="ignore",
    )

    database_url: str = Field(
        default="postgresql+asyncpg://postgres:postgres@localhost:5432/ai_qa_agent_system"
    )
    llm_provider: Literal["ollama", "openai", "gemini", "groq"] = "ollama"
    llm_model: str = "llama3.2:latest"
    ollama_base_url: str = "http://127.0.0.1:11434"
    openai_api_key: str = ""
    gemini_api_key: str = ""
    groq_api_key: str = ""

    project_root: Path = DEFAULT_PROJECT_ROOT
    cors_origins: list[str] = Field(
        default_factory=lambda: [
            "http://localhost:5173",
            "http://127.0.0.1:5173",
        ]
    )

    @property
    def resolved_project_root(self) -> Path:
        root = Path(self.project_root)
        if not root.is_absolute():
            root = (BACKEND_DIR / root).resolve()
        return root

    @property
    def agents_dir(self) -> Path:
        return self.resolved_project_root / ".github" / "agents"

    @property
    def requirements_dir(self) -> Path:
        return self.resolved_project_root / "requirements"

    @property
    def test_cases_dir(self) -> Path:
        return self.resolved_project_root / "test-cases"

    @property
    def test_scripts_dir(self) -> Path:
        return self.resolved_project_root / "test-scripts"

    @property
    def test_results_dir(self) -> Path:
        return self.resolved_project_root / "test-results"

    @property
    def reports_dir(self) -> Path:
        return self.resolved_project_root / "reports"

    @property
    def mcp_server_script(self) -> Path:
        return self.resolved_project_root / "mcp_server" / "server.py"


settings = Settings()
