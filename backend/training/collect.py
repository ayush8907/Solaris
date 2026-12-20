import asyncio, httpx, datetime, re, json, sys
from pathlib import Path
from PIL import Image
import io

root = Path(sys.argv[1])
root.mkdir(exist_ok=True)
sem = asyncio.Semaphore(3)


async def get(c, url):
    async with sem:
        for i in range(2):
            try:
                r = await c.get(url, timeout=16)
                r.raise_for_status()
                return r.content
            except Exception as exc:
                if i:
                    return b""
                await asyncio.sleep(1)


async def day(c, d):
    date = d.strftime("%Y%m%d")
    base = "https://www.solarmonitor.org/data/" + d.strftime("%Y/%m/%d") + "/"
    report = base + "meta/" + date[4:] + "SRS.txt"
    s, ct, mg = [
        x.decode(errors="ignore")
        for x in await asyncio.gather(
            *(get(c, u) for u in [report, base + "pngs/chmi/", base + "pngs/shmi/"])
        )
    ]
    rows = []
    for l in s.splitlines():
        a = l.split()
        if (
            len(a) != 8
            or a[-1] not in ["Alpha", "Beta"]
            or not re.fullmatch(r"[NS]\d\d[WE]\d\d", a[1])
            or int(a[1][-2:]) > 49
        ):
            continue
        ar = "1" + a[0].zfill(4)
        urls = []
        for page, channel in [(ct, "chmi_06173"), (mg, "shmi_maglc")]:
            names = sorted(
                re.findall(
                    'href="('
                    + channel
                    + "_ar_"
                    + ar
                    + "_"
                    + date
                    + r'_0[0-4]\d{4}\.png)"',
                    page,
                )
            )
            if names:
                urls.append(base + "pngs/" + channel[:4] + "/" + names[0])
        if len(urls) != 2:
            continue
        stem = date + "_" + ar
        if (root / (stem + ".json")).exists():
            continue
        rows.append((stem, a[-1], urls))
    for stem, label, urls in rows:
        blobs = await asyncio.gather(*(get(c, u) for u in urls))
        try:
            for k, b in zip(["continuum", "magnetogram"], blobs):
                im = Image.open(io.BytesIO(b))
                im.verify()
                if im.size != (564, 564):
                    raise ValueError()
                (root / (stem + "_" + k + ".png")).write_bytes(b)
            (root / (stem + ".json")).write_text(
                json.dumps(
                    dict(
                        region=stem[9:],
                        date=date,
                        label=label,
                        urls=urls,
                        report=report,
                    )
                )
            )
            print(stem, label, flush=True)
        except Exception:
            continue


async def main():
    async with httpx.AsyncClient(follow_redirects=True) as c:
        dates = [
            datetime.date(int(sys.argv[2]), 1, 1) + datetime.timedelta(days=i * 6)
            for i in range(61)
        ]
        for i in range(0, len(dates), 5):
            await asyncio.gather(*(day(c, d) for d in dates[i : i + 5]))


if __name__ == "__main__":
    asyncio.run(main())
