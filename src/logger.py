import logging
from pathlib import Path

LOG_DIR = Path(__file__).resolve().parents[1] / "logs"

def get_logger():
    log = logging.getLogger("f1app")
    if not log.handlers:
        LOG_DIR.mkdir(exist_ok=True)
        fmt = logging.Formatter("%(asctime)s | %(levelname)s | %(message)s")
        for handler in (logging.StreamHandler(), logging.FileHandler(LOG_DIR / "app.log")):
            handler.setFormatter(fmt)
            log.addHandler(handler)
        log.setLevel(logging.INFO)
    return log