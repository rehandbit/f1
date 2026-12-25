import pandas as pd
from fastf1.ergast import Ergast
from config import BRONZE, CONFIG
from logger import get_logger
import time

log = get_logger()
api = Ergast(limit=100)
def call(func, *args, **kwargs):
    for _ in range(60):
        try:
            time.sleep(1)
            return func(*args, **kwargs)
        except Exception as e:
            if "Too Many" not in str(e) and "RateLimit" not in type(e).__name__:
                raise
            log.warning("Rate limit, 60 sec wait...")
            time.sleep(65)
    raise RuntimeError("Rate limit khatam nahi hua, baad mein chalao")

def get_laps(year, rnd):
    pages, offset = [], 0
    while True:
        # res = api.get_lap_times(year, rnd, offset=offset)
        res = call(api.get_lap_times, year, rnd, offset=offset)
        if res.content:
            pages.append(res.content[0])
        offset += 100
        if offset >= res.total_results:
            return pd.concat(pages, ignore_index=True)

def ingest():
    (BRONZE / "laps").mkdir(parents=True, exist_ok=True)
    for year in CONFIG["years"]:
        # races = api.get_race_schedule(year)
        races = call(api.get_race_schedule, year)

        for rnd in races[races.raceDate < pd.Timestamp.now()]["round"]:
            path = BRONZE / "laps" / f"{year}_{int(rnd):02d}.parquet"
            if path.exists():
                continue
            try:
                # info = api.get_race_results(year, int(rnd)).content[0]
                info = call(api.get_race_results, year, int(rnd)).content[0]

                laps = get_laps(year, int(rnd)).merge(
                    info[["driverId", "driverCode", "constructorName"]], on="driverId")
                laps = laps.rename(columns={"number": "LapNumber", "driverCode": "Driver",
                                            "constructorName": "Team", "position": "Position"})
                laps["LapTime"] = laps.pop("time").dt.total_seconds()
                laps["Year"], laps["Round"] = year, int(rnd)
                laps.to_parquet(path, index=False)
                log.info("Loaded %s round %s", year, rnd)
            except Exception:
                log.exception("Failed %s round %s", year, rnd)

if __name__ == "__main__":
    ingest()