#!/usr/bin/env python3
"""Build the 2027 race calendar .ics files from data/*.json.

Usage: python3 build.py [out_dir]

Rules
- An event whose "sessions" list is empty becomes ONE all-day event covering
  start..end (session times not published yet).
- An event with sessions becomes one timed event per session. Session times in
  the JSON are LOCAL track time ("YYYY-MM-DDTHH:MM") in the event's "tz"; they
  are written to the .ics in UTC so every calendar app shows the user's zone.
- UIDs are stable (series-2027-eventid[-sessionid]) so subscribers get updates
  in place instead of duplicates.
"""
import hashlib
import json
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent
SERIES = ["sf", "sgt", "f1", "f2", "f1academy", "wec", "fe", "indycar", "motogp", "wrc"]
DOMAIN = "race-calendar-2027"


def esc(text):
    return (text.replace("\\", "\\\\").replace(";", "\\;")
            .replace(",", "\\,").replace("\n", "\\n"))


def fold(line):
    """Fold to 75 octets per RFC 5545 without splitting a UTF-8 character."""
    out, cur, size = [], "", 0
    for ch in line:
        n = len(ch.encode("utf-8"))
        limit = 75 if not out else 74  # continuation lines start with a space
        if size + n > limit:
            out.append(cur)
            cur, size = "", 0
        cur += ch
        size += n
    out.append(cur)
    return "\r\n ".join(out)


def utc(local, tz):
    dt = datetime.fromisoformat(local).replace(tzinfo=ZoneInfo(tz))
    return dt.astimezone(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def build(series, stamp):
    s = json.loads((ROOT / "data" / f"{series}.json").read_text(encoding="utf-8"))
    L = ["BEGIN:VCALENDAR", "VERSION:2.0",
         f"PRODID:-//{DOMAIN}//{s['key']}//JA", "CALSCALE:GREGORIAN",
         "METHOD:PUBLISH", f"X-WR-CALNAME:{esc(s['calname'])}",
         "X-WR-TIMEZONE:Asia/Tokyo",
         "REFRESH-INTERVAL;VALUE=DURATION:PT12H", "X-PUBLISHED-TTL:PT12H"]
    src = " / ".join(s["sources"])
    n_timed = n_allday = 0
    for e in s["events"]:
        title = f"{e['flag']} {s['label']} {e['round']} {e['name']}"
        loc = f"{e['venue']}（{e['location']}）"
        base = [f"会場: {loc}"]
        if e.get("note"):
            base.append(f"備考: {e['note']}")
        if e["sessions"]:
            for x in e["sessions"]:
                body = base + ["時刻: 主催者発表のセッション時刻（現地時刻をUTCに換算）",
                               f"出典: {src}"]
                L += ["BEGIN:VEVENT",
                      f"UID:{s['key']}-2027-{e['id']}-{x['id']}@{DOMAIN}",
                      f"DTSTAMP:{stamp}",
                      f"DTSTART:{utc(x['start'], e['tz'])}",
                      f"DTEND:{utc(x['end'], e['tz'])}",
                      f"SUMMARY:{esc(title + '｜' + x['name'])}",
                      f"LOCATION:{esc(loc)}",
                      f"DESCRIPTION:{esc(chr(10).join(body))}",
                      "TRANSP:TRANSPARENT", "END:VEVENT"]
                n_timed += 1
        else:
            d0, d1 = date.fromisoformat(e["start"]), date.fromisoformat(e["end"])
            assert d1 >= d0, e
            body = base + ["セッション時刻は未発表です。発表され次第、時刻入りの予定に置き換わります。",
                           f"日程の範囲: {s['span_rule']}",
                           f"状況: {s['status_note']}", f"出典: {src}"]
            L += ["BEGIN:VEVENT",
                  f"UID:{s['key']}-2027-{e['id']}@{DOMAIN}",
                  f"DTSTAMP:{stamp}",
                  f"DTSTART;VALUE=DATE:{d0:%Y%m%d}",
                  f"DTEND;VALUE=DATE:{d1 + timedelta(days=1):%Y%m%d}",
                  f"SUMMARY:{esc(title)}",
                  f"LOCATION:{esc(loc)}",
                  f"DESCRIPTION:{esc(chr(10).join(body))}",
                  "TRANSP:TRANSPARENT", "END:VEVENT"]
            n_allday += 1
    L.append("END:VCALENDAR")
    return "\r\n".join(fold(x) for x in L) + "\r\n", s, n_timed, n_allday


def main():
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT
    out.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc)
    rows = []
    for key in SERIES:
        # DTSTAMP changes only when the data changes, so unchanged files stay byte-identical.
        raw = (ROOT / "data" / f"{key}.json").read_bytes()
        seed = int(hashlib.sha1(raw).hexdigest()[:6], 16) % 86400
        stamp = (datetime(2026, 11, 29, tzinfo=timezone.utc)
                 + timedelta(seconds=seed)).strftime("%Y%m%dT%H%M%SZ")
        text, s, n_timed, n_allday = build(key, stamp)
        (out / f"{key}.ics").write_bytes(text.encode("utf-8"))
        rows.append((key, s, n_timed, n_allday))
        print(f"{key}.ics: timed={n_timed} allday={n_allday}")
    jst = now.astimezone(ZoneInfo("Asia/Tokyo")).strftime("%Y-%m-%d %H:%M JST")
    items = "\n".join(
        f'<tr><td>{s["emoji"]} {s["calname"]}</td>'
        f'<td><a href="{k}.ics">{k}.ics</a></td>'
        f'<td>{a}</td><td>{t}</td></tr>' for k, s, t, a in rows)
    (out / "index.html").write_text(f"""<!DOCTYPE html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<title>2027 レース観戦カレンダー</title>
<style>body{{font-family:system-ui,sans-serif;max-width:720px;margin:2rem auto;padding:0 1rem;line-height:1.6}}
table{{border-collapse:collapse;width:100%}}td,th{{border-bottom:1px solid #ccc;padding:.4rem;text-align:left}}
small{{color:#555}}</style></head><body>
<h1>2027 レース観戦カレンダー</h1>
<p>個人用の非公式カレンダーです。各シリーズの公式発表をもとに作成しています。カレンダーアプリの「URLで追加／照会カレンダー」に下の .ics のURLを登録すると、更新が自動で反映されます。</p>
<table><tr><th>シリーズ</th><th>ファイル</th><th>終日予定</th><th>時刻入り</th></tr>
{items}
</table>
<p><small>終日予定＝セッション時刻が未発表の大会。時刻入り＝主催者がセッション時刻を発表済み。<br>最終ビルド: {jst}</small></p>
</body></html>
""", encoding="utf-8")


if __name__ == "__main__":
    main()
