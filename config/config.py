from pathlib import Path

import yaml

# 以项目根目录为基准，避免 IDE 工作目录不同导致找不到文件
BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_FILE = BASE_DIR / "config" / "config.yaml"


def _load():
    if not CONFIG_FILE.exists():
        raise FileNotFoundError(f"配置文件不存在：{CONFIG_FILE}")
    with open(CONFIG_FILE, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


_CFG = _load()

_env = _CFG["env"]
_data = _CFG["test_data"]
_log = _CFG["log"]

BASE_URL = _env["base_url"].rstrip("/")
TIMEOUT = _env["timeout"]

VALID_PHONE = _data["valid_phone"]
INVALID_PHONE = _data["invalid_phone"]
NOT_EXIST_ID = _data["not_exist_id"]
CREATED_PHONE = _data["created_phone"]

LOG_LEVEL = _log["level"]
LOG_DIR = BASE_DIR / _log["dir"]
LOG_FILE = LOG_DIR / _log["file"]

LOG_DIR.mkdir(parents=True, exist_ok=True)