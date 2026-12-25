import pandas as pd
from config import BRONZE, ROOT
from logger import get_logger

log = get_logger()
SILVER = ROOT / "data" / "silver"
GOLD = ROOT / "data" / "gold"

def transform():
    SILVER.mkdir(parents=True, exist_ok=True)
    GOLD.mkdir(parents=True, exist_ok=True)

    files = (BRONZE / "laps").glob("*.parquet")
    laps = pd.concat([pd.read_parquet(f) for f in files], ignore_index=True)

    silver = laps.dropna(subset=["LapTime", "Driver"])
    # silver = silver.drop_duplicates(["Year", "Round", "Session", "Driver", "LapNumber"])
    silver = silver.drop_duplicates(["Year", "Round", "Driver", "LapNumber"])
    race = silver
    silver.to_parquet(SILVER / "laps.parquet", index=False)

    race = silver[(silver["Session"] == "R")
                  & (silver["IsAccurate"] == True)
                  & (silver["TrackStatus"] == "1")]
    gold = (race.groupby(["Year", "Round", "Driver", "Team"])["LapTime"]
                .median().reset_index(name="MedianLap"))
    gold.to_parquet(GOLD / "race_pace.parquet", index=False)
    log.info("Silver rows: %s, Gold rows: %s", len(silver), len(gold))

if __name__ == "__main__":
    transform()