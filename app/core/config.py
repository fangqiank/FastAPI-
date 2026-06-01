from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """应用配置"""

    app_name: str = "FastApi"
    version: str = "1.0.0"
    debug: bool = True

    # 向量数据库配置
    vector_db_provider: str = "inmemory"
    vector_db_connection: str = ""
    default_top_k: int = 5

    # 文件上传限制
    max_upload_size_bytes: int = 10 * 1024 * 1024  # 10MB

    # 后台 Worker 配置
    worker_count: int = 2

    model_config = {"env_prefix": "FASTAPI_", "env_file": ".env"}


settings = Settings()
