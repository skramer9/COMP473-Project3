import argparse
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from rest import delete_item, edit_item, add_item, add_user, set_user, run_query
from login import KEYRING_KEY, service_id
import keyring

LOCAL_TZ = ZoneInfo("America/Chicago")
MIN_DT = datetime(1, 1, 1, tzinfo=timezone.utc)                    # Firestore's minimum
MAX_DT = datetime(9999, 12, 31, 23, 59, 59, tzinfo=timezone.utc)   # Firestore's maximum

def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(prog="chi-source")
    result.add_argument("-q", action="store_true", help="Query the database based on other arguments")
    result.add_argument("-k", action="store", type=str, help="Search for memories with ONE OR MORE of these keywords")
    result.add_argument("-K", action="store", type=str, help="Search for memories with ALL of these keywords")
    result.add_argument("-s", action="store", type=str, help="Date saved, automatically set to date when saving by default, or used to query by date saved with -q. Format same as: M/D/Y_H-M/d/y_H")
    result.add_argument("-t", action="store", type=str, help="Time-frame to save, or to query by if used with -q. Format: M/D/Y_H-M/d/y_H")
    result.add_argument("-d", action="store", type=str, help="delete memory with the given id")
    result.add_argument("-e", action="store", type=str, help="edit the memory with the given id using additional arguments, ie -e memory1 -t '11/1-' would change the time-frame of memory1 to 11/1-")
    result.add_argument("--add_user", action="store_true", help="add a new user, ignores all other flags")
    result.add_argument("--set_user", action="store_true", help="set user, ignores all other flags")
    result.add_argument("--user", action="store_true", help="print current user")
    return result

def main(arguments: list[str] | None = None) -> int:
    result = parser().parse_args(arguments)
    if result.add_user:
        add_user()
        return 0
    if result.set_user:
        set_user()
        return 0
    if result.user:
        print(keyring.get_password(service_id, KEYRING_KEY))
        return 0

    keywords = None
    reqall = False

    if result.k is not None:
        keywords = result.k.split(",")
    elif result.K is not None:
        keywords = result.K.split(",")
        reqall = True

    savedate = None
    if result.s is not None:
        savedate = timeparse(result.s)[0]
    timeframe = None
    if result.t is not None:
        timeframe = timeparse(result.t)
    if result.q:
        run_query(keywords, timeframe, savedate, reqall)
    elif result.d is not None:
        delete_item(result.d)
    elif result.e is not None:
        edit_item(result.e, keywords, timeframe, savedate)
    else:
        add_item(keywords, timeframe, savedate)
    return 0

def _parse_one(item: str) -> datetime:
    date_part, _, hour_part = item.strip().partition("_")
    parts = date_part.split("/")

    month, day = int(parts[0]), int(parts[1])
    if len(parts) > 2:
        year = int(parts[2])
        if year < 100:
            year += 2000
    else:
        year = datetime.now(LOCAL_TZ).year

    hour = 0
    if hour_part:
        h = hour_part.lower()
        is_pm, is_am = h.endswith("pm"), h.endswith("am")
        hour = int(h.removesuffix("pm").removesuffix("am"))
        if is_pm and hour < 12:
            hour += 12
        elif is_am and hour == 12:
            hour = 0

    return datetime(year, month, day, hour, tzinfo=LOCAL_TZ)


def _to_iso_utc(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def timeparse(times: str) -> list[str | None]:
    start_s, sep, end_s = times.partition("-")

    start = _to_iso_utc(_parse_one(start_s)) if start_s.strip() else None
    if not sep:
        end = start
    else:
        end = _to_iso_utc(_parse_one(end_s)) if end_s.strip() else None

    return [start, end]


if __name__ == "__main__":
    raise SystemExit(main())