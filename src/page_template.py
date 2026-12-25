"""HTML template of docs/index.html (filled by history.build).

One view per question, opened from the side menu (hash routes): overview (the answers first) -> arrivals -> income ->
purpose -> markets -> map -> interest -> events -> methods. A view is drawn when it is opened.
Colour rule: blue = official figure, gold = forecast or estimate (CSS tokens --fact / --fc). Nothing else uses them.
All text comes from page_i18n.STRINGS (UZ / RU / EN switch, remembered per viewer, ?lang=ru also works).
Placeholders: __DATA__, __I18N__, __A2__, __FONT__ (vendor/golos_text.css, embedded so the offline file has it too).
"""

TEMPLATE = r"""<!doctype html>
<html lang="uz">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Uzbekistan Tourism Monitor</title>
<script src="plotly.min.js"></script>
<script src="d3.min.js"></script>
<script src="topojson-client.min.js"></script>
<style>
__FONT__
/* One rule for colour: blue = official figure, gold = forecast or estimate. Nothing else uses these two. */
:root{color-scheme:light;--page:#eef2f6;--surface:#fff;--ink:#10233f;--muted:#53637a;--rule:#d5dde7;--soft:#e6ecf3;
  --navy:#0d2546;--navy2:#1a3860;--fact:#1f5fae;--fact2:#8db3de;--fc:#c8901c;--fctext:#855a06;--teal:#12808c;--brick:#b4532a;--land:#dfe5ec;--sea:#f5f8fb}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--page);color:var(--ink);font:16px/1.55 "Golos Text",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;-webkit-text-size-adjust:100%}
a{color:var(--fact)}
:focus-visible{outline:3px solid var(--fc);outline-offset:2px}
[hidden]{display:none!important}
/* frame */
.app{display:grid;grid-template-columns:248px minmax(0,1fr);min-height:100vh}
.side{background:var(--navy);color:#fff;padding:22px 14px;position:sticky;top:0;height:100vh;display:flex;flex-direction:column;overflow-y:auto}
.brand{display:flex;gap:11px;align-items:center;padding:0 10px 20px;font-weight:650;font-size:17px;line-height:1.2;color:#fff;text-decoration:none}
.brand svg{width:34px;height:34px;flex:none}
.nav{display:flex;flex-direction:column;gap:2px}
.nav a{color:#c6d4e6;text-decoration:none;padding:10px 12px;border-radius:6px;font-size:15.5px;line-height:1.3}
.nav a:hover{background:var(--navy2);color:#fff}
.nav a[aria-current]{background:#fff;color:var(--navy);font-weight:600}
.side .meta{margin:auto 0 0;padding:20px 12px 0;font-size:13px;line-height:1.5;color:#9fb3cc}
.main{padding:20px clamp(16px,3.2vw,44px) 56px;min-width:0}
.view{max-width:1180px;margin:0 auto}
.util{max-width:1180px;margin:0 auto 18px;display:flex;justify-content:space-between;align-items:center;gap:12px 24px;flex-wrap:wrap}
.key{display:flex;gap:18px;flex-wrap:wrap;font-size:14px;color:var(--muted)}
.key i{display:inline-block;width:15px;height:11px;border-radius:2px;margin-right:7px}
.key .a{background:var(--fact)}.key .b{background:repeating-linear-gradient(135deg,var(--fc) 0 3px,#f0d79c 3px 6px)}
.langs{display:flex;background:var(--soft);border-radius:7px;padding:3px}
.langs button{border:0;background:none;padding:5px 11px;border-radius:5px;font-size:14px}
/* type */
h1{font-size:clamp(28px,3.5vw,42px);line-height:1.14;font-weight:650;letter-spacing:-.018em;margin:0 0 10px;max-width:24ch;text-wrap:balance}
.intro{font-size:17px;color:var(--muted);max-width:68ch;margin:0 0 24px}
.intro b{color:var(--ink);font-weight:600}
h3.title{font-size:20px;line-height:1.3;font-weight:650;margin:0 0 3px;letter-spacing:-.006em}
h3.sub{font-size:16px;margin:10px 0 4px;font-weight:600}
.what{margin:0 0 12px;color:var(--muted);font-size:15px;max-width:78ch}
.note{color:var(--muted);font-size:14px;margin:4px 0 10px;max-width:90ch}
.note .note{font-size:inherit}
section{background:var(--surface);border-radius:8px;padding:22px clamp(16px,2vw,26px);margin:0 0 18px;min-width:0}
/* controls */
button,.btn{font:500 14.5px/1.3 inherit;font-family:inherit;background:var(--surface);color:var(--ink);border:1px solid #bcc8d6;border-radius:6px;padding:7px 12px;cursor:pointer;text-decoration:none}
button:hover,.btn:hover{border-color:var(--fact);color:var(--fact)}
button.on,button.on:hover{background:var(--ink);color:#fff;border-color:var(--ink)}
.controls{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 10px;align-items:center}
.downloads{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}
.chart{width:100%;height:420px}
.grid2{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,400px),1fr));gap:26px}
.stack2{display:flex;flex-direction:column;gap:20px}
details summary{cursor:pointer;color:var(--fact);font-weight:500;font-size:15px}
details.howto{margin-top:14px;border-top:1px solid var(--rule);padding-top:11px}
details.howto>div{color:var(--muted);font-size:15px;margin-top:6px;max-width:80ch}
/* overview */
.lead2{display:grid;grid-template-columns:minmax(0,1.75fr) minmax(280px,1fr);gap:18px;align-items:stretch}
.lead2 section{margin:0}
#hero-chart{height:340px}
.who{list-style:none;margin:10px 0 0;padding:0}
.who button{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:0 10px;width:100%;border:0;border-radius:4px;background:none;padding:5px 4px;text-align:left;font-size:15px;font-weight:400}
.who button:hover{background:var(--soft)}
.who .v{font-variant-numeric:tabular-nums;font-weight:600}
.who .bar{grid-column:1/-1;height:6px;border-radius:2px;background:var(--fact);margin-top:3px}
.answers{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));margin:18px 0 0;background:var(--surface);border-radius:8px;overflow:hidden}
.answers a{display:flex;flex-direction:column;padding:20px 24px 20px;color:var(--ink);text-decoration:none;border-right:1px solid var(--rule);border-bottom:1px solid var(--rule);margin:0 -1px -1px 0}
.answers a:hover{background:#f6f9fc}
.answers .q{font-size:15px;color:var(--muted)}
.answers .a{font-size:21px;line-height:1.28;font-weight:650;letter-spacing:-.01em;margin:5px 0 5px}
.answers .d{font-size:14.5px;color:var(--muted);line-height:1.45}
.answers .m{margin-top:auto;padding-top:12px;font-size:14.5px;font-weight:500;color:var(--fact);text-decoration:underline;text-underline-offset:3px}
.answers .a.fc{color:var(--fctext)}
/* income */
.two{display:grid;gap:16px;margin:12px 0 4px}
.two .r{display:grid;grid-template-columns:minmax(150px,260px) minmax(0,1fr);gap:6px 16px;align-items:center}
.two .l b{display:block;font-weight:600}.two .l span{font-size:14px;color:var(--muted)}
.two .b{display:flex;align-items:center;gap:12px;font-size:24px;font-weight:650}
.two .b{white-space:nowrap}.two .b i{flex:0 1 auto;display:block;height:36px;border-radius:3px;background:repeating-linear-gradient(135deg,var(--fc) 0 4px,#e3b75c 4px 8px);min-width:4px}
/* tables */
.tablewrap,#ev-summary,.upcard{overflow-x:auto}
table{border-collapse:collapse;width:100%;font-size:15px;font-variant-numeric:tabular-nums}
th,td{border-bottom:1px solid var(--rule);padding:9px 10px;text-align:left;vertical-align:top}
th{font-weight:600;color:var(--muted);font-size:14px;vertical-align:bottom}
tr:last-child td{border-bottom:0}
.tbl th,.tbl td{text-align:right;white-space:nowrap}
.tbl th:first-child,.tbl td:first-child{text-align:left;position:sticky;left:0;background:var(--surface)}
.rng{font-size:13px;color:var(--fctext)}
tr.mixed td{color:var(--muted)}
#attr-table td,#attr-table th{white-space:normal}#attr-table td.num{white-space:nowrap}
#attr-table td:last-child,#attr-table th:last-child{text-align:left;min-width:320px}
#attr-table .why{font-size:14px;color:var(--muted);margin-top:3px}#attr-table .rng{color:var(--muted)}
.pill{display:inline-block;padding:1px 8px;border-radius:4px;background:var(--soft)}
.pill.up{background:#d5ecee;color:#0a5a63}.pill.down{background:#f7e0d6;color:#8a3a18}
/* small charts */
.tiles{display:grid;grid-template-columns:repeat(auto-fill,minmax(212px,1fr));gap:10px;margin:12px 0 4px}
.tile{display:block;text-align:left;border:1px solid var(--rule);border-radius:6px;padding:11px 12px 8px;background:var(--surface);color:var(--ink);font-weight:400;width:100%}
button.tile:hover{color:var(--ink);background:#f6f9fc}
button.tile.on{background:var(--surface);color:var(--ink);border-color:var(--fact);box-shadow:inset 0 0 0 1px var(--fact)}
.tile .n{font-weight:600;font-size:15px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.tile .s{display:flex;justify-content:space-between;gap:8px;font-size:14px;color:var(--muted);font-variant-numeric:tabular-nums}
.tile .up{color:var(--teal);font-weight:600}.tile .dn{color:var(--brick);font-weight:600}
.tile svg{display:block;width:100%;height:52px;margin-top:6px}
/* maps */
.mapgrid{display:grid;grid-template-columns:minmax(0,1.9fr) minmax(280px,1fr);gap:24px;align-items:start}
.mapwrap{position:relative;border-radius:6px;background:var(--sea);overflow:hidden}
#map,#amap{width:100%;height:auto;display:block}#map{cursor:grab}
.land{stroke:#fff;stroke-width:.6;vector-effect:non-scaling-stroke;fill:var(--land)}
#map .land{cursor:pointer}
#map .land.sel{stroke:var(--ink);stroke-width:1.8}
.land.uzb{fill:var(--navy)!important}
.sphere{fill:var(--sea)}.grat{fill:none;stroke:#e3eaf1;stroke-width:.5;vector-effect:non-scaling-stroke}
.tip{position:absolute;pointer-events:none;background:var(--ink);color:#fff;padding:8px 11px;font-size:14px;line-height:1.4;border-radius:5px;max-width:270px;z-index:3}
.legend{padding:10px 2px 0;font-size:13.5px;color:var(--muted)}
.legend .bar{height:10px;width:220px;border-radius:2px;margin:4px 0 2px}
.legend .ticks{display:flex;justify-content:space-between;width:220px;font-variant-numeric:tabular-nums}
.yearrow{display:flex;align-items:center;gap:12px;margin:8px 0 12px}.yearrow input{flex:1;max-width:320px;accent-color:var(--fact)}
.monthrow{margin:0 0 4px}
#month-btns button.fc{border-style:dashed;border-color:var(--fc);color:var(--fctext)}
#month-btns button.fc.on{background:var(--fc);color:#1c1300;border-style:solid}
.panel h3{font-size:22px;font-weight:650;margin:0 0 6px;line-height:1.25}
.kv{display:grid;grid-template-columns:1fr auto;gap:6px 12px;font-size:15px;margin:8px 0 10px}
.kv dt{color:var(--muted)}.kv dd{margin:0;text-align:right;font-weight:600;font-variant-numeric:tabular-nums}
.mini{height:180px}
.evlist{font-size:14.5px;margin:6px 0 10px;padding-left:18px}.evlist li{margin-bottom:6px}
#rank-box{margin-top:22px}
.rank{columns:2;column-gap:36px;font-size:15px}
.rk{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:0 10px;width:100%;border:0;border-bottom:1px solid var(--rule);border-radius:0;background:none;padding:8px 2px;text-align:left;font-weight:400;break-inside:avoid}
.rk:hover{background:#f6f9fc}.rk .v{text-align:right;font-weight:600;font-variant-numeric:tabular-nums}
.rk .note{margin:0;font-weight:400}.rk .bar{grid-column:1/-1;height:5px;border-radius:2px;background:var(--fact);margin-top:4px}
.rk .bar.est{background:repeating-linear-gradient(135deg,var(--fc) 0 3px,#f0d79c 3px 6px)}
/* events */
.upcard{border-top:1px solid var(--rule);padding:16px 0}
.upcard:first-child{border-top:0}
.upcard>b{font-size:17px;line-height:1.35}
.upcard .p{display:grid;grid-template-columns:auto 1fr;gap:6px 16px;font-size:15px;margin-top:8px}
.meter{height:8px;background:var(--soft);border-radius:2px;overflow:hidden;max-width:260px;margin:6px 0 3px}
.meter i{display:block;height:100%;background:var(--fc)}
.exp{margin-top:8px;font-size:14.5px}.exp td,.exp th{padding:6px 8px;white-space:nowrap}
.gdot{display:inline-block;width:12px;height:12px;border-radius:2px;margin-right:7px;vertical-align:-1px}
.lg span{margin-right:16px;font-size:14.5px}
/* methods */
.flow{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,220px),1fr));gap:24px;margin:12px 0 0;padding:0;list-style:none;counter-reset:s}
.flow li{counter-increment:s;border-top:3px solid var(--fact);padding-top:10px}
.flow b{display:block;font-size:17px}.flow b::before{content:counter(s) ". "}
.flow p{margin:4px 0 0;font-size:15px;color:var(--muted)}
.methods ul{margin:6px 0 14px;padding-left:20px;max-width:82ch}.methods li{margin-bottom:6px}
code{font-size:14px;background:var(--soft);padding:1px 5px;border-radius:3px}
footer{max-width:1180px;margin:26px auto 0;color:var(--muted);font-size:14px}
@media (min-width:1081px) and (max-width:1240px){.rank{columns:1}}
@media (max-width:1080px){.answers{grid-template-columns:repeat(2,minmax(0,1fr))}.lead2,.mapgrid{grid-template-columns:minmax(0,1fr)}}
@media (max-width:860px){
  .app{display:block}
  .side{position:sticky;top:0;z-index:20;height:auto;padding:10px 0 0;display:block;overflow:visible}
  .brand{padding:0 16px 8px;font-size:16px}.brand svg{width:26px;height:26px}
  .nav{flex-direction:row;overflow-x:auto;gap:4px;padding:0 12px 10px;scrollbar-width:none}
  .nav::-webkit-scrollbar{display:none}
  .nav a{white-space:nowrap;padding:8px 12px;font-size:15px}
  .side .meta{display:none}
}
@media (max-width:600px){
  .answers{grid-template-columns:minmax(0,1fr)}
  .tiles{grid-template-columns:repeat(2,minmax(0,1fr))}.tile{padding:9px 9px 6px}.tile .s{flex-wrap:wrap;gap:0 8px}
  .rank{columns:1}.chart{height:380px}#hero-chart{height:280px}
  .two .r{grid-template-columns:minmax(0,1fr)}
  #month-btns{flex-wrap:nowrap;overflow-x:auto}#month-btns button{white-space:nowrap;flex:none}
  button{padding:8px 11px}
  #pk-table th,#pk-table td{white-space:normal;padding-left:5px;padding-right:5px;font-size:14px}
  #fc-table th:nth-child(2),#fc-table td:nth-child(2){display:none}
  #fc-table th,#fc-table td{padding-left:4px;padding-right:4px;white-space:normal;font-size:13px}#fc-table .rng{font-size:12px}
}
@media (prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
@media print{.side,.util,.controls{display:none}.app{display:block}}
</style>
</head>
<body>
<div class="app">
<header class="side">
  <a class="brand" href="#overview"><svg viewBox="0 0 40 40" aria-hidden="true"><g fill="none" stroke="#e0b24d" stroke-width="2.6"><rect x="8" y="8" width="24" height="24"/><rect x="8" y="8" width="24" height="24" transform="rotate(45 20 20)"/></g><circle cx="20" cy="20" r="4.2" fill="#fff"/></svg><span>Uzbekistan Tourism Monitor</span></a>
  <nav class="nav" id="nav"><a href="#overview" data-i18n="nav_overview"></a><a href="#arrivals" data-i18n="nav_arrivals"></a><a href="#income" data-i18n="nav_income"></a><a href="#purpose" data-i18n="nav_purpose"></a><a href="#markets" data-i18n="nav_markets"></a><a href="#map" data-i18n="nav_map"></a><a href="#interest" data-i18n="nav_interest"></a><a href="#events" data-i18n="nav_events"></a><a href="#methods" data-i18n="nav_methods"></a></nav>
  <p class="meta" id="meta"></p>
</header>
<main class="main">
<div class="util"><div class="key"><span><i class="a"></i><span data-i18n="key_fact"></span></span><span><i class="b"></i><span data-i18n="key_fc"></span></span></div>
  <div class="langs" role="group" aria-label="Language"><button data-lang="uz">O'zbekcha</button><button data-lang="ru">Русский</button><button data-lang="en">English</button></div></div>
<div class="view" id="v-overview" hidden>
<h1 id="ov-title"></h1><p class="intro" id="ov-sub"></p>
<div class="lead2">
  <section><h3 class="title" data-i18n="ov_chart_t"></h3><div id="hero-chart"></div></section>
  <section><h3 class="title" id="ov-who-t"></h3><p class="note" data-i18n="ov_who_n"></p><ol class="who" id="ov-who"></ol></section>
</div>
<div class="answers" id="answers"></div>
</div>
<div class="view" id="v-arrivals" hidden>
<h1 data-i18n="ch1_t"></h1><p class="intro" data-i18n="ch1_p"></p>
<section id="overall-box">
  <h3 class="title" data-i18n="overall_t"></h3>
  <p class="what" data-i18n="overall_what"></p>
  <div class="controls">
    <button data-og="day" data-i18n="g_day"></button><button data-og="week" data-i18n="g_week"></button>
    <button data-og="month" class="on" data-i18n="g_month"></button><button data-og="year" data-i18n="g_year"></button>
  </div>
  <div id="overall" class="chart"></div>
  <p class="note" id="overall-method"></p>
  <details class="howto"><summary data-i18n="howto"></summary><div data-i18n-html="overall_note"></div></details>
</section>
<section id="arrivals-box">
  <h3 class="title" data-i18n="arr_t"></h3>
  <p class="what" data-i18n="arr_what"></p>
  <div class="tiles" id="arrivals"></div>
</section>
<section id="score-box">
  <h3 class="title" data-i18n="score_t"></h3>
  <p class="what" data-i18n="score_what"></p>
  <div class="stack2">
    <div><h3 class="sub" data-i18n="acc_t"></h3><div class="tablewrap"><table class="tbl" id="acc-table"></table></div>
      <p class="note" id="live-note"></p></div>
    <div><h3 class="sub" id="fc-title" data-i18n="fc_t"></h3><div class="tablewrap"><table class="tbl" id="fc-table"></table></div></div>
  </div>
  <details class="howto"><summary data-i18n="howto"></summary><div data-i18n-html="score_note"></div></details>
</section>
</div>
<div class="view" id="v-income" hidden>
<h1 data-i18n="inc_t"></h1><p class="intro" data-i18n="inc_p"></p>
<section id="inc-groups-box"><h3 class="title" data-i18n="inc_g_t"></h3><p class="what" id="inc-g-what"></p><div class="two" id="inc-groups"></div><p class="note" data-i18n="inc_g_note"></p></section>
<section><h3 class="title" data-i18n="inc_m_t"></h3><p class="what" data-i18n="inc_m_what"></p><div id="inc-chart" class="chart"></div><p class="note" id="inc-flag"></p></section>
<section><h3 class="title" data-i18n="inc_v_t"></h3><p class="what" data-i18n="inc_v_what"></p><div id="inc-per" class="chart" style="height:320px"></div>
<details class="howto"><summary data-i18n="howto"></summary><div data-i18n-html="inc_note"></div></details></section>
<section id="pk-box"><h3 class="title" data-i18n="pk_t"></h3><p class="what" data-i18n="pk_what"></p><div class="tablewrap"><table class="tbl" id="pk-table"></table></div><p class="note" data-i18n="pk_note"></p></section>
</div>
<div class="view" id="v-purpose" hidden>
<h1 data-i18n="ch2_t"></h1><p class="intro" data-i18n="ch2_p"></p>
<section id="leisure-box">
  <h3 class="title" data-i18n="leis_t"></h3>
  <p class="what" data-i18n="leis_what"></p>
  <div class="grid2">
    <div><h3 class="sub" data-i18n="purpose_years_t"></h3><div id="purpose-years" class="chart"></div></div>
    <div><h3 class="sub" data-i18n="leis_months_t"></h3><div id="leisure-months" class="chart"></div></div>
  </div>
  <h3 class="sub" id="leisure-title"></h3>
  <div class="tablewrap"><table class="tbl" id="leisure-table"></table></div>
  <details class="howto"><summary data-i18n="howto"></summary><div><span data-i18n-html="leis_note"></span> <span id="leisure-note"></span></div></details>
</section>
</div>
<div class="view" id="v-markets" hidden>
<h1 data-i18n="ch3_t"></h1><p class="intro" data-i18n="ch3_p"></p>
<section id="attr-box">
  <h3 class="title" data-i18n="attr_t"></h3>
  <p class="what" data-i18n="attr_what"></p>
  <div class="controls lg" id="attr-legend"></div>
  <div class="mapwrap"><svg id="amap" role="img" aria-label="map"></svg><div class="tip" id="atip" hidden></div></div>
  <div class="tablewrap"><table class="tbl" id="attr-table"></table></div>
  <p><button id="attr-more" hidden></button></p>
  <details class="howto"><summary data-i18n="howto"></summary><div><span data-i18n-html="attr_note"></span> <span id="attr-note"></span></div></details>
</section>
<section id="trends-box">
  <h3 class="title" data-i18n="trends_t"></h3>
  <p class="what" data-i18n="trends_what"></p>
  <div class="grid2">
    <div><h3 class="sub" id="trends-latest-title"></h3><div id="trends-latest" class="chart"></div></div>
    <div><h3 class="sub" data-i18n="trends_years_t"></h3><div id="trends-years" class="chart"></div></div>
  </div>
  <details class="howto"><summary data-i18n="howto"></summary><div data-i18n-html="trends_note"></div></details>
</section>
</div>
<div class="view" id="v-map" hidden>
<h1 data-i18n="map_t"></h1><p class="intro" data-i18n="map_what"></p>
<section id="map-box">
  <div class="controls" id="metric-btns">
    <button data-metric="arrivals" class="on" data-i18n="m_arrivals"></button><button data-metric="growth" data-i18n="m_growth"></button>
    <button data-metric="share" data-i18n="m_share"></button><button data-metric="change" data-i18n="m_change"></button>
  </div>
  <div class="monthrow"><div class="controls" id="month-btns"></div></div>
  <div class="yearrow" id="yearrow"><label for="year" data-i18n="year_lbl"></label><input type="range" id="year" step="1"><b id="yearlbl"></b></div>
  <div class="mapgrid">
    <div><div class="mapwrap"><svg id="map" role="img" aria-label="map"></svg><div id="tip" class="tip" hidden></div></div><div id="legend" class="legend"></div><div id="rank-box"></div></div>
    <aside id="panel" class="panel"></aside>
  </div>
  <details class="howto"><summary data-i18n="howto"></summary><div data-i18n="mon_note"></div></details>
</section>
</div>
<div class="view" id="v-interest" hidden>
<h1 data-i18n="ch4_t"></h1><p class="intro" data-i18n="ch4_p"></p>
<section id="views-box">
  <div class="controls">
    <button data-meas="views" class="on" data-i18n="ms_views"></button><button data-meas="share" data-i18n="ms_share"></button>
  </div>
  <p class="what" data-i18n="views_what"></p>
  <div class="tiles" id="v-tiles"></div>
</section>
<section>
  <h3 class="title" id="views-t"></h3>
  <div class="controls"><button data-gran="day" data-i18n="g_day"></button><button data-gran="week" class="on" data-i18n="g_week"></button><button data-gran="month" data-i18n="g_month"></button><button data-gran="year" data-i18n="g_year"></button></div>
  <div id="views" class="chart"></div>
  <details class="howto"><summary data-i18n="howto"></summary><div><span data-i18n-html="views_note"></span> <span data-i18n="share_what"></span></div></details>
</section>
</div>
<div class="view" id="v-events" hidden>
<h1 data-i18n="ch5_t"></h1><p class="intro" data-i18n="ch5_p"></p>
<section id="upcoming-box">
  <h3 class="title" data-i18n="up_t"></h3>
  <p class="what" data-i18n="up_what"></p>
  <div class="controls" id="period-btns"><button data-dir="next" class="on" data-i18n="dir_next"></button><button data-dir="past" data-i18n="dir_past"></button></div>
  <div class="controls" id="win-btns">
    <button data-win="1" data-i18n="w_day"></button><button data-win="7" data-i18n="w_week"></button><button data-win="31" data-i18n="w_month"></button>
    <button data-win="366" class="on" data-i18n="w_year"></button><button data-win="99999" data-i18n="w_all"></button>
  </div>
  <div id="upcoming"></div>
  <details class="howto"><summary data-i18n="howto"></summary><div data-i18n-html="up_note"></div></details>
</section>
<section id="events-box">
  <h3 class="title" data-i18n="ev_t"></h3>
  <p class="what" data-i18n="ev_what"></p>
  <div id="ev-summary"></div>
  <details class="howto"><summary data-i18n="ev_all"></summary>
    <div data-i18n-html="ev_note"></div>
    <div style="overflow-x:auto"><table id="ev-table"></table></div>
  </details>
</section>
</div>
<div class="view" id="v-methods" hidden>
<h1 data-i18n="ch6_t"></h1><p class="intro" data-i18n="ch6_p"></p>
<section><h3 class="title" data-i18n="how_title"></h3><ol class="flow"><li><b data-i18n="step1_t"></b><p data-i18n="step1_p"></p></li><li><b data-i18n="step2_t"></b><p data-i18n="step2_p"></p></li><li><b data-i18n="step3_t"></b><p data-i18n="step3_p"></p></li><li><b data-i18n="step4_t"></b><p data-i18n="step4_p"></p></li></ol></section>
<section class="methods">
  <h3 class="title" data-i18n="src_t"></h3>
  <div data-i18n-html="src_html"></div>
  <h3 class="title" data-i18n="lim_t"></h3>
  <div data-i18n-html="lim_html"></div>
</section>
<section>
  <h3 class="title" data-i18n="dl_t"></h3>
  <div class="downloads">
    <a class="btn" href="reports/latest.docx" download data-i18n="dl_report"></a>
    <a class="btn" href="daily_views_by_market.csv" download data-i18n="dl_views_m"></a>
    <a class="btn" href="https://raw.githubusercontent.com/ismoiljonmominov8-stack/uzbekistan-tourism-monitor/main/data/pageviews_daily.csv" data-i18n="dl_views_p"></a>
    <a class="btn" href="official_arrivals_monthly.csv" download data-i18n="dl_month"></a>
    <a class="btn" href="official_arrivals_ytd.csv" download data-i18n="dl_ytd"></a>
    <a class="btn" href="https://raw.githubusercontent.com/ismoiljonmominov8-stack/uzbekistan-tourism-monitor/main/data/purpose_yearly.csv" data-i18n="dl_purpose"></a>
    <a class="btn" href="https://raw.githubusercontent.com/ismoiljonmominov8-stack/uzbekistan-tourism-monitor/main/data/leisure_estimates.csv" data-i18n="dl_leisure"></a>
    <a class="btn" href="https://raw.githubusercontent.com/ismoiljonmominov8-stack/uzbekistan-tourism-monitor/main/data/attraction.csv" data-i18n="dl_attr"></a>
    <a class="btn" href="event_effects.csv" download data-i18n="dl_events"></a>
    <a class="btn" id="offline" href="#" data-i18n="dl_offline"></a>
  </div>
</section>
</div>
<footer data-i18n-html="footer"></footer>
</main>
</div>

<script>
const D = __DATA__;
const I18N = __I18N__;
const A2 = __A2__;
// ---------------------------------------------------------------- language
let LANG = (() => { try { const q = new URLSearchParams(location.search).get("lang"); if (q && I18N[q]) return q;
  const s = localStorage.getItem("utm_lang"); if (s && I18N[s]) return s; } catch (e) {} return "uz"; })();
const t = (k, v) => { const s = (I18N[LANG] && I18N[LANG][k]) ?? I18N.uz[k] ?? k;
  return v ? s.replace(/\{(\w+)\}/g, (_, n) => v[n] ?? "") : s; };
const LOC = {uz: "ru-RU", ru: "ru-RU", en: "en-US"};
const nf = v => v == null || isNaN(v) ? "—" : Math.round(v).toLocaleString(LOC[LANG]);
const dec = (v, d = 1) => v == null ? "—" : (LANG === "en" ? v.toFixed(d) : v.toFixed(d).replace(".", ","));
const mln = v => dec(v / 1e6, v >= 1e7 ? 1 : 2) + " " + t("mln");
const months = () => t("months").split(",");
const lab = m => months()[+m.slice(5) - 1] + " " + m.slice(0, 4);
// country names: Uzbek from our own list, Russian/English from the browser's built-in country names
const LANG_A2 = {zh:"CN", ko:"KR", ja:"JP", de:"DE", tr:"TR", it:"IT", fr:"FR", hi:"IN", kk:"KZ", ky:"KG", tg:"TJ", tk:"TM", ps:"AF", ru:"RU"};
const EN_A2 = {"China":"CN", "Republic of Korea":"KR", "Türkiye":"TR", "India":"IN", "Germany":"DE", "Russia":"RU", "Kazakhstan":"KZ",
  "Kyrgyzstan":"KG", "Tajikistan":"TJ", "Turkmenistan":"TM", "Afghanistan":"AF", "Italy":"IT", "France":"FR", "Japan":"JP",
  "United States":"US", "United Kingdom":"GB", "Uzbekistan":"UZ", "Georgia":"GE"};
const UZ_N = {CN:"Xitoy", KR:"Janubiy Koreya", JP:"Yaponiya", DE:"Germaniya", TR:"Turkiya", IT:"Italiya", FR:"Fransiya", IN:"Hindiston",
  KZ:"Qozog'iston", KG:"Qirg'iziston", TJ:"Tojikiston", TM:"Turkmaniston", AF:"Afg'oniston", RU:"Rossiya", US:"AQSH",
  GB:"Buyuk Britaniya", UZ:"O'zbekiston", GE:"Gruziya"};
const flag = a2 => a2 && a2.length === 2 ? String.fromCodePoint(...[...a2].map(c => 127397 + c.charCodeAt(0))) : "";
let DN = null;
function cname(a2, fallback){
  if (!a2) return fallback || "";
  if (LANG === "uz") return UZ_N[a2] || fallback || a2;
  try { DN = DN && DN._l === LANG ? DN : Object.assign(new Intl.DisplayNames([LANG], {type: "region"}), {_l: LANG}); return DN.of(a2) || fallback || a2; }
  catch (e) { return fallback || a2; }
}
function ckey(key){            // 'TOTAL' / 'OTHER' / English name / 2-letter code -> name in current language
  if (key === "TOTAL") return t("total");
  if (key === "OTHER") return t("other_countries");
  const a2 = EN_A2[key] || (key && key.length === 2 ? key : null);
  return cname(a2, key);
}
const seriesName = s => s.lang === "en" ? "🌐 " + t("series_en") : s.lang === "ru" ? "🌐 " + t("series_ru") : flag(LANG_A2[s.lang]) + " " + cname(LANG_A2[s.lang]);
function applyStatic(){
  document.documentElement.lang = LANG;
  document.querySelectorAll("[data-i18n]").forEach(e => { e.textContent = t(e.dataset.i18n); });
  document.querySelectorAll("[data-i18n-html]").forEach(e => { e.innerHTML = t(e.dataset.i18nHtml); });
  document.querySelectorAll("[data-lang]").forEach(b => b.classList.toggle("on", b.dataset.lang === LANG));
  document.getElementById("meta").textContent = t("meta", {first: D.first, last: D.last, n: nf(D.dates.length), upd: D.updated});
  document.title = "Uzbekistan Tourism Monitor — " + t("tagline");
}
// ---------------------------------------------------------------- charts
const NARROW = window.innerWidth < 600;
const FONT = '"Golos Text", system-ui, sans-serif';
const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
function layout(ytitle, ylog){
  return {paper_bgcolor:"rgba(0,0,0,0)", plot_bgcolor:"rgba(0,0,0,0)", separators: LANG === "en" ? ".," : ", ",
    colorway:["#1f5fae", "#12808c", "#b4532a", "#7b5ea7", "#5c7a29", "#8db3de", "#53637a"],
    hoverlabel:{bgcolor:css("--ink"), bordercolor:css("--ink"), font:{color:"#fff", family:FONT, size:14}},
    font:{family:FONT, color:css("--muted"), size:13},
    margin: NARROW ? {l:50,r:8,t:10,b:60} : {l:62,r:12,t:10,b:50}, hovermode:"x unified",
    legend: NARROW ? {orientation:"h", x:0, y:-0.12, yanchor:"top", font:{size:12}} : {orientation:"h", y:-0.18},
    xaxis:{gridcolor:css("--soft"), rangeslider:{visible:false},
      tickformat:"%m.%Y", rangeselector:{bgcolor:css("--soft"), activecolor:css("--fact2"), y:1.02, font:{color:css("--ink")},
        buttons:[{count:1,label:t("rs_1m"),step:"month",stepmode:"backward"},{count:6,label:t("rs_6m"),step:"month",stepmode:"backward"},
                 {count:1,label:t("rs_1y"),step:"year",stepmode:"backward"},{count:3,label:t("rs_3y"),step:"year",stepmode:"backward"},
                 {step:"all",label:t("rs_all")}]}},
    yaxis:{title:ytitle, gridcolor:css("--soft"), type: ylog ? "log" : "linear"}};
}
const cfgMini = {responsive:true, displayModeBar:false};
const cfg = {responsive:true, displaylogo:false, modeBarButtonsToRemove:['select2d','lasso2d','autoScale2d'],
  toImageButtonOptions:{format:"png", filename:"uzbekistan_tourism_monitor", width:1600, height:800, scale:2}};
function aggregate(dates, vals, g){
  if (g === "day") return {x:dates, y:vals};
  const key = d => g === "year" ? d.slice(0,4) : g === "month" ? d.slice(0,7) + "-01" : (() => {
    const x = new Date(d + "T00:00:00Z"); const wd = (x.getUTCDay() + 6) % 7; x.setUTCDate(x.getUTCDate() - wd);
    return x.toISOString().slice(0,10); })();
  const m = new Map(), n = new Map();
  dates.forEach((d,i) => { const k = key(d); if (vals[i] != null) { m.set(k, (m.get(k)||0) + vals[i]); } n.set(k, (n.get(k)||0) + 1); });
  const full = g === "week" ? 7 : g === "month" ? 28 : 365;
  const keys = [...m.keys()].filter((k,i,a) => i < a.length - 1 || n.get(k) >= full);
  return {x: g === "year" ? keys.map(k => k + "-07-01") : keys, y: keys.map(k => m.get(k))};
}
// ---------------------------------------------------------------- overview: the answers first
const chg = (v, base) => { const x = v / base - 1; return (x >= 0 ? "+" : "−") + dec(Math.abs(x) * 100, Math.abs(x) >= .095 ? 0 : 1) + "%"; };
const usd = v => "$" + nf(v);
const usdM = v => v >= 1000 ? "$" + dec(v / 1000, 2) + " " + t("bln") : "$" + nf(v) + " " + t("mln");
const monLong = ym => t("months_long").split(",")[+ym.slice(5) - 1] + " " + ym.slice(0, 4);
const MKEYS = {zh:"China", ko:"Republic of Korea", ja:"Japan", de:"Germany", tr:"Türkiye", it:"Italy", fr:"France", hi:"India", kk:"Kazakhstan", ky:"Kyrgyzstan", tg:"Tajikistan", tk:"Turkmenistan", ps:"Afghanistan"};
function lastMonth(){
  const MM = D.map && D.map.months; if (!MM) return null;
  const a = MM.list.filter(x => !x.f && MM.total[x.m]); if (!a.length) return null;
  const m = a[a.length - 1].m; return {m, r: MM.total[m], MM};
}
function drawOverview(){
  const L = lastMonth(), O = D.overall, q = id => document.getElementById(id);
  if (L) {
    q("ov-title").textContent = t("ov_title", {m: monLong(L.m), v: mln(L.r.v)});
    const f = O && O.forecast && O.forecast[0], F = D.score && D.score.forecasts.find(x => x.level === "TOTAL"), n = (F && F.rows[0]) || (f && {target: f.m, forecast: f.v, lo: f.lo, hi: f.hi});
    q("ov-sub").innerHTML = (L.r.ly ? t("ov_yoy", {p: chg(L.r.v, L.r.ly)}) + " " : "") +
      (n ? t("ov_next", {m: monLong(n.target), v: mln(n.forecast), lo: mln(n.lo), hi: mln(n.hi)}) : "");
    const rows = Object.keys(L.MM.by).filter(id => L.MM.by[id][L.m]).map(id => [id, L.MM.by[id][L.m]]).filter(x => !x[1].e).sort((a, b) => b[1].v - a[1].v).slice(0, 8);
    q("ov-who-t").textContent = t("ov_who_t", {m: monLong(L.m)});
    const mx = rows.length ? rows[0][1].v : 1;
    q("ov-who").innerHTML = rows.map(([id, r]) => `<li><button data-go="${id}"><span>${flag(A2[id])} ${cname(A2[id])}</span><span class="v">${nf(r.v)}</span><span class="bar" style="width:${r.v / mx * 100}%"></span></button></li>`).join("");
    q("ov-who").querySelectorAll("button").forEach(b => b.onclick = () => { MAPS.pick && MAPS.pick(b.dataset.go, L.m); location.hash = "map"; });
  }
  drawHero();
  const A = [];
  const add = (view, question, answer, detail, fc) => A.push(`<a href="#${view}"><span class="q">${question}</span><span class="a${fc ? " fc" : ""}">${answer}</span><span class="d">${detail}</span><span class="m">${t("more_" + view)}</span></a>`);
  const I = D.income, il = I && I.months.filter(x => x.inc != null).slice(-1)[0];
  if (il) add("income", t("q_income"), t("a_income", {v: usdM(il.inc), m: monLong(il.m)}), t("d_income", {v: usd(il.per)}));
  const P = D.leisure && D.leisure.yearly && D.leisure.yearly.slice(-1)[0];
  if (P) add("purpose", t("q_purpose"), t("a_purpose", {p: Math.round(P.leisure / P.total * 100)}), t("d_purpose", {r: Math.round(P.relatives / P.total * 100), y: P.year}));
  const R = D.attraction && D.attraction.rows.filter(r => r.group === "A").slice(0, 3);
  if (R && R.length) add("markets", t("q_markets"), R.map(r => cname(A2[r.num], r.name)).join(", "), t("d_markets"));
  const V = viewStats().filter(x => x.yoy != null && x.cur > 1500).sort((a, b) => b.yoy - a.yoy)[0];
  if (V) add("interest", t("q_interest"), V.name, t("d_interest", {p: chg(V.yoy, 1)}));
  const acc = D.score && D.score.accuracy.find(r => r.level === "TOTAL"), b = acc && acc.backtest && acc.backtest[1], lv = acc && acc.live && acc.live[1];
  if (b) add("arrivals", t("q_trust"), t("a_trust", {p: dec(b.mae * 100)}), lv ? t("d_trust_live", {n: lv.n, p: dec(lv.mae * 100)}) : t("d_trust", {n: b.n}));
  const U = D.map && D.map.upcoming && D.map.upcoming[0];
  if (U) add("events", t("q_events"), esc(U.title.replace(/\s*\([^)]*\)\s*$/, "")), U.precision && U.precision !== "day" ? U.date.slice(0, 4) + ", " + t("approx") : t("in_days", {n: U.days}));
  q("answers").innerHTML = A.join("");
}
const esc = x => String(x ?? "").replace(/[&<>"]/g, c => ({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
function drawHero(){
  const O = D.overall; if (!O || typeof Plotly === "undefined") return;
  const mo = O.points.filter(p => p.kind === "month" || p.kind === "span").slice(-24), F = D.score && D.score.forecasts.find(x => x.level === "TOTAL");
  const fc = F ? F.rows.map(r => ({m: r.target, v: r.forecast, lo: r.lo, hi: r.hi})) : O.forecast || [];
  const tr = [{type: "bar", x: mo.map(p => p.m + "-01"), y: mo.map(p => p.v), marker: {color: css("--fact")}, name: t("key_fact"),
      customdata: mo.map(p => monLong(p.m)), hovertemplate: "%{customdata}: %{y:,.0f}<extra></extra>"},
    {type: "bar", x: fc.map(p => p.m + "-01"), y: fc.map(p => p.v), name: t("key_fc"), marker: FCM(),
      error_y: {type: "data", symmetric: false, array: fc.map(p => p.hi - p.v), arrayminus: fc.map(p => p.v - p.lo), color: css("--fctext"), thickness: 1.5, width: 4},
      customdata: fc.map(p => [monLong(p.m), nf(p.lo), nf(p.hi)]), hovertemplate: "%{customdata[0]}: ≈ %{y:,.0f} (%{customdata[1]}–%{customdata[2]})<extra></extra>"}];
  const L = layout("", false); L.showlegend = false; L.hovermode = "closest"; L.bargap = .22;
  L.xaxis = Object.assign({gridcolor: "rgba(0,0,0,0)", type: "date"}, dateTicks(mo.concat(fc).map(p => p.m), NARROW ? 6 : 3)); L.margin = {l: 44, r: 6, t: 8, b: 42};
  Plotly.react("hero-chart", tr, L, cfgMini);
}
// month labels in the page language (Plotly itself has no Uzbek month names)
function dateTicks(ms, step){ const k = ms.filter((m, i) => (+m.slice(5) - 1) % step === 0);
  return {tickmode: "array", tickvals: k.map(m => m + "-01"), ticktext: k.map((m, i) => months()[+m.slice(5) - 1] + (i === 0 || +m.slice(5) <= step && +m.slice(5) === 1 ? "<br>" + m.slice(0, 4) : ""))}; }
const FCM = () => ({color: "#f0d79c", line: {color: css("--fc"), width: 1}, pattern: {shape: "/", fgcolor: css("--fc"), bgcolor: "#f0d79c", size: 6, solidity: .45}});
// ---------------------------------------------------------------- income
function drawIncome(){
  const I = D.income; if (!I) return;
  const q = id => document.getElementById(id), g = I.group;
  if (g) {
    q("inc-g-what").textContent = t("inc_g_what", {m: monLong(g.m), k: dec(g.other / g.ca)});
    const row = (n, s, v) => `<div class="r"><div class="l"><b>${n}</b><span>${s}</span></div><div class="b"><i style="width:${v / g.other * 72}%"></i>≈ ${usd(v)}</div></div>`;
    q("inc-groups").innerHTML = row(t("inc_ca"), t("inc_ca_s", {p: Math.round(g.share * 100)}), g.ca) + row(t("inc_ot"), t("inc_ot_s", {p: Math.round((1 - g.share) * 100)}), g.other);
  } else q("inc-groups-box").style.display = "none";
  if (typeof Plotly === "undefined") return;
  const a = I.months.filter(x => x.inc != null).slice(-36), f = I.fc;
  const L = layout(t("inc_axis"), false); L.showlegend = false; L.hovermode = "closest"; L.bargap = .2;
  L.xaxis = Object.assign({type: "date", gridcolor: "rgba(0,0,0,0)"}, dateTicks(a.concat(f).map(x => x.m), NARROW ? 12 : 6)); L.margin = {l: 58, r: 8, t: 8, b: 44};
  Plotly.react("inc-chart", [{type: "bar", x: a.map(x => x.m + "-01"), y: a.map(x => x.inc), marker: {color: a.map(x => x.flag ? css("--fact2") : css("--fact"))},
      customdata: a.map(x => monLong(x.m)), hovertemplate: "%{customdata}: $%{y:,.0f} " + t("mln") + "<extra></extra>"},
    {type: "bar", x: f.map(x => x.m + "-01"), y: f.map(x => x.v), marker: FCM(), error_y: {type: "data", symmetric: false, array: f.map(x => x.hi - x.v), arrayminus: f.map(x => x.v - x.lo), color: css("--fctext"), thickness: 1.5, width: 4},
      customdata: f.map(x => [monLong(x.m), nf(x.lo), nf(x.hi)]), hovertemplate: "%{customdata[0]}: ≈ $%{y:,.0f} (%{customdata[1]}–%{customdata[2]}) " + t("mln") + "<extra></extra>"}], L, cfg);
  const fl = a.filter(x => x.flag).slice(-1)[0];
  q("inc-flag").textContent = fl ? t("inc_flagged", {m: monLong(fl.m), v: usdM(fl.inc)}) : "";
  const p = I.months.filter(x => x.per != null && !x.flag).slice(-30), ys = [...new Set(p.map(x => x.m.slice(0, 4)))].slice(-3);
  const L2 = layout("$", false); L2.xaxis = {tickmode: "array", tickvals: [...Array(12).keys()], ticktext: months(), gridcolor: "rgba(0,0,0,0)", range: [-.4, 11.4], zeroline: false};
  L2.yaxis.rangemode = "tozero"; L2.hovermode = "closest"; L2.margin = {l: 50, r: 10, t: 8, b: 66}; L2.legend = {orientation: "h", y: -0.16, yanchor: "top"};
  const col = ["#b9c6d5", css("--fact2"), css("--fact")].slice(-ys.length);
  Plotly.react("inc-per", ys.map((y, i) => { const r = p.filter(x => x.m.startsWith(y));
    return {type: "scatter", mode: "lines+markers", name: y, x: [...Array(12).keys()], y: [...Array(12).keys()].map(k => (r.find(x => +x.m.slice(5) - 1 === k) || {}).per ?? null), connectgaps: false, line: {color: col[i], width: i === ys.length - 1 ? 3 : 2}, marker: {size: 7},
      customdata: [...Array(12).keys()].map(k => monLong(y + "-" + String(k + 1).padStart(2, "0"))), hovertemplate: "%{customdata}: $%{y:,.0f}<extra></extra>"}; }), L2, cfgMini);
}
function drawPackages(){
  const P = D.packages; if (!P || !P.length) { document.getElementById("pk-box").style.display = "none"; return; }
  const c = (v, n) => v == null ? "—" : usd(v) + `<div class="rng">${t("pk_n", {n})}</div>`;
  document.getElementById("pk-table").innerHTML = `<thead><tr><th>${t("c_market")}</th><th>${t("pk_days")}</th><th>${t("pk_fl")}</th><th>${t("pk_nofl")}</th></tr></thead><tbody>` +
    P.map(r => `<tr><td>${flag(r.a2)} ${ckey(r.market)}</td><td>${dec(r.days)}</td><td>${c(r.usd_flight, r.n_flight)}</td><td>${c(r.usd_noflight, r.n_noflight)}</td></tr>`).join("") + "</tbody>";
}
// ---------------------------------------------------------------- small charts
function spark(vals, opt){            // inline SVG: bars (months, gaps allowed) or a line (weeks)
  const W = 200, H = 52, v = vals.map(x => x == null ? null : +x), mx = Math.max(...v.filter(x => x != null), 1);
  if (opt === "bar") { const w = W / v.length;
    return `<svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" aria-hidden="true">` + v.map((x, i) => x == null
      ? `<rect x="${i * w + w * .1}" y="${H - 1.5}" width="${w * .8}" height="1.5" fill="#c3cedb"/>`
      : `<rect x="${i * w + w * .1}" y="${H - x / mx * (H - 2)}" width="${w * .8}" height="${x / mx * (H - 2)}" fill="var(--fact)"/>`).join("") + "</svg>"; }
  const pt = v.map((x, i) => x == null ? null : `${(i / (v.length - 1) * W).toFixed(1)},${(H - 2 - x / mx * (H - 6)).toFixed(1)}`).filter(Boolean);
  return `<svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" aria-hidden="true"><path d="M0,${H}L${pt.join("L")}L${W},${H}Z" fill="#dfe9f5"/><path d="M${pt.join("L")}" fill="none" stroke="var(--fact)" stroke-width="1.8" vector-effect="non-scaling-stroke"/></svg>`;
}
const dirCls = x => x >= .05 ? "up" : x <= -.05 ? "dn" : "";
function drawArrivals(){
  const el = document.getElementById("arrivals"), ks = Object.keys(D.monthly);
  if (!ks.length) { document.getElementById("arrivals-box").style.display = "none"; return; }
  const rows = ks.map(k => { const v = D.monthly[k], x = v.x.slice(-24), y = v.y.slice(-24); let i = y.length - 1; while (i >= 0 && y[i] == null) i--;
    return {k, y, m: i < 0 ? null : x[i].slice(0, 7), last: y[i], ly: i >= 12 ? y[i - 12] : null}; }).filter(r => r.m).sort((a, b) => b.last - a.last);
  el.innerHTML = rows.map(r => `<div class="tile"><div class="n">${r.k === "TOTAL" ? t("total") : flag(EN_A2[r.k]) + " " + ckey(r.k)}</div>
    <div class="s"><span>${lab(r.m)}: ${nf(r.last)}</span>${r.ly ? `<span class="${dirCls(r.last / r.ly - 1)}">${chg(r.last, r.ly)}</span>` : ""}</div>${spark(r.y, "bar")}</div>`).join("");
}
let gran = "week", meas = "views", vsel = "en", VS = null;
function viewStats(){                 // last 28 days against the same 28 days a year earlier
  if (VS && VS.l === LANG + meas) return VS.r;
  const sum = (a, i, n) => { let s = 0, c = 0; for (let k = i - n + 1; k <= i; k++) if (a[k] != null) { s += a[k]; c++; } return c > n * .7 ? s / c : null; };
  const r = D.series.map(s => { const a = meas === "share" && s.share ? s.share : s.daily, e = a.length - 1, cur = sum(a, e, 28), ly = sum(a, e - 364, 28);
    const wk = []; for (let k = 51; k >= 0; k--) wk.push(sum(a, e - k * 7, 7));
    return {lang: s.lang, name: seriesName(s), cur: meas === "share" ? cur : cur * 28, yoy: cur && ly ? cur / ly : null, wk}; });
  VS = {l: LANG + meas, r}; return r;
}
function drawViews(){
  const st = viewStats().slice().sort((a, b) => b.cur - a.cur), el = document.getElementById("v-tiles");
  el.innerHTML = st.map(r => `<button class="tile${r.lang === vsel ? " on" : ""}" data-l="${r.lang}" aria-pressed="${r.lang === vsel}"><div class="n">${r.name}</div>
    <div class="s"><span>${meas === "share" ? dec(r.cur) : nf(r.cur)}</span>${r.yoy ? `<span class="${dirCls(r.yoy - 1)}">${chg(r.yoy, 1)}</span>` : ""}</div>${spark(r.wk)}</button>`).join("");
  el.querySelectorAll("button").forEach(b => b.onclick = () => { vsel = b.dataset.l; drawViews(); if (NARROW) document.getElementById("views-t").scrollIntoView({block: "center"}); });
  const s = D.series.find(x => x.lang === vsel); if (!s) return;
  document.getElementById("views-t").textContent = t("views_one", {n: seriesName(s)});
  if (typeof Plotly === "undefined") return;
  let a;
  if (meas === "share") { const n = aggregate(D.dates, s.share.map(v => v == null ? null : 1), gran), v = aggregate(D.dates, s.share, gran); a = {x: v.x, y: v.y.map((y, i) => y / n.y[i])}; }
  else a = aggregate(D.dates, s.daily, gran);
  const ev = (D.events || []).filter(e => e.markets === "all" || String(e.markets).split("|").includes(vsel)), top = Math.max(...a.y.filter(y => y != null));
  const L = layout(meas === "share" ? t("per_million") : t("views_per", {u: t("u_" + gran)}), false);
  L.yaxis.rangemode = "tozero"; L.xaxis.rangeslider = {visible: false}; L.hovermode = "closest"; L.showlegend = false; L.margin = {l: 60, r: 8, t: 34, b: 34};
  L.xaxis.range = gran === "year" ? undefined : [D.dates[Math.max(0, D.dates.length - 1096)], D.last];
  L.shapes = ev.map(e => ({type: "line", xref: "x", yref: "paper", x0: e.date, x1: e.date, y0: 0, y1: .97, line: {color: "#b9c6d5", width: 1}}));
  const vis = a.x.map((x, i) => gran === "year" || x >= L.xaxis.range[0] ? a.y[i] : null).filter(v => v != null), ymax = gran === "year" ? top : Math.max(...vis);
  L.yaxis.range = [0, ymax * 1.12]; L.yaxis.autorange = false;
  Plotly.react("views", [{x: a.x, y: a.y, type: "scatter", mode: gran === "year" ? "lines+markers" : "lines", line: {color: css("--fact"), width: gran === "day" ? 1.2 : 2}, hovertemplate: "%{x|%Y-%m-%d}: %{y:,.0f}<extra></extra>"},
    {x: ev.map(e => e.date), y: ev.map(() => ymax * 1.07), type: "scatter", mode: "markers", cliponaxis: true, marker: {symbol: "triangle-down", size: 10, color: css("--brick")}, hovertext: ev.map(e => e.date + "<br>" + esc(e.title).replace(/(.{48}\S*)\s/g, "$1<br>")), hoverinfo: "text"}], L, cfg);
}
function drawScore(){
  const S = D.score, box = document.getElementById("score-box");
  if (!S) { box.style.display = "none"; return; }
  const pctf = v => dec(v * 100) + "%";
  const at = document.getElementById("acc-table");
  at.innerHTML = `<thead><tr><th>${t("c_market")}</th><th>${t("c_h1")}</th><th>${t("c_h2")}</th><th>${t("c_h3")}</th><th>${t("c_bias")}</th></tr></thead>`;
  const tb = document.createElement("tbody");
  S.accuracy.forEach(r => {
    const b = r.backtest || {};
    if (!b[1]) return;
    const tr = document.createElement("tr");
    const cells = [ckey(r.level) + (b[1].n < 8 ? " *" : ""), pctf(b[1].mae) + " (" + b[1].n + ")", b[2] ? pctf(b[2].mae) : "—", b[3] ? pctf(b[3].mae) : "—",
                   (b[1].bias > 0 ? "+" : "") + pctf(b[1].bias)];
    cells.forEach((c, i) => { const td = document.createElement("td"); td.textContent = c; if (i === 0 && r.level === "TOTAL") td.style.fontWeight = "600"; tr.appendChild(td); });
    tb.appendChild(tr);
  });
  at.appendChild(tb);
  document.getElementById("live-note").textContent = t("live_note", {a: S.live_logged, b: S.live_scored});
  const ft = document.getElementById("fc-table");
  const first = S.forecasts.find(f => f.rows.length);
  const targets = first ? first.rows.map(r => r.target) : [];
  ft.innerHTML = `<thead><tr><th>${t("c_market")}</th><th>${t("c_last")}</th>` + targets.map(x => "<th>" + lab(x) + "</th>").join("") + "</tr></thead>";
  const fb = document.createElement("tbody");
  S.forecasts.forEach(f => {
    const tr = document.createElement("tr");
    const td0 = document.createElement("td"); td0.textContent = ckey(f.level); if (f.level === "TOTAL") td0.style.fontWeight = "600"; tr.appendChild(td0);
    const td1 = document.createElement("td"); td1.textContent = f.last ? lab(f.last) + ": " + nf(f.last_value) : "—"; tr.appendChild(td1);
    targets.forEach(x => {
      const r = f.rows.find(q => q.target === x); const td = document.createElement("td");
      if (r) {
        const k = x => nf(Math.round(x / 1000) * 1000);     // neighbours: the range is the forecast, rounded to thousands
        const v = document.createElement("div"); v.textContent = f.band ? k(r.lo) + "–" + k(r.hi) : nf(r.forecast);
        const rg = document.createElement("div"); rg.className = "rng"; rg.textContent = f.band ? "≈ " + k(r.forecast) : nf(r.lo) + "–" + nf(r.hi);
        td.append(v, rg);
      } else { td.textContent = t("not_enough"); td.style.color = css("--muted"); }
      tr.appendChild(td);
    });
    fb.appendChild(tr);
  });
  ft.appendChild(fb);
}
function drawLeisure(){
  const P = D.leisure, box = document.getElementById("leisure-box");
  if (!P) { box.style.display = "none"; return; }
  const pct = v => v == null ? "—" : Math.round(v * 100) + "%";
  const yrs = P.yearly.map(r => r.year);
  const parts = [["leisure", t("p_leisure"), css("--teal")], ["relatives", t("p_relatives"), "#b4c3d4"],
                 ["business", t("p_business"), "#7d90a8"], ["other", t("p_other"), "#dde4ec"]];
  const bars = parts.map(([k, n, c]) => ({type: "bar", name: n, x: yrs, marker: {color: c},
    y: P.yearly.map(r => r[k] / r.total * 100), customdata: P.yearly.map(r => r[k] * 1000),
    hovertemplate: "%{x}: %{y:.1f}% (%{customdata:,.0f})<extra>" + n + "</extra>"}));
  const L1 = layout("%", false);
  L1.barmode = "stack"; L1.xaxis = {type: "category", gridcolor: css("--soft")};
  L1.yaxis = {range: [0, 100], ticksuffix: "%", gridcolor: css("--soft")}; L1.hovermode = "closest";
  L1.legend = {orientation: "h", y: -0.12, yanchor: "top", font: {size: 12}}; L1.margin = {l: 44, r: 10, t: 10, b: 80};
  Plotly.react("purpose-years", bars, L1, cfg);
  const pal = ["#0f6470", "#2f9aa5", "#8ccbd0", "#1f5fae", "#8db3de", "#cfd8e3"];
  const byTot = P.stack.filter(s => s.country !== "OTHER").sort((a, b) => d3.sum(b.y.slice(-12)) - d3.sum(a.y.slice(-12))), keep = byTot.slice(0, 5);
  const rest = P.stack.filter(s => !keep.includes(s));
  const stack = keep.concat([{country: "OTHER", y: P.months.map((_, i) => d3.sum(rest, s => s.y[i] || 0))}]);
  const st = stack.map((s, i) => ({type: "bar", name: ckey(s.country), x: P.months.map(m => m + "-01"), y: s.y,
    marker: {color: pal[i % pal.length]}, hovertemplate: "%{y:,.0f}<extra>" + ckey(s.country) + "</extra>"}));
  const L2 = layout(t("people_month"), false);
  L2.barmode = "stack"; L2.xaxis = {type: "date", tickformat: "%Y", dtick: "M12", gridcolor: css("--soft")};
  L2.legend = {orientation: "h", y: -0.12, yanchor: "top", font: {size: 12}}; L2.margin = {l: 56, r: 10, t: 10, b: 100};
  Plotly.react("leisure-months", st, L2, cfg);
  const targets = (P.total.forecast || []).map(f => f.target);
  document.getElementById("leisure-title").textContent = t("leis_table_t", {y: P.ytd_year, m: P.ytd_months});
  const tbl = document.getElementById("leisure-table");
  tbl.innerHTML = `<thead><tr><th>${t("c_country")}</th><th>${t("c_leis_share")}</th><th>${t("c_arrivals")}</th><th>${t("c_of_leis")}</th>`
    + targets.map(x => "<th>" + lab(x) + "</th>").join("") + "</tr></thead>";
  const tb = document.createElement("tbody");
  const cell = (tr, txt, sub, bold) => { const td = document.createElement("td");
    const a = document.createElement("div"); a.textContent = txt; if (bold) a.style.fontWeight = "600"; td.appendChild(a);
    if (sub) { const b = document.createElement("div"); b.className = "rng"; b.textContent = sub; td.appendChild(b); } tr.appendChild(td); };
  [...P.rows, Object.assign({total: true, country: "TOTAL"}, P.total)].forEach(r => {
    const tr = document.createElement("tr");
    cell(tr, ckey(r.country), null, r.total);
    cell(tr, r.total ? (r.ytd_arrivals ? pct(r.ytd_leisure / r.ytd_arrivals) : "—") : pct(r.share),
         r.share_2023 != null ? "2023: " + pct(r.share_2023) : null, r.total);
    cell(tr, nf(r.ytd_arrivals), null, r.total);
    cell(tr, nf(r.ytd_leisure), null, r.total);
    targets.forEach(x => { const f = (r.forecast || []).find(q => q.target === x);
      cell(tr, f ? nf(f.v) : "—", f && f.lo != null ? nf(f.lo) + "–" + nf(f.hi) : null, r.total); });
    tb.appendChild(tr);
  });
  tbl.appendChild(tb);
  const v = P.validation.filter(x => !x.in_sample && x.year >= 2023)
    .map(x => x.year + ": " + (x.error_pct > 0 ? "+" : "") + dec(x.error_pct) + "%").join(", ");
  document.getElementById("leisure-note").textContent = t("leis_check", {v: v});
}
const GROUP_COL = {A: "#12808c", C: "#b4532a", B: "#7ea6d3", D: "#b3bfcd"};
let attrAll = false;
function drawAttraction(){
  const A = D.attraction, box = document.getElementById("attr-box");
  if (!A || !A.rows.length || !D.map || !D.map.topo) { box.style.display = "none"; return; }
  const by = Object.fromEntries(A.rows.map(r => [r.num, r]));
  const g_ = k => t("grp_" + k);
  const msg = r => LANG === "uz" ? r.message_uz : r["message_" + LANG];
  const msgd = r => LANG === "uz" ? r.message_detail : r["message_detail_" + LANG];
  const why = r => LANG === "uz" ? r.why : r["why_" + LANG];
  const chan = r => LANG === "uz" ? r.channels : r["channels_" + LANG];
  const rn = r => cname(A2[r.num], r.name);
  document.getElementById("attr-legend").innerHTML = ["A", "C", "B", "D"].map(k =>
    `<span style="margin-right:14px"><span class="gdot" style="background:${GROUP_COL[k]}"></span>${k} — ${g_(k)}</span>`).join("");
  const svg = d3.select("#amap"), W = 960, H = 470;
  svg.attr("viewBox", `0 0 ${W} ${H}`).selectAll("*").remove();
  const proj = d3.geoNaturalEarth1().fitExtent([[6, 6], [W - 6, H - 6]], {type: "Sphere"}), path = d3.geoPath(proj);
  const g = svg.append("g");
  g.append("path").attr("class", "sphere").attr("d", path({type: "Sphere"}));
  g.append("path").attr("class", "grat").attr("d", path(d3.geoGraticule10()));
  const feats = topojson.feature(D.map.topo, D.map.topo.objects.countries).features;
  const tip = document.getElementById("atip");
  g.append("g").selectAll("path").data(feats).join("path")
    .attr("class", d => "land" + (d.id === "860" ? " uzb" : "")).attr("d", path)
    .attr("style", d => by[d.id] ? `fill:${GROUP_COL[by[d.id].group]}` : null)
    .on("mousemove", (ev, d) => {
      const r = by[d.id]; if (!r) { tip.hidden = true; return; }
      const bx = document.querySelector("#attr-box .mapwrap").getBoundingClientRect();
      tip.innerHTML = `<b>${rn(r)}</b> (${r.group}: ${g_(r.group)})<br><b>${msg(r)}:</b> ${msgd(r)}<br>`
        + `${why(r)}<br>${t("leis_trips_y")}: ${nf(r.leisure)}`
        + (r.headroom ? `<br>${t("headroom")}: +${nf(r.headroom)} / ${t("u_year")}` : "") + `<br>${t("channel")}: ${chan(r)}`;
      tip.hidden = false; tip.style.left = Math.min(ev.clientX - bx.left + 12, bx.width - 270) + "px"; tip.style.top = (ev.clientY - bx.top + 12) + "px"; })
    .on("mouseleave", () => { tip.hidden = true; });
  svg.call(d3.zoom().scaleExtent([1, 8]).translateExtent([[0, 0], [W, H]]).on("zoom", e => g.attr("transform", e.transform)));
  const tbl = document.getElementById("attr-table");
  tbl.innerHTML = `<thead><tr><th>${t("c_market")}</th><th>${t("c_group")}</th><th>${t("leis_trips_y")}</th><th>${t("c_per1000")}</th><th>${t("c_headroom")}</th><th>${t("c_google")}</th><th>${t("c_message")}</th></tr></thead>`;
  const tb = document.createElement("tbody");
  (attrAll ? A.rows : A.rows.slice(0, 8)).forEach(r => {
    const tr = document.createElement("tr");
    const td = (html, cls) => { const c = document.createElement("td"); c.innerHTML = html; if (cls) c.className = cls; tr.appendChild(c); };
    td(`<b>${rn(r)}</b>`);
    td(`<span class="gdot" style="background:${GROUP_COL[r.group]}"></span>${r.group}`, "num");
    td(nf(r.leisure) + (r.share_year ? `<div class="rng">${t("share_lbl")} ${Math.round(r.leisure_share * 100)}% (${r.share_year})</div>` : ""), "num");
    td(r.rate == null || r.near ? "—" : dec(r.rate, 2), "num");
    td(r.headroom ? "+" + nf(r.headroom) : "—", "num");
    td(r.search == null ? "—" : Math.round(r.search) + "%", "num");
    td(`<b>${msg(r)}</b> — ${msgd(r)}<div class="why">${why(r)}. ${t("channel")}: ${chan(r)}</div>`);
    tb.appendChild(tr);
  });
  tbl.appendChild(tb);
  const mb = document.getElementById("attr-more"); mb.hidden = A.rows.length <= 8;
  mb.textContent = attrAll ? t("less") : t("mon_more", {n: A.rows.length - 8}); mb.onclick = () => { attrAll = !attrAll; drawAttraction(); };
  document.getElementById("attr-note").textContent = t("attr_typical", {r: dec(A.typical, 2)});
}
function drawTrends(){
  const T = D.trends, box = document.getElementById("trends-box");
  if (!T || !T.markets || !T.markets.length) { box.style.display = "none"; return; }
  const ms = T.markets.slice().sort((a, b) => a.latest[0] - b.latest[0]);
  const pal = [css("--fact"), "#a9b8c9", "#c1ccd9", "#d5dde7", "#e6ecf3"];
  const dn = T.destinations.map(ckey), mn = m => flag(m.geo) + " " + cname(m.geo);
  const bars = dn.map((d, i) => ({type: "bar", orientation: "h", name: d, y: ms.map(mn),
    x: ms.map(m => m.latest[i]), marker: {color: pal[i]}, hovertemplate: "%{y}: %{x}%<extra>" + d + "</extra>",
    text: i === 0 ? ms.map(m => m.latest[0] + "%") : null, textposition: "inside", insidetextanchor: "start"}));
  const L1 = layout("%", false);
  L1.barmode = "stack"; L1.xaxis = {range: [0, 100], gridcolor: css("--soft"), ticksuffix: "%"};
  L1.yaxis = {automargin: true}; L1.hovermode = "closest";
  L1.legend = {orientation: "h", y: -0.12, yanchor: "top", font: {size: 12}}; L1.margin = {l: 10, r: 10, t: 10, b: 70};
  document.getElementById("trends-latest-title").textContent = T.snapshot ? t("trends_latest_d", {d: T.snapshot}) : t("trends_latest");
  Plotly.react("trends-latest", bars, L1, cfg);
  const lines = T.markets.filter(m => m.geo !== "KZ").map(m => ({type: "scatter", mode: "lines+markers", name: mn(m),
    x: T.years, y: m.years, visible: ["DE", "KR", "IN", "US", "JP"].includes(m.geo) ? true : "legendonly",
    hovertemplate: "%{x}: %{y}%<extra>" + mn(m) + "</extra>"}));
  const L2 = layout("%", false);
  L2.xaxis = {type: "category", gridcolor: css("--soft")}; L2.yaxis.rangemode = "tozero"; L2.yaxis.ticksuffix = "%";
  L2.legend = {orientation: "h", y: -0.12, yanchor: "top", font: {size: 12}}; L2.margin = {l: 40, r: 10, t: 28, b: 110};
  const wc = T.years.indexOf("2026");   // category axis: number-like strings are read as numbers in shapes -> index
  L2.shapes = wc < 0 ? [] : [{type: "line", xref: "x", yref: "paper", x0: wc, x1: wc, y0: 0, y1: 1, line: {color: css("--muted"), width: 1, dash: "dot"}}];
  L2.annotations = wc < 0 ? [] : [{x: wc, y: 1, yref: "paper", text: t("world_cup"), showarrow: false, font: {size: 11, color: css("--muted")}, xanchor: "right", yanchor: "bottom"}];
  Plotly.react("trends-years", lines, L2, cfg);
}
let og = "month";
function drawOverall(){
  const O = D.overall, box = document.getElementById("overall-box");
  if (!O || !O.points || !O.points.length) { box.style.display = "none"; return; }
  const dim = m => new Date(Date.UTC(+m.slice(0,4), +m.slice(5,7), 0)).getUTCDate();
  const per = (m, v) => og === "day" ? v / dim(m) : og === "week" ? v / dim(m) * 7 : v;
  const accent = css("--fc"), ink = css("--fact"), grey = "#93a3b6";
  let tr = [];
  const L = layout(t("og_" + og), false);
  L.xaxis.rangeslider = {visible:false}; L.xaxis.rangeselector = undefined; L.xaxis.type = "date";
  L.yaxis.rangemode = "tozero"; L.hovermode = "x unified";
  if (og === "year") {
    const ys = Object.keys(O.years).sort();
    const act = ys.filter(y => O.years[y].kind === "actual"), fc = ys.filter(y => O.years[y].kind === "forecast");
    tr.push({x:act, y:act.map(y => O.years[y].v), type:"bar", name:t("o_official_y"), marker:{color:ink}, hovertemplate:"%{y:,.0f}<extra></extra>"});
    fc.forEach(y => { const r = O.years[y];
      tr.push({x:[y], y:[r.ytd], type:"bar", name:t("o_actual_m", {y: y, m: r.through}), marker:{color:ink, opacity:0.55}, hovertemplate:"%{y:,.0f}<extra></extra>"});
      tr.push({x:[y], y:[r.v - r.ytd], type:"bar", name:t("o_fc_rest", {y: y}), marker:{color:accent},
        error_y:{type:"data", symmetric:false, array:[r.hi - r.v], arrayminus:[r.v - r.lo], color:accent},
        hovertemplate:`≈ ${nf(r.v)} (${nf(r.lo)} – ${nf(r.hi)})<extra></extra>`}); });
    L.barmode = "stack"; L.xaxis.type = "category";
  } else {
    const P = O.points, yr = P.filter(p => p.kind === "year"), mo = P.filter(p => p.kind === "month" || p.kind === "span"),
          lg = P.filter(p => p.kind === "long");
    const x = p => p.m + "-01";
    tr.push({x:yr.map(x), y:yr.map(p => { const yd = (+p.m.slice(0,4) % 4 === 0) ? 366 : 365;
      return og === "day" ? p.v * 12 / yd : og === "week" ? p.v * 12 / yd * 7 : p.v; }), name:t("o_year12"), mode:"lines",
      line:{color:grey, width:2, dash:"dash", shape:"hv"}, hovertemplate:"%{y:,.0f}<extra></extra>"});
    if (lg.length) tr.push({x:lg.map(x), y:lg.map(p => per(p.m, p.v)), name:t("o_avg_months"), mode:"lines",
      line:{color:grey, width:2, dash:"dot", shape:"hv"}, hovertemplate:"%{y:,.0f}<extra></extra>"});
    tr.push({x:mo.map(x), y:mo.map(p => per(p.m, p.v)), name:t("o_official_m"), mode:"lines+markers",
      line:{color:ink, width:2.5}, marker:{size:7, color:ink, symbol:mo.map(p => p.exact ? "circle" : "circle-open")},
      text:mo.map(p => p.kind === "span" ? t("o_span") : p.exact ? t("o_exact") : t("o_rounded")),
      hovertemplate:"%{y:,.0f} — %{text}<extra></extra>"});
    if (O.forecast && O.forecast.length) {
      const lastP = mo[mo.length - 1], F = O.forecast;
      const fx = [x(lastP)].concat(F.map(x));
      const lo = [lastP.v].concat(F.map(f => f.lo)), hi = [lastP.v].concat(F.map(f => f.hi));
      const ms = [lastP.m].concat(F.map(f => f.m));
      tr.push({x:fx, y:hi.map((v,i) => per(ms[i], v)), mode:"lines", line:{width:0}, showlegend:false, hoverinfo:"skip"});
      tr.push({x:fx, y:lo.map((v,i) => per(ms[i], v)), mode:"lines", line:{width:0}, fill:"tonexty",
        fillcolor:accent + "33", name:t("o_range"), hoverinfo:"skip"});
      tr.push({x:fx.slice(1), y:F.map(f => per(f.m, f.v)), mode:"lines+markers", name:t("o_fc"),
        line:{color:accent, width:2.5, dash:"dot"}, marker:{size:7, color:accent},
        customdata:F.map(f => [per(f.m, f.lo), per(f.m, f.hi)]),
        hovertemplate:"≈ %{y:,.0f} (%{customdata[0]:,.0f} – %{customdata[1]:,.0f})<extra></extra>"});
      tr.push({x:[x(lastP), fx[1]], y:[per(lastP.m, lastP.v), per(F[0].m, F[0].v)], mode:"lines", showlegend:false,
        hoverinfo:"skip", line:{color:accent, width:2.5, dash:"dot"}});
    }
    L.xaxis.tickformat = "%Y"; L.xaxis.dtick = NARROW ? "M24" : "M12";
  }
  L.legend = {orientation:"h", y:-0.12, yanchor:"top", font:{size:12}};
  L.margin.b = NARROW ? 130 : 80;
  Plotly.react("overall", tr, L, cfg);
  const M = O.method, Y = M && O.years[M.year];
  const bt = (O.backtest || []).map(b => t("o_bt_item", {y: b.year, f: nf(b.forecast), a: nf(b.actual),
      e: (b.error_pct > 0 ? "+" : "") + dec(b.error_pct), o: b.inside ? "" : t("o_outside")})).join("; ");
  document.getElementById("overall-method").innerHTML = M ? t("o_method", {y: M.year, v: nf(Y.v), lo: nf(Y.lo), hi: nf(Y.hi),
      m: M.through, ytd: nf(Y.ytd), g: dec(M.central, 3), raw: dec(M.raw_central || M.central, 3)}) + (bt ? "<br>" + t("o_bt", {m: M.through, list: bt}) : "") : "";
}
// ---------------------------------------------------------------- world map + events (redrawn on language change)
const MAPS = {};
(function worldMap(){
  if (typeof d3 === "undefined" || typeof topojson === "undefined" || !D.map) { document.getElementById("map-box").style.display = "none"; return; }
  const M = D.map, svg = d3.select("#map"), W = 960, H = 500;
  svg.attr("viewBox", `0 0 ${W} ${H}`);
  const proj = d3.geoNaturalEarth1().fitExtent([[6, 6], [W - 6, H - 6]], {type: "Sphere"});
  const path = d3.geoPath(proj);
  const g = svg.append("g");
  g.append("path").attr("class", "sphere").attr("d", path({type: "Sphere"}));
  g.append("path").attr("class", "grat").attr("d", path(d3.geoGraticule10()));
  const feats = topojson.feature(M.topo, M.topo.objects.countries).features;
  const years = M.years.length ? M.years : [2025];
  let metric = "arrivals", year = years[years.length - 1], selected = "156", mon = null;
  const MM = M.months;
  const MS = () => t("mon_short").split(",");
  const mlab = ym => { const [y, m] = ym.split("-"); return MS()[+m - 1] + " " + y; };
  const mrec = (id, ym) => MM && MM.by[id] ? MM.by[id][ym] : null;
  const wide = r => r.f && (r.hi - r.lo) / r.v > 0.6;   // range wider than 60 % of the forecast
  function minfo(r){
    if (!r) return t("no_data");
    let h = (r.e || r.f && r.lo != null && r.e === false && r.o === false && "lye" in r ? "≈ " : "") + nf(r.v) + " " + t("tourists_w");
    if (r.f) h += ` <span class="nb">(${t("mon_fc")}; ${t("mon_range")} ${nf(r.lo)}–${nf(r.hi)})</span>` + (wide(r) ? `<br>⚠ ${t("mon_wide")}` : "");
    else if (r.e) h += ` <i>(${t("mon_est")}; ${t("mon_range")} ${nf(r.lo)}–${nf(r.hi)})</i>`;
    else if (r.o) h += ` <i>(${t("mon_off")})</i>`;
    else if (!r.x) h += ` <i>(${t("mon_rounded")})</i>`;
    if (r.ly) h += `<br>${t("mon_ly")}: ${r.lye ? "≈ " : ""}${nf(r.ly)} (${pct(r.v / r.ly - 1)})`;
    return h;
  }
  function monthButtons(){
    const el = document.getElementById("month-btns");
    if (!MM || !MM.list.length) { document.querySelector("#map-box .monthrow").style.display = "none"; return; }
    el.innerHTML = `<button data-mon="" class="${mon ? "" : "on"}">${t("mon_years")}</button>` + MM.list.map((x, i) => {
      const [y, m] = x.m.split("-"), lab = MS()[+m - 1] + (i === 0 || m === "01" ? " " + y : "");
      return `<button data-mon="${x.m}" class="${x.f ? "fc" : ""}${mon === x.m ? " on" : ""}" title="${x.f ? t("mon_fc") : ""}">${lab}</button>`; }).join("");
    el.querySelectorAll("button").forEach(b => b.onclick = () => { mon = b.dataset.mon || null; monthButtons(); paint(); panel(); });
  }
  const slider = document.getElementById("year");
  slider.min = years[0]; slider.max = years[years.length - 1]; slider.value = year;
  const pct = v => (v >= 0 ? "+" : "−") + Math.round(Math.abs(v) * 100) + "%";
  const nm = id => { const c = M.countries[id], f = feats.find(x => x.id === id);
    return cname(A2[id], (c && (LANG === "uz" ? c.n : c.e)) || (f ? f.properties.name : id)); };
  const MARKET_ISO_JS = {zh:"156", ko:"410", ja:"392", de:"276", tr:"792", it:"380", fr:"250", hi:"356", kk:"398", ky:"417", tg:"762", tk:"795", ps:"004", ru:"643"};
  const MK = l => flag(LANG_A2[l]);
  const warm = d3.interpolateRgbBasis(["#e3edf8", "#a9c8ea", "#5f96d0", "#1f5fae", "#0b356d"]);
  const gold = d3.interpolateRgbBasis(["#fbf0d4", "#efd08a", "#d9a23a", "#a87411", "#6e4a04"]);
  const isFc = () => mon && MM.list.find(x => x.m === mon).f;
  const div = d3.interpolateRgbBasis(["#8a3a18", "#d99a7c", "#f1f1ee", "#7dbcc2", "#0a5a63"]);
  function value(id){
    if (mon) { const r = mrec(id, mon); return r ? r.v : null; }
    const c = M.countries[id];
    if (metric === "arrivals") return c && c.y[year] > 0 ? c.y[year] : null;
    if (metric === "growth") { if (!c || !(c.y[year] > 0) || !(c.y[year-1] > 0)) return null; return c.y[year] / c.y[year-1]; }
    const m = M.markets[id]; if (!m) return null;
    return metric === "share" ? m.share30 : (m.change == null ? null : 1 + m.change);
  }
  function scale(){
    const vals = feats.map(f => value(f.id)).filter(v => v != null && v > 0);
    if (mon) return d3.scaleSequentialLog([Math.max(1, d3.min(vals) || 1), d3.max(vals) || 10], isFc() ? gold : warm);
    if (metric === "arrivals") return d3.scaleSequentialLog([10, d3.max(vals) || 10], warm);
    if (metric === "share") return d3.scaleSequentialLog([Math.max(1, d3.min(vals) || 1), d3.max(vals) || 10], warm);
    return d3.scaleDivergingLog([0.25, 1, 4], div).clamp(true);
  }
  const lands = g.append("g").selectAll("path").data(feats).join("path")
    .attr("class", d => "land" + (d.id === "860" ? " uzb" : "")).attr("d", path)
    .on("mousemove", (ev, d) => tip(ev, d)).on("mouseleave", () => { document.getElementById("tip").hidden = true; })
    .on("click", (ev, d) => { selected = d.id; paint(); panel(); });
  svg.call(d3.zoom().scaleExtent([1, 8]).translateExtent([[0, 0], [W, H]]).on("zoom", e => g.attr("transform", e.transform)));
  function label(v){
    if (v == null) return t("no_data");
    if (metric === "arrivals") return nf(v) + " " + t("tourists_w");
    if (metric === "growth") return pct(v - 1) + " " + t("vs_prev_year");
    if (metric === "share") return dec(v) + " / " + t("per_million_short");
    return pct(v - 1) + " " + t("vs_last_year");
  }
  function tip(ev, d){
    const el = document.getElementById("tip"), box = document.querySelector("#map-box .mapwrap").getBoundingClientRect();
    el.innerHTML = mon ? `<b>${nm(d.id)} — ${mlab(mon)}</b><br>${d.id === "860" ? minfo(MM.total[mon]) : minfo(mrec(d.id, mon))}`
                       : `<b>${nm(d.id)}</b><br>${d.id === "860" ? "" : label(value(d.id))}`;
    el.hidden = false; el.style.left = Math.min(ev.clientX - box.left + 12, box.width - 270) + "px"; el.style.top = (ev.clientY - box.top + 12) + "px";
  }
  function paint(){
    const sc = scale();
    lands.style("fill", d => { const v = value(d.id); return v == null ? null : sc(v); })
         .classed("nodata", d => value(d.id) == null).classed("sel", d => d.id === selected);
    lands.filter(d => d.id === selected).raise();
    rankBox();
    document.getElementById("yearrow").style.display = !mon && (metric === "arrivals" || metric === "growth") ? "flex" : "none";
    document.getElementById("metric-btns").style.display = mon ? "none" : "flex";
    document.getElementById("yearlbl").textContent = year + (metric === "growth" ? " " + t("vs_year", {y: year - 1}) : "");
    legend(sc);
  }
  function legend(sc){
    const el = document.getElementById("legend"), dom = sc.domain(), n = 6;
    const stops = d3.range(n).map(i => mon || metric === "arrivals" || metric === "share"
      ? Math.exp(Math.log(dom[0]) + i/(n-1) * (Math.log(dom[dom.length-1]) - Math.log(dom[0])))
      : Math.exp(Math.log(0.25) + i/(n-1) * Math.log(16)));
    const grad = stops.map((v,i) => `${sc(v)} ${i/(n-1)*100}%`).join(",");
    const ticks = mon || metric === "arrivals" ? [stops[0], stops[n-1]].map(v => d3.format(".2s")(v))
      : metric === "share" ? [stops[0], stops[n-1]].map(v => v.toFixed(0)) : ["−75%", "0", "+300%"];
    const title = mon ? t("lg_month", {m: mlab(mon)}) + (MM.list.find(x => x.m === mon).f ? " (" + t("mon_fc") + ")" : "") : {arrivals: t("lg_arrivals", {y: year}), growth: t("lg_growth", {y: year}), share: t("lg_share"), change: t("lg_change")}[metric];
    el.innerHTML = `<div>${title}</div><div class="bar" style="background:linear-gradient(90deg,${grad})"></div><div class="ticks">${ticks.map(x=>`<span>${x}</span>`).join("")}</div>` +
      (!mon && (metric === "share" || metric === "change") ? `<div style='margin-top:3px'>${t("lg_only_tracked")}</div>` : "");
  }
  function pp(x){ return x && x.p != null ? "~" + Math.round(x.p*100) + "%" : t("not_enough"); }
  const TOPN = 12; let allRanks = false;
  function rankBox(){                 // ranking under the map: the chosen month, or the chosen year
    const el = document.getElementById("rank-box");
    if (!mon && metric !== "arrivals") { el.innerHTML = ""; return; }
    let rows, tot, title;
    if (mon) { tot = MM.total[mon]; title = t("mon_rank", {m: mlab(mon)});
      rows = Object.keys(MM.by).filter(id => MM.by[id][mon]).map(id => [id, MM.by[id][mon]]); }
    else { tot = {v: M.totals[year]}; title = t("mon_rank", {m: year});
      rows = Object.keys(M.countries).filter(id => M.countries[id].y[year] > 0).map(id => [id, {v: M.countries[id].y[year], x: true}]); }
    rows.sort((a, b) => b[1].v - a[1].v);
    const est = x => x.e || x.f, mx = rows.length ? rows[0][1].v : 1, show = allRanks ? rows : rows.slice(0, TOPN);
    const one = ([id, x]) => `<button class="rk" data-id="${id}"><span>${flag(A2[id])} ${nm(id)}${tot && tot.v ? ` <span class="note">${x.v / tot.v < .001 ? "<" + dec(.1) : dec(x.v / tot.v * 100)}%</span>` : ""}</span>` +
      `<span class="v">${est(x) ? "≈ " : ""}${nf(x.v)}${est(x) ? `<br><span class="rng">${wide(x) ? "⚠ " : ""}${nf(x.lo)}–${nf(x.hi)}</span>` : ""}</span><span class="bar${est(x) ? " est" : ""}" style="width:${Math.max(1, x.v / mx * 100)}%"></span></button>`;
    el.innerHTML = `<h3 class="title">${title}</h3><p class="what">${t("mon_total")}: <b>${tot && tot.v ? nf(tot.v) : "—"}</b></p><div class="rank">${show.map(one).join("")}</div>` +
      (rows.length > TOPN ? `<p><button id="rk-more">${allRanks ? t("less") : t("mon_more", {n: rows.length - TOPN})}</button></p>` : "") +
      (mon ? `<p class="note">${isFc() ? t("mon_fc_note") + (rows.some(x => wide(x[1])) ? " ⚠ — " + t("mon_wide") : "") : t("mon_act_note")} ${rows.some(x => x[1].e) ? t("mon_est_note") : ""}</p>` : "");
    el.querySelectorAll(".rk").forEach(b => b.onclick = () => { selected = b.dataset.id; paint(); panel(); if (NARROW) document.getElementById("panel").scrollIntoView({block: "center"}); });
    const m = document.getElementById("rk-more"); if (m) m.onclick = () => { allRanks = !allRanks; rankBox(); };
  }
  function monthPanel(){
    const el = document.getElementById("panel"), tot = MM.total[mon];
    let h = "";
    const r = mrec(selected, mon);
    if (selected !== "860") {
      h += `<h3>${flag(A2[selected])} ${nm(selected)} — ${mlab(mon)}</h3>`;
      h += r ? `<p>${minfo(r)}</p><div id="mini1" class="mini"></div>` : `<p class="note">${t("mon_nodata_c")}</p>`;
      const rl = (MM.rel || {})[selected];
      if (rl && rl.length) h += `<b>${t("mon_rel_t")}</b><ul class="evlist">` + rl.slice(-4).reverse().map(x => {
        const per = x.m === 12 ? t("mon_full_year", {y: x.y}) : (x.m === 1 ? MS()[0] : MS()[0] + "–" + MS()[x.m - 1]) + " " + x.y;
        return `<li>${per}: <b>${nf(x.ytd)}</b>` + (x.prev ? ` (${t("mon_rel_prev")} ${nf(x.prev)}, ${pct(x.ytd / x.prev - 1)})` : "") +
          (x.leisure ? `, ${t("mon_leisure")} ${Math.round(x.leisure / x.ytd * 100)}%` : "") +
          ` <a href="${x.url}" target="_blank" rel="noopener">${t("source")}</a></li>`; }).join("") + `</ul>`;
    }
    if (selected === "860" && tot) h += `<h3>${cname("UZ")} — ${mlab(mon)}</h3><p>${minfo(tot)}</p>`;
    el.innerHTML = h;
    if (!r || typeof Plotly === "undefined") return;
    const ser = MM.by[selected], ks = Object.keys(ser).sort(), act = ks.filter(k => !ser[k].f), fc = ks.filter(k => ser[k].f);
    const tr = [{type: "bar", x: act.map(k => k + "-01"), y: act.map(k => ser[k].v), name: t("mon_actual"),
      marker: {color: act.map(k => ser[k].e ? css("--fc") : k === mon ? css("--fact") : css("--fact2"))},
      hovertemplate: "%{y:,.0f}%{text}<extra></extra>", text: act.map(k => ser[k].e ? " (≈ " + t("mon_est") + ")" : "")}];
    if (fc.length) tr.push({type: "scatter", mode: "markers", x: fc.map(k => k + "-01"), y: fc.map(k => ser[k].v), name: t("mon_fc"),
      marker: {size: 9, color: css("--fc")},
      error_y: {type: "data", symmetric: false, array: fc.map(k => ser[k].hi - ser[k].v), arrayminus: fc.map(k => ser[k].v - ser[k].lo), color: css("--fctext")},
      hovertemplate: "%{y:,.0f}<extra></extra>"});
    Plotly.react("mini1", tr, {paper_bgcolor:"rgba(0,0,0,0)", plot_bgcolor:"rgba(0,0,0,0)", margin:{l:48,r:6,t:26,b:40},
      font:{family:FONT, size:12.5, color:css("--muted")}, showlegend:false, separators: LANG === "en" ? ".," : ", ",
      title:{text:t("mon_series"), font:{size:13}}, xaxis:Object.assign({type:"date", gridcolor:"rgba(0,0,0,0)"}, dateTicks(ks, 3)),
      yaxis:{gridcolor:css("--soft"), rangemode:"tozero"}}, {displayModeBar:false, responsive:true});
  }
  function panel(){
    if (mon) return monthPanel();
    const id = selected, c = M.countries[id], m = M.markets[id], el = document.getElementById("panel");
    if (id === "860") { el.innerHTML = `<h3>${cname("UZ")}</h3><p class="note">${t("total_foreign")}:</p><dl class="kv">${Object.entries(M.totals).map(([y,v])=>`<dt>${y}</dt><dd>${nf(v)}</dd>`).join("")}</dl>`; return; }
    let h = `<h3>${flag(A2[id])} ${nm(id)}</h3><dl class="kv">`;
    if (c) {
      const ly = years[years.length-1], v = c.y[ly], v0 = c.y[ly-1], share = M.totals[ly] ? v / M.totals[ly] : null;
      h += `<dt>${t("tourists_y", {y: ly})}</dt><dd>${v ? nf(v) : "—"}</dd>`;
      if (v0) h += `<dt>${t("vs_year", {y: ly - 1})}</dt><dd>${pct(v / v0 - 1)}</dd>`;
      if (share) h += `<dt>${t("share_total")}</dt><dd>${dec(share * 100, 2)}%</dd>`;
    } else h += `<dt>${t("tourists_w")}</dt><dd>${t("no_data")}</dd>`;
    const mm = M.monthly[id];
    if (mm && mm.length) h += `<dt>${t("in_months", {y: mm[0].m.slice(0,4), n: mm.length})}</dt><dd>${nf(d3.sum(mm, x => x.v))}</dd>`;
    if (m) {
      h += `<dt>${t("wiki_30")}</dt><dd>${nf(m.views30)}</dd>`;
      if (m.share30 != null) h += `<dt>${t("per_million_med")}</dt><dd>${dec(m.share30)}</dd>`;
      if (m.change != null) h += `<dt>${t("interest_yoy")}</dt><dd>${pct(m.change)}</dd>`;
    }
    h += `</dl><div id="mini1" class="mini"></div>`;
    if (m) h += `<div id="mini2" class="mini"></div>`;
    const effs = (M.effects[id] || []);
    const ups = (M.upcoming || []).filter(u => u.isos.includes(id));
    if (effs.length) h += `<details><summary>${t("past_events")} (${effs.length})</summary><ul class="evlist">` + effs.map(e => `<li>${e.date}: ${e.title} — ${t("wiki_w")} ${e.wiki_ratio == null ? "—" : "×" + dec(e.wiki_ratio, 2)}, ${t("tourists_w")} ${e.excess == null ? t("pending") : "×" + dec(e.excess, 2)}${(e.arr_verdict||"").includes("(") ? " (" + t("unreliable") + ")" : ""}</li>`).join("") + `</ul></details>`;
    if (ups.length) h += `<details open><summary>${t("upcoming_w")} (${ups.length})</summary><ul class="evlist">` + ups.map(u => `<li>${u.date}: ${u.title} — ${pp(u.estimate.info)} ${t("interest_w")}, ${pp(u.estimate.arr)} ${t("tourists_w")}</li>`).join("") + `</ul></details>`;
    if (!m) h += `<p class="note">${t("not_tracked")}</p>`;
    el.innerHTML = h;
    if (typeof Plotly === "undefined") return;
    const mini = (title, xtype) => ({paper_bgcolor:"rgba(0,0,0,0)", plot_bgcolor:"rgba(0,0,0,0)", margin:{l:44,r:6,t:22,b:26},
      font:{family:FONT, size:12.5, color:css("--muted")}, showlegend:false, separators: LANG === "en" ? ".," : ", ",
      title:{text:title, font:{size:13}}, xaxis:{type:xtype, gridcolor:css("--soft")},
      yaxis:{gridcolor:css("--soft"), rangemode:"tozero"}});
    const dt = L => { L.xaxis.tickformat = "%m.%Y"; return L; };
    if (c) { const L1 = mini(t("mini_arr"), "linear"); L1.xaxis.dtick = 2; L1.xaxis.tickformat = "d";
      Plotly.react("mini1", [{type:"bar", x:Object.keys(c.y).map(Number), y:Object.values(c.y), marker:{color:css("--fact")}}],
      L1, {displayModeBar:false, responsive:true}); }
    if (m) { const s = D.series.find(x => x.lang === m.lang), n = 730;
      Plotly.react("mini2", [{type:"scatter", mode:"lines", x:D.dates.slice(-n), y:s.avg7.slice(-n), line:{color:css("--fact"), width:1.6}}],
      dt(mini(t("mini_wiki"), "date")), {displayModeBar:false, responsive:true}); }
  }
  document.querySelectorAll("[data-metric]").forEach(b => b.onclick = () => { metric = b.dataset.metric;
    document.querySelectorAll("[data-metric]").forEach(x => x.classList.toggle("on", x === b)); paint(); });
  slider.oninput = () => { year = +slider.value; paint(); };

  // upcoming / past events cards
  const box = document.getElementById("upcoming"), U = M.upcoming || [], R = M.recent || [];
  const sg = v => (v > 0 ? "+" : v < 0 ? "−" : "±") + nf(Math.abs(v));
  const mkt = l => MK(l) + " " + nm(MARKET_ISO_JS[l]);
  function expect(u){
    const x = u.estimate.expected || {};
    if (!x.markets || !Object.keys(x.markets).length) return `<p class="note">${t("exp_none", {n: x.n || 0})}</p>`;
    const rows = Object.entries(x.markets).sort((a,b) => b[1].base_month - a[1].base_month).map(([l,m]) =>
      `<tr><td>${mkt(l)}</td><td>${nf(m.base_month)}</td><td><b>${sg(m.mid)}</b></td><td>${sg(m.low)} … ${sg(m.high)}</td><td class="note">${m.basis}</td></tr>`).join("");
    const concl = x.q25 > 1.05 ? t("exp_rose") : t("exp_flat");
    return `<p style="margin:8px 0 0"><b>${t("exp_t")}</b> <span class="note">(${t("exp_n", {n: x.n})})</span></p>` +
      `<table class="exp"><tr><th>${t("c_market")}</th><th>${t("c_now_month")}</th><th>${t("c_expected")}</th><th>${t("c_range")}</th><th>${t("c_basis")}</th></tr>${rows}</table><p class="note" style="margin:4px 0 0">${concl}</p>`;
  }
  const row = (lbl, x) => x && x.p != null
    ? `<span>${lbl}</span><span><div class="meter"><i style="width:${Math.round(x.p*100)}%"></i></div> <b>~${Math.round(x.p*100)}%</b> — ${t("in_similar", {k: x.k, n: x.n, c: t("conf_" + x.conf)})}</span>`
    : `<span>${lbl}</span><span>${t("not_enough_n", {n: x ? x.n : 0})}</span>`;
  let dir = "next", win = 366;
  const card = u => `<div class="upcard"><b>${u.title}</b><div class="note">${u.date}${u.precision && u.precision !== "day" ? " (" + t("approx") + ": " + t("prec_" + u.precision) + ")" : ""}, ${t("in_days", {n: u.days})}<br>${t("type_" + u.type)}: ` +
      `${u.markets === "all" ? t("all_distant") : u.markets === "neighbours" ? t("neighbours") : u.isos.map(nm).join(", ")}${u.source ? ` <a href="${u.source}" target="_blank" rel="noopener">${t("source")}</a>` : ""}</div>` +
      `<div class="p">${row(t("info_search"), u.estimate.info)}${row(t("arrivals_w"), u.estimate.arr)}</div>` + expect(u) + `</div>`;
  const pastCard = r => {
    const rows = r.rows.map(x => `<tr><td>${mkt(x.lang)}</td><td>${x.wiki_ratio == null ? "—" : "×" + dec(x.wiki_ratio, 2) + " (" + (x.wiki_overlap ? t("mixed") : t("wv_" + (x.wiki_verdict || "none"))) + ")"}</td>` +
      `<td>${x.arr_before == null ? t("pending") : nf(x.arr_before) + " → " + nf(x.arr_after)}</td><td>${x.excess == null ? "—" : "×" + dec(x.excess, 2)}</td></tr>`).join("");
    return `<div class="upcard"><b>${r.title}</b><div class="note">${r.date}, ${t("days_ago", {n: r.days_ago})}. ${t("type_" + r.type)}${r.source ? ` <a href="${r.source}" target="_blank" rel="noopener">${t("source")}</a>` : ""}</div>` +
      `<table class="exp"><tr><th>${t("c_market")}</th><th>${t("c_wiki7")}</th><th>${t("c_before_after")}</th><th>${t("c_diff")}</th></tr>${rows}</table></div>`;
  };
  function renderList(){
    const wn = t("win_" + win);
    if (dir === "next") {
      const L = U.filter(u => u.days < win);
      box.innerHTML = L.length ? L.map(card).join("") : `<p class="note">${t("none_next", {w: wn, e: U.length ? U[0].date + " — " + U[0].title : "—"})}</p>`;
    } else {
      const L = R.filter(r => r.days_ago < win);
      box.innerHTML = L.length ? L.map(pastCard).join("") : `<p class="note">${t("none_past", {w: wn})}</p>`;
    }
  }
  document.querySelectorAll("[data-dir]").forEach(b => b.onclick = () => { dir = b.dataset.dir;
    document.querySelectorAll("[data-dir]").forEach(x => x.classList.toggle("on", x === b)); renderList(); });
  document.querySelectorAll("[data-win]").forEach(b => b.onclick = () => { win = +b.dataset.win;
    document.querySelectorAll("[data-win]").forEach(x => x.classList.toggle("on", x === b)); renderList(); });
  MAPS.pick = (id, m) => { selected = id; if (m) mon = m; };
  MAPS.events = () => renderList();
  MAPS.refresh = () => { monthButtons(); paint(); panel(); };
})();
function renderEvents(){
  const box = document.getElementById("events-box");
  if (!D.effects || !D.effects.length) { box.style.display = "none"; return; }
  const av = v => (!v || v === "—") ? t("pending") : v.startsWith("rose") ? t("av_rose") : v.startsWith("fell") ? t("av_fell") : t("av_none");
  const src = Object.fromEntries((D.events||[]).map(e => [e.id, e.source]));
  const mk = l => flag(LANG_A2[l]) + " " + (l === "en" ? t("series_en") : l === "ru" ? t("series_ru") : cname(LANG_A2[l]));
  let h = `<tr><th>${t("c_event")}</th><th>${t("c_date")}</th><th>${t("c_type")}</th><th>${t("c_market")}</th><th>${t("c_wiki7")}</th><th>${t("c_before_after")}</th><th>${t("c_diff")}</th><th>${t("c_result")}</th></tr>`;
  for (const r of D.effects) {
    const mixed = (r.arr_verdict||"").includes("(");
    const wiki = r.wiki_ratio == null ? "—" : `×${dec(r.wiki_ratio, 2)} (${r.wiki_overlap ? t("mixed") : t("wv_" + (r.wiki_verdict || "none"))})`;
    const arr = r.arr_before == null ? t("pending") : `${nf(r.arr_before)} → ${nf(r.arr_after)}` +
      (r.arr_method === "monthly" ? " /" + t("u_month") : ` (${esc((r.arr_window||"").split(" (")[0])})`);
    const ex = r.excess == null ? "—" : `<span class="pill ${r.excess>=1.2?"up":r.excess<=0.83?"down":""}">×${dec(r.excess, 2)}</span>`;
    const v = r.arr_verdict||"";
    const note = v.includes("mixed") ? " — " + t("n_mixed") : v.includes("COVID") ? " — " + t("n_covid")
               : v.includes("season") ? " — " + t("n_season") : (r.season_year ? ` (${t("n_season_y")}: ${r.season_year})` : "");
    h += `<tr class="${mixed?"mixed":""}"><td><a href="${esc(src[r.id])}" target="_blank" rel="noopener">${esc(r.title)}</a></td><td>${esc(r.date)}</td>` +
         `<td>${t("type_" + r.type)}</td><td>${mk(r.lang)}</td><td>${wiki}</td><td>${arr}</td><td>${ex}</td><td>${av(r.arr_verdict)}${note}</td></tr>`;
  }
  document.getElementById("ev-table").innerHTML = h;
  let s = `<table><tr><th>${t("c_type")}</th><th>${t("c_events")}</th><th>${t("c_wiki_react")}</th><th>${t("c_arr_rose")}</th><th>${t("c_med_diff")}</th></tr>`;
  for (const r of (D.ev_summary||[])) s += `<tr><td>${t("type_" + r.type)}</td><td>${r.events}</td>` +
    `<td>${r.wiki_reacted} / ${r.measured_wiki}</td><td>${r.arrivals_rose} / ${r.measured_arrivals}</td><td>${r.median_excess==null?"—":"×"+dec(r.median_excess, 2)}</td></tr>`;
  document.getElementById("ev-summary").innerHTML = s + "</table>";
}
// ---------------------------------------------------------------- wiring
document.querySelectorAll("[data-gran]").forEach(b => b.onclick = () => {
  gran = b.dataset.gran; document.querySelectorAll("[data-gran]").forEach(x => x.classList.toggle("on", x===b)); drawViews(); });
document.querySelectorAll("[data-meas]").forEach(b => b.onclick = () => {
  meas = b.dataset.meas; VS = null; document.querySelectorAll("[data-meas]").forEach(x => x.classList.toggle("on", x===b)); drawViews(); });
document.querySelectorAll("[data-og]").forEach(b => b.onclick = () => {
  og = b.dataset.og; document.querySelectorAll("[data-og]").forEach(x => x.classList.toggle("on", x===b)); drawOverall(); });
// one view per question; a view is drawn when it is opened (charts need a visible box) and again after a language change
const VIEWS = {overview: [drawOverview], arrivals: [drawOverall, drawArrivals, drawScore], income: [drawIncome, drawPackages], purpose: [drawLeisure],
  markets: [drawAttraction, drawTrends], map: [() => MAPS.refresh && MAPS.refresh()], interest: [drawViews], events: [() => MAPS.events && MAPS.events(), renderEvents], methods: []};
const OLD = {ch1: "arrivals", ch2: "purpose", ch3: "markets", ch4: "map", ch5: "events", ch6: "methods"};
let drawn = new Set(), current = null;
function show(first){
  let v = location.hash.slice(1); v = OLD[v] || v; if (!VIEWS[v]) v = "overview";
  document.querySelectorAll(".view").forEach(e => { e.hidden = e.id !== "v-" + v; });
  document.querySelectorAll("#nav a").forEach(a => { if (a.getAttribute("href") === "#" + v) { a.setAttribute("aria-current", "page");
    const n = document.getElementById("nav"); n.scrollLeft = a.offsetLeft - n.offsetLeft - 60; } else a.removeAttribute("aria-current"); });
  if (v === "map" || !drawn.has(v)) VIEWS[v].forEach(f => { try { f(); } catch (e) { console.error(v, e); } });
  drawn.add(v);
  if (v !== current && !first) window.scrollTo({top: 0, behavior: "instant"});
  current = v;
}
window.addEventListener("hashchange", () => show());
function drawAll(){
  applyStatic(); drawn = new Set(); VS = null;
  if (typeof Plotly === "undefined") document.querySelectorAll(".chart").forEach(c => c.innerHTML = `<p>${t("no_plotly")}</p>`);
  show(true);
}
document.querySelectorAll("[data-lang]").forEach(b => b.onclick = () => {
  LANG = b.dataset.lang;
  try { localStorage.setItem("utm_lang", LANG); } catch (e) {}
  try { const u = new URL(location.href); u.searchParams.set("lang", LANG); history.replaceState(null, "", u); } catch (e) {}
  drawAll();
});
drawAll();
if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { drawn = new Set(); show(true); });
const off = document.getElementById("offline");
if (off) off.onclick = async e => {
  e.preventDefault(); off.textContent = t("dl_preparing");
  try {
    const END = "</scr" + "ipt>";
    const libs = ["plotly.min.js", "d3.min.js", "topojson-client.min.js"];
    let html = await fetch(location.href.split("?")[0]).then(r => r.text());
    for (const name of libs) {
      const code = await fetch(name).then(r => r.text());
      const inline = "<scr" + "ipt>" + code.split(END).join("<\\/scr" + "ipt>") + END;
      html = html.replace('<script src="' + name + '">' + END, () => inline);  // function: "$" stays literal
    }
    const a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([html], {type: "text/html"}));
    a.download = "uzbekistan_tourism_monitor_" + D.last + ".html"; a.click();
    off.textContent = t("dl_offline");
  } catch (err) { off.textContent = t("dl_error"); }
};
</script>
</body>
</html>
"""
