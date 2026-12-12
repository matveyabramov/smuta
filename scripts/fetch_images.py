#!/usr/bin/env python3
"""Download selected Wikimedia originals into assets/images; no dependencies."""
import hashlib
import pathlib
import time
import urllib.parse
import urllib.request
import sys
import json

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "images"
OUT.mkdir(parents=True, exist_ok=True)
ITEMS = json.loads(r'''[["01-smuta.jpg","Time of troubles by S.V.Ivanov (1897).jpg","С. В. Иванов — «Смута» (1897)","PD","1200×944; не увеличивать искусственно."],["02-tsarevich.jpg","Tzarevich Dmitriy by Nesterov (1899, GRM).jpg","М. В. Нестеров — «Дмитрий царевич убиенный» (1899); фото Shakko","CC BY-SA 4.0",""],["03-famine.jpg","Golod.jpg","Голод в Москве в 1601 году, гравюра, неизвестный автор","PD","400×246; использовать небольшим форматом."],["04-yuriev-day.jpg","S. V. Ivanov. Yuri's Day. (1908).jpg","С. В. Иванов — «Юрьев день» (1908)","PD",""],["05-neighbours-map.svg","Map of Poland and Lithuania in 1600.svg","Карта Речи Посполитой и соседей около 1600 г.; Grandiose, на основе Halibutt (2011)","CC BY-SA 3.0","Легенда на странице источника."],["06-godunov.jpg","Portrait of Boris Godunov.jpg","Борис Годунов; неизвестный художник, конец XVII — начало XVIII в.; загрузил Arpieyn I","CC BY-SA 4.0",""],["07-false-dmitry.jpg","False Dmitriy I.jpg","Лжедмитрий I; неизвестный художник, около 1606, Вавельский замок","PD","512×668."],["08-shuisky.jpg","Vasily Shuysky.jpg","Василий Шуйский; неизвестный художник, XVII–XVIII вв.","PD",""],["09-tushino.jpg","False Dmitriy II (engraving) 01.jpg","Лжедмитрий II; неизвестный гравёр XVII–XVIII вв.","PD","Условное изображение, не достоверный прижизненный портрет."],["10-klushino.png","Battle of Klushino 1610.PNG","Шимон Богушович — «Битва при Клушине», около 1620","PD",""],["11-moscow.jpg","Lissner.jpg","Э. Лисснер — «Изгнание поляков из Кремля Пожарским» (1938)","PD",""],["12-first-militia.jpg","Несвижский план Москвы. 1611.jpg","Томаш Маковский — Несвижский план Москвы (1611)","PD","Замена: карта города, не изображение руководителей ополчения."],["13-second-militia.jpg","Makovsky, Konstantin - Appeal of Minin.jpg","К. Е. Маковский — «Воззвание Минина» (1896), фрагмент","PD",""],["14-romanov.jpg","Vocation of Mikhail Romanov (Grigoriy Ugryumov).jpg","Г. И. Угрюмов — «Призвание Михаила Фёдоровича Романова на царство»","PD",""],["15a-stolbovo.svg","1617 Treaty of Stolbovo.svg","Столбовский мир (1617); Area shifts (2020)","CC BY-SA 4.0",""],["15b-deulino.png","Truce of Deulino 1618-1619.PNG","Деулинское перемирие; Maciej Szczepańczyk (Mathiasrex), на основе Halibutt (2011)","CC BY-SA 3.0",""]]''')
LICENSE = {"PD":"https://creativecommons.org/publicdomain/mark/1.0/","CC BY-SA 3.0":"https://creativecommons.org/licenses/by-sa/3.0/","CC BY-SA 4.0":"https://creativecommons.org/licenses/by-sa/4.0/"}
HEADERS = {"User-Agent":"SmutaHistoryStudentProject/1.0 (https://github.com/matveyabramov/smuta; educational image import)"}
def valid(data, ext):
    if ext == ".jpg": return data.startswith(b"\xff\xd8") and data.endswith(b"\xff\xd9")
    if ext == ".png": return data.startswith(b"\x89PNG\r\n\x1a\n")
    if ext == ".svg": return b"<svg" in data[:16384] and b"</svg>" in data[-16384:]
    return False

rows = ["# Источники изображений", "", "Репродукции скачиваются без обработки. PD — общественное достояние согласно странице Commons; CC BY-SA — сохранять атрибуцию и лицензию, указывать изменения. Даты создания произведений не равны датам изображённых событий.", "", "| Файл | Автор и название | Источник | Лицензия | Примечание | Статус |", "|---|---|---|---|---|---|"]
failed = []
for local, title, caption, license, note in ITEMS:
    filename = title.replace(" ", "_")
    h = hashlib.md5(filename.encode("utf-8")).hexdigest()
    encoded = urllib.parse.quote(filename, safe="")
    source = "https://commons.wikimedia.org/wiki/File:" + encoded
    url = "https://upload.wikimedia.org/wikipedia/commons/" + h[0] + "/" + h[:2] + "/" + encoded
    dest = OUT / local
    ok = dest.is_file() and valid(dest.read_bytes(), dest.suffix)
    if not ok:
        for attempt in range(3):
            try:
                request = urllib.request.Request(url, headers=HEADERS)
                with urllib.request.urlopen(request, timeout=30) as resp:
                    data = resp.read(32 * 1024 * 1024 + 1)
                if len(data) > 32*1024*1024 or not valid(data, dest.suffix):
                    raise ValueError("Invalid image or too large")
                temp = dest.with_suffix(dest.suffix + ".tmp")
                temp.write_bytes(data)
                temp.replace(dest)
                ok = True
                time.sleep(1)
                break
            except Exception as e:
                print(local, str(e), flush=True)
                if attempt < 2: time.sleep(3 * (attempt + 1))
    if not ok: failed.append(local)
    print(local, "OK" if ok else "FAILED", flush=True)
    rows.append(f"| {local} | {caption} | [Commons]({source}) | [{license}]({LICENSE[license]}) | {note} | {'OK' if ok else 'Не скачан'} |")
(OUT / "CREDITS.md").write_text("\n".join(rows) + "\n", encoding="utf-8")
print("Downloaded:", len(ITEMS) - len(failed), "/", len(ITEMS), flush=True)
if failed:
    print("Missing:", ", ".join(failed), file=sys.stderr)
    sys.exit(1)
