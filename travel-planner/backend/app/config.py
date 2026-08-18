from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"

    amadeus_client_id: str = ""
    amadeus_client_secret: str = ""
    amadeus_base_url: str = "https://test.api.amadeus.com"

    openweather_api_key: str = ""
    google_maps_api_key: str = ""

    use_mock_fallback: bool = True
    cors_origins: str = "http://localhost:5173"


settings = Settings()
