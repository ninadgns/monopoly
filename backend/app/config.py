from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    host: str = "0.0.0.0"
    port: int = 8000
    max_players: int = 6
    min_players: int = 2
    cors_origins: list[str] = ["http://localhost:3000", "http://localhost:3001"]


settings = Settings()
