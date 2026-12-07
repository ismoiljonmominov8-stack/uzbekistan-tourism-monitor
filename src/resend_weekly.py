"""One-off: send the redesigned weekly chart for the last complete week, with a short correction note.
Does not touch the weekly post state, so next Monday's post runs as usual."""
from . import config, pageviews
from .posts import weekly_chart
from .util import channel_id, send_photo

wide = pageviews.market_daily(pageviews.load())
weeks = wide.resample("W-SUN").sum()
last_full = weeks.index[-1] if wide.index.max().weekday() == 6 else weeks.index[-2]
weeks = weeks.loc[:last_full].iloc[-12:]
weeks = weeks[[c for c in weeks.columns if config.MARKETS.get(c, {}).get("group") != "neighbour"]]
config.CHARTS.mkdir(exist_ok=True)
path = config.CHARTS / "weekly.png"
weekly_chart(weeks, path)
send_photo(channel_id(), path,
           f"<b>Tuzatilgan haftalik grafik</b> ({last_full:%d.%m.%Y} gacha bo'lgan hafta)\n"
           "Oldingi grafikda 10 ta chiziq bir-birining ustiga tushib, farqlanmay qolgan edi. Endi har bir bozor alohida "
           "panelda, o'z shkalasida; rangli ustun — oxirgi hafta va o'tgan haftaga nisbatan o'zgarish.\n"
           "<i>Bu hafta barcha bozorlar o'sdi — asosan «O'zbekiston» sahifasi; sayyohlik shaharlari deyarli o'zgarmadi, "
           "ya'ni bu siyosiy yangiliklarga qiziqish, sayohatga emas.</i>")
print("sent", last_full.date())
