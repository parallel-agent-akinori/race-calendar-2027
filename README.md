# race-calendar-2027

2027年のレース観戦カレンダー（個人用・非公式）。各シリーズの公式発表をもとに作成しています。

## 購読URL

カレンダーアプリの「URLで追加／照会カレンダー」に登録すると、更新が自動で反映されます。

| シリーズ | URL |
|---|---|
| SUPER FORMULA | https://raw.githubusercontent.com/parallel-agent-akinori/race-calendar-2027/main/sf.ics |
| SUPER GT | https://raw.githubusercontent.com/parallel-agent-akinori/race-calendar-2027/main/sgt.ics |
| F1 | https://raw.githubusercontent.com/parallel-agent-akinori/race-calendar-2027/main/f1.ics |
| FIA F2 | https://raw.githubusercontent.com/parallel-agent-akinori/race-calendar-2027/main/f2.ics |
| F1 Academy | https://raw.githubusercontent.com/parallel-agent-akinori/race-calendar-2027/main/f1academy.ics |
| WEC | https://raw.githubusercontent.com/parallel-agent-akinori/race-calendar-2027/main/wec.ics |
| Formula E | https://raw.githubusercontent.com/parallel-agent-akinori/race-calendar-2027/main/fe.ics |
| IndyCar | https://raw.githubusercontent.com/parallel-agent-akinori/race-calendar-2027/main/indycar.ics |
| MotoGP | https://raw.githubusercontent.com/parallel-agent-akinori/race-calendar-2027/main/motogp.ics |
| WRC | https://raw.githubusercontent.com/parallel-agent-akinori/race-calendar-2027/main/wrc.ics |

セッション時刻が未発表の大会は終日予定、発表済みの大会は時刻入りの予定です。

## 更新方法

1. `data/<series>.json` の該当大会の `sessions` に、現地時刻で追記する。
   `{"id":"fp1","name":"フリー走行1","start":"2027-01-15T16:15","end":"2027-01-15T17:00"}`
   （`start`/`end` は大会の `tz` における現地時刻。`id` は大会内で一意の英数字）
2. `python3 build.py` を実行して `.ics` を再生成する。
3. コミットして `main` に push する。

日程そのものが変わった場合は、同じファイルの `start` / `end` を直します。予定のタイトルには開催国の国旗（各大会の `flag`）が入ります。大会を追加するときは `flag` も指定してください。大会の `id` は変えないでください（購読側で重複の原因になります）。
