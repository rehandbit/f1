from pathlib import Path
import yaml

ROOT    = Path(__file__).resolve().parents[1]
CONFIG  = yaml.safe_load((ROOT / "config.yaml").read_text())
BRONZE  = ROOT / "data" /  "bronze"
CACHE   = ROOT / "cache"