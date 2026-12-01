import argparse
from datetime import datetime
from rest import delete_item, edit_item, add_item, add_user, set_user
from login import KEYRING_KEY, service_id
import keyring

def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(prog="chi-source")
    result.add_argument("-q", action="store_true", help="Query the database based on other arguments")
    result.add_argument("-k", action="store", type=str, help="Search for memories with ONE OR MORE of these keywords")
    result.add_argument("-K", action="store", type=str, help="Search for memories with ALL of these keywords")
    result.add_argument("-s", action="store", type=str, help="Date saved, automatically set to date when saving by default, or used to query by date saved with -q. Format same as: M/D/Y_H-M/d/y_H")
    result.add_argument("-t", action="store", type=str, help="Time-frame to save, or to query by if used with -q. Format: M/D/Y_H-M/d/y_H")
    result.add_argument("-d", action="store", type=int, help="delete memory with the given id")
    result.add_argument("-e", action="store", type=int, help="edit the memory with the given id using additional arguments, ie -e memory1 -t '11/1-' would change the time-frame of memory1 to 11/1-")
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
    keywords = []
    reqall = False
    print(result)
    if result.k is not None:
        keywords = result.k.split(",")
    elif result.K is not None:
        keywords = result.K.split(",")
        reqall = True
    savedate = datetime.now
    if result.s is not None:
        savedate = timeparse(result.s)[0]
    timeframe = None
    if result.t is not None:
        timeframe = timeparse(result.t)
    if result.q is True:
        run_query(keywords, timeframe, savedate, reqall)
    elif result.d is not None:
        delete_item(result.d)
    elif result.e is not None:
        edit_item(result.e, keywords, timeframe, savedate)
    else:
        add_item(keywords, timeframe, savedate)
    return 0

def timeparse(times: str) -> list[timezone]:
    times = times.split("-")
    timesarr = []
    for item in times:
        if item != "":
            timesfull = ["","","",""]
            monthday = item.split("/")
            timesfull[0] = "0" + monthday[0] if len(monthday[0]) == 1 else monthday[0]
            timesfull[1] = "0" + monthday[1] if len(monthday[1]) == 1 else monthday[1]
            if len(monthday) > 2:
                yearhour = monthday[2].split("_")
                timesfull[2] = "20" + yearhour[0] if len(yearhour[0]) == 2 else yearhour[0]
                if len(yearhour) > 1:
                    hours = yearhour[1]
                    if len(hours) > 2:
                        timenum = hours[:1] if len(hours) == 3 else hours[:2]
                        timesfull[3] = str(12 + int(timenum)) if "am" in str.lower(hours) else str(timenum)
                    else:
                        timesfull[3] = "0" + hours if len(hours) == 1 else hours
            timesfull[2] = "2026" if timesfull[2] == "" else timesfull[2]
            timesfull[3] = "00" if timesfull[3] == "" else timesfull[3]
            timefinal = datetime.strptime(timesfull[0] + "-" + timesfull[1] + "-" + timesfull[2] + " " + timesfull[3] + ":00:00", "%m-%d-%Y %H:%M:%S")
            timesarr.append(timefinal)
        else:
            timesarr.append(None)
    if len(timesarr) == 1:
        timesarr.append(timesarr[0])
    elif timesarr[0] is None:
        timesarr[0] = datetime.min.strftime("%m-%d-%Y %H:%M:%S")
    elif timesarr[1] is None:
        timesarr[1] = datetime.max.strftime("%m-%d-%Y %H:%M:%S")

    return [timesarr[0].astimezone(timezone.utc).isoformat().replace("+00:00","Z"), timesarr[1].astimezone(timezone.utc).isoformat().replace("+00:00","Z")]


if __name__ == "__main__":
    raise SystemExit(main())

