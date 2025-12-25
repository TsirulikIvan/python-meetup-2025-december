import pydantic_settings
import typing


class Settings(pydantic_settings.BaseSettings):
    service_name: str = 'my-service'
    server_host: str = '0.0.0.0'
    server_port: int = 8000
    server_workers_count: int = 1
    server_reload: bool = False
    service_debug: bool = True
    model_config: typing.ClassVar[pydantic_settings.SettingsConfigDict] = pydantic_settings.SettingsConfigDict(
        env_file='.env',
        env_prefix='PROFILE_SERVICE_',
        env_file_encoding='utf-8')

    pyroscope_endpoint: str = "http://127.0.0.1:4040"

settings = Settings()
