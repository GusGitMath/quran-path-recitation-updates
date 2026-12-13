#!/usr/bin/env python3
"""Writes public/recitations.json: what Quran Foundation has changed in the
recitations Quran Path plays, so the app can keep downloads current.

Runs weekly (.github/workflows/update.yml) with QF_CLIENT_ID and QF_CLIENT_SECRET
from the project's secrets. The file holds verse numbers and addresses only: no
audio, no text, nothing about anyone.

A wrong "not available" would delete people's downloads, so anything short of a
clear, complete answer stops the job and leaves the last file as it is. GitHub
then emails the owner.
"""
import base64
import datetime
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://apis.quran.foundation/content"
TOKEN = "https://oauth2.quran.foundation/oauth2/token"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "public", "recitations.json")
VERSES = 6236
# Quran Foundation's number for each recitation, and the folder it listed when the
# app was built. A verse under any other address has moved.
RECITATIONS = {
    1: "AbdulBaset/Mujawwad/mp3", 2: "AbdulBaset/Murattal/mp3", 3: "Sudais/mp3", 4: "Shatri/mp3",
    6: "mirrors.quranicaudio.com/everyayah/Husary_64kbps", 7: "Alafasy/mp3", 9: "Minshawi/Murattal/mp3",
    10: "Shuraym/mp3", 12: "mirrors.quranicaudio.com/everyayah/Husary_Muallim_128kbps",
}
# On Quran Foundation's servers but not in its list, so there is nothing to ask about them.
UNLISTED = ["dosari", "ghamdi", "husaryMujawwad"]
# Recitations Quran Foundation has asked to have removed, a number or a name from above, as
# text. The app deletes people's downloads of them. Edited by hand, only on their request.
REMOVED = set()


class Stop(Exception):
    """Not a clear answer: publish nothing."""


def request(url, headers, data=None, tries=4):
    for attempt in range(tries):
        try:
            asked = urllib.request.Request(url, data=data, headers=dict(headers, **{"User-Agent": "curl/8.7.1"}))
            with urllib.request.urlopen(asked, timeout=120) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            if error.code < 500 and error.code != 429:
                raise
            last = error
        except (OSError, ValueError) as error:
            last = error
        time.sleep(5 * (attempt + 1))
    raise Stop("no answer from %s (%s)" % (url.split("?")[0], last))


def sign_in():
    client, secret = os.environ["QF_CLIENT_ID"], os.environ["QF_CLIENT_SECRET"]
    basic = base64.b64encode(("%s:%s" % (client, secret)).encode()).decode()
    # Older keys hold "content"; newer ones the granular scopes instead.
    for scope in ("content", "content.sync.read content.audio.read"):
        try:
            token = request(TOKEN, {"Authorization": "Basic " + basic,
                                    "Content-Type": "application/x-www-form-urlencoded"},
                            urllib.parse.urlencode({"grant_type": "client_credentials", "scope": scope}).encode())
            return {"x-auth-token": token["access_token"], "x-client-id": client}
        except urllib.error.HTTPError as error:
            code = error.code
    raise Stop("Quran Foundation refused the key (HTTP %d)" % code)


def listed(headers):
    """The snapshot address of each of ours that is public now."""
    wanted = "recitations:" + ",".join(map(str, sorted(RECITATIONS)))
    url = API + "/api/v4/resources/sync?" + urllib.parse.urlencode(
        {"bootstrap": "true", "resources": wanted, "per_page": 100})
    found = {}
    while url:
        answer = request(url, headers)
        page = answer["sync"] if isinstance(answer.get("sync"), dict) else answer
        for change in page["mutations"]:
            if change.get("type") == "RESOURCE_CREATE" and change.get("resource_group") == "recitations":
                found[int(change["resource_id"])] = change["snapshot_url"]
        url = API + page["next_page_url"] if page.get("has_more") else None
    return found


def bare(address):
    """An address without its scheme, or the audio host the short ones leave out."""
    address = re.sub(r"^(https?:)?//", "", address)
    return re.sub(r"^(audio\.qurancdn\.com|verses\.quran\.(com|foundation))/", "", address)


def whole(address):
    if address.startswith("//"):
        return "https:" + address
    return address if address.startswith("http") else "https://audio.qurancdn.com/" + address


def moved(number, records):
    folder, found = RECITATIONS[number], {}
    for row in records:
        if row.get("record_type") != "audio_file":
            continue
        address = row.get("url") or row.get("audio_url")
        key = re.fullmatch(r"(\d+):(\d+)", str(row.get("verse_key")))
        if not address or not key:
            raise Stop("recitation %d: a verse record this script can't read, with %s" % (number, sorted(row)))
        found["%03d%03d" % tuple(map(int, key.groups()))] = address
    if len(found) != VERSES:
        raise Stop("recitation %d: %d verses, not %d" % (number, len(found), VERSES))
    return {stem: whole(address) for stem, address in sorted(found.items())
            if bare(address) != "%s/%s.mp3" % (folder, stem)}


def build(available, snapshot):
    """`available`: number to snapshot address. `snapshot`: fetches one's records."""
    if not available:
        raise Stop("Quran Foundation listed none of the recitations")
    out = {}
    for number in sorted(RECITATIONS):
        if number not in available:
            out[str(number)] = {"available": False}
            continue
        changes = moved(number, snapshot(available[number]))
        out[str(number)] = {"available": True, "moved": changes} if changes else {"available": True}
    for name in UNLISTED:
        out[name] = {"available": True}
    for name in REMOVED:
        out[name] = {"available": False}
    return {"version": 1, "recitations": out}


def main():
    headers = sign_in()
    available = listed(headers)
    if len(available) < len(RECITATIONS):
        # Asked twice, some minutes apart, before anyone's downloads go.
        time.sleep(300)
        available = dict(available, **listed(headers))
    feed = build(available, lambda url: request(API + url, headers)["records"])
    # The date also gives the project a change every week, which GitHub looks for
    # before it pauses a scheduled job.
    feed["checked"] = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as handle:
        json.dump(feed, handle, indent=1, sort_keys=True)
        handle.write("\n")
    for number, entry in feed["recitations"].items():
        print(number, "available" if entry["available"] else "WITHDRAWN", len(entry.get("moved", {})), "moved")


if __name__ == "__main__":
    try:
        main()
    except (Stop, KeyError, urllib.error.HTTPError) as problem:
        sys.exit("Nothing published: %s: %s" % (type(problem).__name__, problem))
