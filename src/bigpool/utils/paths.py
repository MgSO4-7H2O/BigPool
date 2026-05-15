from __future__ import annotations

import os
from pathlib import Path

from bigpool.config import APP_NAME, DB_FILENAME, DEV_DB_FILENAME


def get_appdata_dir() -> Path | None:
    appdata = os.getenv("APPDATA")
    if not appdata:
        return None
    return Path(appdata) / APP_NAME


def get_database_path() -> Path:
    """
    统一处理数据库路径：
    - 优先 %APPDATA%\\BigPool\\big_pool.db
    - 失败时 fallback 到 data/big_pool_dev.db
    """
    app_dir = get_appdata_dir()
    if app_dir is not None:
        try:
            app_dir.mkdir(parents=True, exist_ok=True)
            return app_dir / DB_FILENAME
        except OSError:
            pass

    dev = Path.cwd() / "data"
    dev.mkdir(parents=True, exist_ok=True)
    return dev / DEV_DB_FILENAME


def ensure_parent_dir(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)

