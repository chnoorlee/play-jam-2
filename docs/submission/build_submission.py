#!/usr/bin/env python3
"""构建 2026 WKU Game Jam 提交材料：3 页设计文档 + 1 页 AI 使用声明。

用法：python docs/submission/build_submission.py
依赖：Pillow、qrcode、Playwright（Edge/Chromium）
"""
from __future__ import annotations

import base64
import io
import os
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw
import qrcode
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs"
MEDIA = DOCS / "media"
OUT = DOCS / "submission"
BUILD = OUT / "_build"
BUILD.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)

TEAM_MEMBERS = ["李永志", "李笑涵", "黄子婧", "李沐彤"]
TEAM = " · ".join(TEAM_MEMBERS)
ORIGINAL = "Maker Jackie"
SIGN_DATE = "2026.12.8"
GAME_CN = "潮汕小星球"
GAME_EN = "CHAOSHAN LITTLE PLANET"
URL = "https://chnoorlee.github.io/chaoshan-little-planet/"
DATE = "10 December 2026"


def img_data(path: Path, mime: str | None = None) -> str:
    """把图片文件转成 data URI。"""
    if mime is None:
        suffix = path.suffix.lower()
        mime = {
            ".png": "image/png",
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".webp": "image/webp",
        }.get(suffix, "application/octet-stream")
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode()


def save_jpg(src: Path, dst: Path, width: int | None = None, quality: int = 90) -> Path:
    """压缩为适合 PDF 的 JPEG。"""
    im = Image.open(src).convert("RGB")
    if width and im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(dst, "JPEG", quality=quality, optimize=True)
    return dst


def make_assets() -> dict[str, Path]:
    """生成封面星球、游戏图、缘线图、卡牌、二维码等素材。"""
    assets: dict[str, Path] = {}

    # 封面星球：从标题截图中裁出小星球，做羽化圆形蒙版
    cover_src = Image.open(MEDIA / "title_zh.png").convert("RGB")
    box = (480, 50, 1290, 860)
    planet = cover_src.crop(box)
    side = min(planet.size)
    planet = planet.crop(((planet.width - side) // 2, (planet.height - side) // 2,
                          (planet.width + side) // 2, (planet.height + side) // 2))
    size = 900
    planet = planet.resize((size, size), Image.LANCZOS)
    mask = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(mask)
    feather = 26
    d.ellipse((feather, feather, size - feather, size - feather), fill=255)
    mask = mask.filter(__import__("PIL.ImageFilter", fromlist=["GaussianBlur"]).GaussianBlur(10))
    rgba = planet.convert("RGBA")
    rgba.putalpha(mask)
    cover_path = BUILD / "cover_planet.png"
    rgba.save(cover_path)
    assets["cover"] = cover_path

    assets["gameplay"] = save_jpg(MEDIA / "gameplay_zh.png", BUILD / "gameplay.jpg", width=1400)
    assets["fate"] = save_jpg(MEDIA / "fate_zh.png", BUILD / "fate.jpg", width=1400)
    assets["prologue"] = save_jpg(MEDIA / "prologue_zh.png", BUILD / "prologue.jpg", width=1200)

    # 六张卡牌
    cards = ["beefball", "hongtaoguo", "caoguo", "yinggechui", "qiaopi", "hongtouchuan"]
    for c in cards:
        assets[f"card_{c}"] = save_jpg(ROOT / "cards" / f"{c}.webp", BUILD / f"card_{c}.jpg", width=360, quality=88)

    # 手写签名
    for name in TEAM_MEMBERS:
        assets[f"sig_{name}"] = DOCS / "media" / "signatures" / f"{name}.png"

    # 二维码
    qr = qrcode.QRCode(version=None, box_size=12, border=2)
    qr.add_data(URL)
    qr.make(fit=True)
    qr_img = qr.make_image(fill_color="#7c231b", back_color="#f7f0df").convert("RGB")
    qr_path = BUILD / "qr_demo.png"
    qr_img.save(qr_path)
    assets["qr"] = qr_path

    return assets


CSS = r"""
@page { size: A4; margin: 0; }
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; background: #d9cfb9; }
body {
  font-family: Georgia, "Times New Roman", "Songti SC", "SimSun", serif;
  color: #2a1c13;
  -webkit-print-color-adjust: exact;
  print-color-adjust: exact;
}
:root {
  --paper: #f7f0df;
  --paper-2: #efe3c8;
  --ink: #2a1c13;
  --soft: #5d4633;
  --dim: #8a7460;
  --red: #a23327;
  --deep: #7c231b;
  --gold: #b8893f;
  --line: rgba(42, 28, 19, .22);
}
.page {
  width: 210mm;
  height: 297mm;
  background: var(--paper);
  position: relative;
  overflow: hidden;
  page-break-after: always;
  break-after: page;
  padding: 17mm 18mm 14mm;
}
.page:last-child { page-break-after: auto; break-after: auto; }
.page::before {
  content: "";
  position: absolute;
  inset: 0;
  background-image:
    radial-gradient(rgba(90, 62, 40, .045) 1px, transparent 1px),
    radial-gradient(rgba(90, 62, 40, .035) 1px, transparent 1px);
  background-size: 7px 7px, 11px 11px;
  background-position: 0 0, 3px 5px;
  pointer-events: none;
}
.page > * { position: relative; }

.kicker {
  margin: 0;
  font: 700 8.2pt/1.5 "Segoe UI", Arial, sans-serif;
  letter-spacing: .26em;
  color: var(--red);
  text-transform: uppercase;
}
.kicker.sub { color: var(--dim); letter-spacing: .2em; font-size: 7.2pt; }

/* ---------- 封面 ---------- */
.cover { padding: 0; }
.cover .paper-left { position: absolute; inset: 0; background: linear-gradient(90deg, #f8f1e1 0%, #f8f1e1 52%, rgba(248,241,225,.72) 66%, rgba(248,241,225,0) 82%); }
.cover .medallion {
  position: absolute;
  right: -6mm;
  top: 13mm;
  width: 122mm;
  height: 122mm;
  border-radius: 50%;
  overflow: hidden;
  border: 1px solid var(--gold);
  box-shadow:
    0 0 0 5mm rgba(184,137,63,.10),
    0 0 0 5.3mm rgba(184,137,63,.35),
    0 18mm 40mm rgba(42,28,19,.16);
}
.cover .medallion img { width: 100%; height: 100%; object-fit: cover; display: block; }
.cover-inner { position: absolute; left: 20mm; top: 20mm; width: 108mm; }
.cover h1 {
  margin: 7mm 0 0;
  font-family: KaiTi, STKaiti, "Kaiti SC", "Noto Serif SC", serif;
  font-size: 46pt;
  line-height: 1.02;
  letter-spacing: .12em;
  color: var(--ink);
  text-shadow: 1px 2px 0 rgba(184,137,63,.38);
}
.cover .en {
  margin: 2mm 0 0;
  font: 700 10.5pt/1.5 "Segoe UI", Arial, sans-serif;
  letter-spacing: .34em;
  color: var(--soft);
}
.cover .tagline {
  margin: 6mm 0 0;
  font-size: 12.2pt;
  line-height: 1.55;
  color: var(--soft);
  font-style: italic;
}
.cover .rule-line { margin: 8mm 0 0; height: 1px; background: linear-gradient(90deg, var(--gold), transparent); }
.cover .byline { margin-top: 7mm; }
.cover .label { margin: 0; font: 700 7pt/1.4 "Segoe UI", Arial, sans-serif; letter-spacing: .24em; color: var(--dim); text-transform: uppercase; }
.cover .team { margin: 1.5mm 0 0; font-size: 13.6pt; letter-spacing: .04em; color: var(--ink); }
.cover .origin { margin: 1.4mm 0 0; font: 7.2pt/1.4 "Segoe UI", Arial, sans-serif; color: var(--dim); letter-spacing: .06em; }
.cover .theme { margin-top: 7mm; padding: 5mm 5mm 5mm 6mm; border-left: 2.5pt solid var(--red); background: rgba(162,51,39,.055); }
.cover .theme .t { margin: 0; font: 700 10.5pt/1.4 "Segoe UI", Arial, sans-serif; letter-spacing: .22em; color: var(--red); }
.cover .theme .s { margin: 2mm 0 0; font-size: 10.2pt; line-height: 1.6; color: var(--soft); }
.cover .inside { margin-top: 6mm; }
.cover .inside .label { margin: 0; font: 700 7pt/1.4 "Segoe UI", Arial, sans-serif; letter-spacing: .24em; color: var(--dim); text-transform: uppercase; }
.cover .inside ul { margin: 1.4mm 0 0; padding: 0; list-style: none; }
.cover .inside li { font: 7.8pt/1.75 "Segoe UI", Arial, sans-serif; color: var(--soft); letter-spacing: .02em; }
.cover .inside li b { color: var(--ink); font-weight: 700; }
.cover .logline { margin: 12mm 0 0; width: 106mm; font-size: 13.2pt; line-height: 1.55; font-style: italic; color: var(--ink); letter-spacing: .015em; }
.cover .logline span { color: var(--red); }
.cover .strip { position: absolute; left: 18mm; right: 18mm; bottom: 32mm; display: grid; grid-template-columns: repeat(3, 1fr); gap: 3mm; }
.cover .strip figure img { width: 100%; height: 35mm; object-fit: cover; border: 1px solid var(--line); display: block; }
.cover .strip figcaption { margin-top: 1.2mm; font: 6.6pt/1.4 "Segoe UI", Arial, sans-serif; color: var(--dim); letter-spacing: .04em; }
.cover .meta { position: absolute; left: 18mm; right: 18mm; bottom: 13mm; display: flex; justify-content: space-between; align-items: baseline; font: 7.4pt/1.5 "Segoe UI", Arial, sans-serif; color: var(--soft); letter-spacing: .04em; }
.cover .meta .u { color: var(--deep); font-weight: 700; }
.cover .foot { position: absolute; left: 18mm; right: 18mm; bottom: 7mm; display: flex; justify-content: space-between; border-top: 1px solid var(--line); padding-top: 2mm; font: 6.8pt/1.4 "Segoe UI", Arial, sans-serif; color: var(--dim); letter-spacing: .06em; }
.seal {
  position: absolute; right: 24mm; bottom: 96mm;
  width: 19mm; height: 19mm; display: grid; place-items: center;
  background: var(--red); color: #fff4df;
  font-family: KaiTi, STKaiti, serif; font-size: 22pt;
  transform: rotate(-4deg);
  box-shadow: 0 3px 10px rgba(124,35,27,.25);
}

/* ---------- 内页 ---------- */
.page-head { display: flex; align-items: baseline; gap: 5mm; border-bottom: 1.5pt solid var(--ink); padding-bottom: 2.5mm; }
.page-head .num { font: 700 8pt/1 "Segoe UI", Arial, sans-serif; color: var(--red); letter-spacing: .1em; }
.page-head h2 { margin: 0; font-size: 20pt; letter-spacing: .08em; font-weight: 700; }
.page-head .en { margin-left: auto; font: 700 7pt/1 "Segoe UI", Arial, sans-serif; letter-spacing: .24em; color: var(--dim); text-transform: uppercase; }

.lead { margin: 4mm 0 0; font-size: 11pt; line-height: 1.62; color: var(--ink); }
.lead b { color: var(--red); }

.facts { display: grid; grid-template-columns: repeat(5, 1fr); gap: 0; margin: 4mm 0 0; border-top: 1px solid var(--line); border-bottom: 1px solid var(--line); }
.facts div { padding: 2.2mm 2mm 2.4mm 0; }
.facts div + div { border-left: 1px solid var(--line); padding-left: 2.2mm; }
.facts .k { font: 700 6.4pt/1.4 "Segoe UI", Arial, sans-serif; letter-spacing: .16em; color: var(--dim); text-transform: uppercase; }
.facts .v { margin-top: 1mm; font-size: 7.8pt; line-height: 1.4; color: var(--ink); }

.two { display: grid; grid-template-columns: 1.12fr .88fr; gap: 7mm; margin-top: 5mm; }
.two.flip { grid-template-columns: .9fr 1.1fr; }
h3 { margin: 0 0 2mm; font-size: 11.5pt; letter-spacing: .06em; color: var(--ink); }
h3 .cn { color: var(--red); font-family: KaiTi, STKaiti, serif; margin-left: 2mm; }
p.body { margin: 0 0 2.6mm; font-size: 9.2pt; line-height: 1.62; color: var(--soft); text-align: justify; }
p.body b { color: var(--ink); }

figure { margin: 0; }
figure img { width: 100%; display: block; border: 1px solid var(--line); }
figcaption { margin-top: 1.6mm; font: 7pt/1.4 "Segoe UI", Arial, sans-serif; color: var(--dim); letter-spacing: .03em; }

blockquote {
  margin: 3mm 0 0; padding: 3.5mm 4mm; background: rgba(184,137,63,.1);
  border-left: 2pt solid var(--gold);
  font-size: 9.4pt; line-height: 1.6; color: var(--ink); font-style: italic;
}
blockquote .src { display: block; margin-top: 2mm; font: 700 6.8pt/1.4 "Segoe UI", Arial, sans-serif; letter-spacing: .16em; color: var(--dim); font-style: normal; }

.loop { margin: 2.5mm 0 0; padding: 0; list-style: none; counter-reset: step; }
.loop li { position: relative; padding: 0 0 2.4mm 11mm; counter-increment: step; }
.loop li::before {
  content: counter(step, decimal-leading-zero);
  position: absolute; left: 0; top: .2mm;
  font: 700 9pt/1 "Segoe UI", Arial, sans-serif; color: var(--red);
  border: 1px solid var(--red); padding: 1.4mm 1.6mm;
}
.loop b { display: block; font-size: 9.6pt; color: var(--ink); letter-spacing: .04em; }
.loop span { display: block; margin-top: .6mm; font-size: 8.6pt; line-height: 1.5; color: var(--soft); }

.fate-box { margin-top: 4mm; padding: 4mm 4.5mm; border: 1.2pt solid var(--ink); background: linear-gradient(180deg, rgba(162,51,39,.06), rgba(184,137,63,.08)); }
.fate-box h3 { margin-bottom: 1.6mm; }
.fate-box p { margin: 0; font-size: 8.8pt; line-height: 1.58; color: var(--soft); }
.fate-box .big { color: var(--red); font-weight: 700; }
.fate-box .fate-quote { margin-top: 3mm; padding-top: 2.2mm; border-top: 1px solid var(--line); font-size: 8.4pt; font-style: italic; color: var(--ink); line-height: 1.55; }
.fate-box .fate-quote span { display: block; margin-top: .8mm; font-style: normal; font-size: 7.6pt; color: var(--dim); }
.endquote { position: absolute; left: 18mm; right: 18mm; bottom: 19mm; border-top: 1px solid var(--line); padding-top: 3mm; text-align: center; font-style: italic; font-size: 8.2pt; line-height: 1.6; color: var(--dim); }

.world-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 4mm 7mm; margin-top: 4mm; }
.world-grid .item { border-top: 1px solid var(--line); padding-top: 2.4mm; }
.world-grid .item h4 { margin: 0 0 1.2mm; font-size: 9.8pt; letter-spacing: .03em; }
.world-grid .item h4 span { color: var(--red); font-family: KaiTi, STKaiti, serif; margin-left: 1.6mm; }
.world-grid .item p { margin: 0; font-size: 8.3pt; line-height: 1.55; color: var(--soft); }

.future { margin-top: 5mm; }
.future .pillar { display: grid; grid-template-columns: 6mm 1fr; gap: 3mm; padding: 2.2mm 0; border-top: 1px solid var(--line); }
.future .pillar .n { font: 700 12pt/1.2 "Segoe UI", Arial, sans-serif; color: var(--gold); }
.future .pillar h4 { margin: 0 0 .8mm; font-size: 9.8pt; }
.future .pillar p { margin: 0; font-size: 8.3pt; line-height: 1.5; color: var(--soft); }

.cards { display: grid; grid-template-columns: repeat(6, 1fr); gap: 2.4mm; margin-top: 4mm; }
.cards figure img { border: 1px solid var(--line); }
.cards figcaption { font-size: 6.4pt; text-align: center; margin-top: 1mm; }

.demo { display: grid; grid-template-columns: 1fr 26mm; gap: 5mm; align-items: center; margin-top: 4mm; padding: 4mm 4.5mm; background: var(--ink); color: #f7f0df; }
.demo .t { margin: 0; font: 700 7pt/1.4 "Segoe UI", Arial, sans-serif; letter-spacing: .24em; color: #e2b96f; text-transform: uppercase; }
.demo .u { margin: 1.4mm 0 0; font-size: 10pt; color: #fff6e3; word-break: break-all; }
.demo .n { margin: 1.4mm 0 0; font: 7pt/1.5 "Segoe UI", Arial, sans-serif; color: #d8c7a8; }
.demo img { width: 26mm; height: 26mm; background: #f7f0df; padding: 1mm; }

.credits { margin-top: 4mm; border-top: 1px solid var(--line); padding-top: 2.5mm; font-size: 7.4pt; line-height: 1.55; color: var(--dim); }
.credits b { color: var(--soft); }

.page-foot { position: absolute; left: 18mm; right: 18mm; bottom: 8mm; display: flex; justify-content: space-between; font: 6.8pt/1.4 "Segoe UI", Arial, sans-serif; color: var(--dim); letter-spacing: .08em; border-top: 1px solid var(--line); padding-top: 2mm; }

/* ---------- AI 声明 ---------- */
.ai .stmt { margin: 4mm 0 0; font-size: 8.8pt; line-height: 1.6; color: var(--soft); }
.ai .stmt b { color: var(--ink); }
.ai table { width: 100%; border-collapse: collapse; margin-top: 3mm; font-size: 7.6pt; line-height: 1.45; }
.ai th { text-align: left; font: 700 6.6pt/1.4 "Segoe UI", Arial, sans-serif; letter-spacing: .12em; color: var(--dim); text-transform: uppercase; border-bottom: 1.2pt solid var(--ink); padding: 1.6mm 1.6mm; }
.ai td { vertical-align: top; padding: 1.8mm 1.6mm; border-bottom: 1px solid var(--line); color: var(--soft); }
.ai td:first-child { color: var(--ink); font-weight: 700; width: 27%; }
.ai h3 { margin-top: 4mm; }
.ai ul { margin: 1.5mm 0 0; padding-left: 4.5mm; font-size: 8.4pt; line-height: 1.55; color: var(--soft); }
.ai li { margin-bottom: 1.2mm; }
.ai .callout { margin-top: 3.5mm; padding: 3.5mm 4mm; background: rgba(162,51,39,.06); border-left: 2.5pt solid var(--red); font-size: 8.6pt; line-height: 1.55; color: var(--soft); }
.sign { margin-top: 4mm; border-top: 1.2pt solid var(--ink); padding-top: 3mm; }
.sign .row { display: grid; grid-template-columns: 1fr 1fr 24mm; gap: 5mm; margin-bottom: 2.5mm; align-items: end; font: 8pt/1.4 "Segoe UI", Arial, sans-serif; color: var(--soft); }
.sign .row > div { display: flex; flex-direction: column; justify-content: flex-end; }
.sign .sig { height: 7mm; display: flex; align-items: flex-end; justify-content: center; }
.sign .sig img { max-height: 8mm; max-width: 50mm; object-fit: contain; }
.sign .line { border-bottom: 1px solid var(--ink); height: 2.5mm; }
.sign .name { font-size: 9.4pt; line-height: 1.3; color: var(--ink); letter-spacing: .04em; padding-bottom: 1mm; border-bottom: 1px solid var(--ink); }
.sign .lbl { font-size: 6.8pt; color: var(--dim); letter-spacing: .1em; text-transform: uppercase; }
"""


def cover_html(a: dict[str, Path]) -> str:
    return f"""
<section class="page cover">
  <div class="paper-left"></div>
  <div class="medallion"><img src="{img_data(a['cover'])}" alt="The Chaoshan little planet"></div>
  <div class="cover-inner">
    <p class="kicker">2026 Wenzhou-Kean Game Lab Game Jam</p>
    <p class="kicker sub">Submission · Option 2 · Design document + playable demo</p>
    <h1>{GAME_CN}</h1>
    <p class="en">{GAME_EN}</p>
    <p class="tagline">A last night with the youth Yingge troupe</p>
    <div class="rule-line"></div>
    <div class="byline">
      <p class="label">Team</p>
      <p class="team">{TEAM}</p>
      <p class="origin">Original game by {ORIGINAL}</p>
    </div>
    <div class="theme">
      <p class="t">THEME · FATE / 缘</p>
      <p class="s">Fate is not a destination. It is the people who answer when you call.</p>
    </div>
    <div class="inside">
      <p class="label">Inside this submission</p>
      <ul>
        <li><b>Playable demo</b> — 10–15 minutes, runs in the browser</li>
        <li><b>Design document</b> — 2 pages</li>
        <li><b>AI-use statement</b> — 1 page, e-signed</li>
      </ul>
    </div>
    <p class="logline">One day. Six friends.<br><span>One last dance</span> before one of them leaves home.</p>
  </div>
  <div class="seal">缘</div>
  <div class="strip">
    <figure><img src="{img_data(a['prologue'])}" alt="The opening card"><figcaption>Opening · 缘起 / Where the Threads Meet</figcaption></figure>
    <figure><img src="{img_data(a['gameplay'])}" alt="Morning in the old village"><figcaption>Morning in the old village</figcaption></figure>
    <figure><img src="{img_data(a['fate'])}" alt="The six-thread fate panel"><figcaption>The six-thread fate panel</figcaption></figure>
  </div>
  <div class="meta">
    <span>WebGL · 10–15 minutes · Chinese / English</span>
    <span>Playable demo: <span class="u">{URL}</span></span>
  </div>
  <div class="foot"><span>Original game by {ORIGINAL}</span><span>{DATE}</span></div>
</section>
"""


def page_two_html(a: dict[str, Path]) -> str:
    return f"""
<section class="page">
  <header class="page-head"><span class="num">01</span><h2>The Game</h2><span class="en">A complete arc in one day</span></header>
  <p class="lead">Chaoshan Little Planet is a <b>10–15 minute narrative exploration game</b> set on a hand-built miniature planet. It is the first day of the lunar year. The gods’ parade is tonight. Ahong, the lead drummer of the kids’ yingge troupe, leaves for Shenzhen tomorrow — and five of the six players are still missing.</p>

  <div class="facts">
    <div><div class="k">Genre</div><div class="v">Narrative exploration / collectathon</div></div>
    <div><div class="k">Platform</div><div class="v">WebGL browser, desktop &amp; mobile</div></div>
    <div><div class="k">Playtime</div><div class="v">10–15 minutes</div></div>
    <div><div class="k">Language</div><div class="v">Chinese &amp; English · Teochew romanisation</div></div>
    <div><div class="k">Controls</div><div class="v">WASD + E · on-screen joystick</div></div>
  </div>

  <div class="two">
    <div>
      <h3>The story</h3>
      <p class="body">Across one day, from 9:10 in the morning to the lantern-lit parade, you play <b>A-di</b>, Ahong’s younger cousin. You tap Ahao’s window with a laundry pole, carry Ahai’s goose back from the banana grove, pound beef balls with Ayan, drill yingge sticks with Ajuan, and build a human tower to rescue Arui’s red pompom. Small favours, one per friend: that is how the troupe comes back together.</p>
      <p class="body">At dusk the six of you follow the gods’ sedan to five stations and dance a set at each. In the morning Ahong catches the bus out. The lanterns are still lit. The game ends with a letter — the player’s first <b>qiaopi</b> — addressed to him.</p>
      <blockquote>“You gave me your sticks and said I’ll lead next year. Eat well out there. Come home early for New Year. This is my first qiaopi to you.”<span class="src">— The letter, “To Ahong”</span></blockquote>
    </div>
    <figure>
      <img src="{img_data(a['gameplay'])}" alt="Gameplay in the old village">
      <figcaption>Morning in the old village. The first call is Ahao, upstairs.</figcaption>
    </figure>
  </div>

  <div class="two flip" style="margin-top:4mm">
    <div>
      <h3>The loop</h3>
      <ol class="loop">
        <li><b>Call</b><span>Find a friend, shout under their window, or help them first.</span></li>
        <li><b>Help</b><span>Each friend needs a small favour rooted in Chaoshan life.</span></li>
        <li><b>Taste &amp; learn</b><span>16 foods, 16 old objects, Teochew words with recorded pronunciation.</span></li>
        <li><b>Parade</b><span>All six before dark; walk the five stations of the gods’ parade.</span></li>
      </ol>
    </div>
    <div class="fate-box">
      <h3>Why fate is structural <span style="font-family:KaiTi,STKaiti,serif;color:var(--red)">缘</span></h3>
      <p>The six friends are scattered; the day is a countdown; one of them is leaving. The Game Jam Edition turns the save file into <span class="big">six threads</span> that light up as each friend joins. When the sixth lights, the panel reads <span class="big">缘圆 / FULL CIRCLE</span>. The world carries the same idea: qiaopi letters, red-headed junks, a festival about departure and return.</p>
      <p class="fate-quote">“缘不是等来的。你喊一声，有人应。”<span>Fate is not waiting. You call, and someone answers.</span></p>
    </div>
  </div>
  <div class="page-foot"><span>Chaoshan Little Planet · Game Jam Edition</span><span>1 / 2</span></div>
</section>
"""


def page_three_html(a: dict[str, Path]) -> str:
    cards = [
        ("beefball", "牛肉丸", "beef balls"),
        ("hongtaoguo", "红桃粿", "red peach kueh"),
        ("caoguo", "草粿", "grass jelly"),
        ("yinggechui", "英歌槌", "yingge sticks"),
        ("qiaopi", "侨批", "qiaopi letter"),
        ("hongtouchuan", "红头船", "red-headed junk"),
    ]
    card_html = "".join(
        f'<figure><img src="{img_data(a["card_" + cid])}" alt="{en}"><figcaption>{cn}<br>{en}</figcaption></figure>'
        for cid, cn, en in cards
    )
    return f"""
<section class="page">
  <header class="page-head"><span class="num">02</span><h2>The World</h2><span class="en">Specific, not generic</span></header>

  <div class="world-grid">
    <div class="item">
      <h4>A hometown in your hands <span>小星球</span></h4>
      <p>Twelve places on one globe: Grandma’s house, the ancestral hall, the arcade street, the temple, the pagoda, the Han river bridge, the harbor, the tea mountain, the overseas mansion, the archway street, the village lanes, the fields and the wet market. The planet is a navigable index of a culture, not a backdrop.</p>
    </div>
    <div class="item">
      <h4>Everything is specific <span>潮汕</span></h4>
      <p>Sixteen foods — beef balls, oyster omelette, grass jelly, red peach kueh, dancong tea — and sixteen old objects, from yingge sticks and a qiaopi letter to a kueh mould and a red-headed junk model. Thirty-two illustrated cards record what the player tastes and finds.</p>
    </div>
    <div class="item">
      <h4>Every sound is a recording <span>原声</span></h4>
      <p>Open-licensed field recordings: Freesound (CC0 / CC BY), yingge drums from Wikimedia Commons, Teochew words from Lingua Libre, and street calls shared on Bilibili. Nothing is synthesized; every source is credited in-game.</p>
    </div>
    <div class="item">
      <h4>A bilingual game about a dialect <span>潮语</span></h4>
      <p>Full Chinese and English UI. Teochew terms appear with Peng’im romanisation and a playable pronunciation, so the game can be entered by a judge who does not read Chinese — and still teach the sound of the place.</p>
    </div>
  </div>

  <div class="cards">{card_html}</div>

  <header class="page-head" style="margin-top:6mm"><span class="num">03</span><h2>From Jam to Full Game</h2><span class="en">A scalable spine</span></header>
  <p class="lead" style="font-size:9.6pt;margin-top:3mm">The jam build is a complete arc and a reusable system. The planet is a hub; the day is a loop; the festival is a template.</p>

  <div class="future">
    <div class="pillar"><div class="n">1</div><div><h4>A year of festivals</h4><p>The planet runs on a calendar; 营老爷 is one day. 元宵, 清明, 端午 and 中秋 each bring their own parade, foods and returning characters.</p></div></div>
    <div class="pillar"><div class="n">2</div><div><h4>Six fates, not six errands</h4><p>Each friend’s thread becomes a multi-day arc. Who stays, who leaves, who leads next year is the player’s to decide.</p></div></div>
    <div class="pillar"><div class="n">3</div><div><h4>The qiaopi system</h4><p>Letters become a persistent layer: write to characters, receive replies across seasons, and watch the village change.</p></div></div>
  </div>

  <div class="demo">
    <div>
      <p class="t">Play the demo</p>
      <p class="u">{URL}</p>
      <p class="n">10–15 minutes · headphones recommended · runs in the browser</p>
    </div>
    <img src="{img_data(a['qr'])}" alt="QR code to the demo">
  </div>

  <div class="credits"><b>Original game by {ORIGINAL}.</b> Game Jam team: {TEAM}. Story, characters, code and Blender modelling by the original developer. 3D props generated with open Hunyuan3D from Codex concept art. Audio from credited open-licensed and field recordings. AI use is disclosed in the attached statement.</div>
  <div class="endquote">“The village and its people are fictional. The houses, food, festivals and words of Chaoshan are real. For every Teochew person far from home.”</div>
  <div class="page-foot"><span>Chaoshan Little Planet · Game Jam Edition</span><span>2 / 2</span></div>
</section>
"""


def ai_html(a: dict[str, Path]) -> str:
    sig_rows = "".join(
        '<div class="row">'
        f'<div><div class="name">{name}</div><div class="lbl">Team member · name</div></div>'
        f'<div><div class="sig"><img src="{img_data(a["sig_" + name])}" alt="Signature of {name}"></div>'
        '<div class="line"></div><div class="lbl">E-signature</div></div>'
        f'<div><div class="name">{SIGN_DATE}</div><div class="lbl">Date</div></div>'
        '</div>'
        for name in TEAM_MEMBERS
    )
    return f"""
<section class="page ai">
  <header class="page-head"><span class="num">AI</span><h2>AI-Use Statement</h2><span class="en">One page · e-sign before submission</span></header>

  <p class="stmt"><b>Game:</b> Chaoshan Little Planet (Game Jam Edition) &nbsp;·&nbsp; <b>Team:</b> {TEAM} &nbsp;·&nbsp; <b>Date:</b> {SIGN_DATE}<br>
  <b>Original game:</b> {ORIGINAL} &nbsp;·&nbsp; <b>Category:</b> Main competition. This statement lists every generative-AI use in the game and in this submission. We disclose it voluntarily and precisely.</p>

  <h3>Generative AI used</h3>
  <table>
    <thead><tr><th>Tool</th><th>What it was used for</th><th>What appears in the game</th></tr></thead>
    <tbody>
      <tr><td>OpenAI Codex</td><td>Concept sketches for sculpted props (the goose, stone lions, the red-headed junk and similar props).</td><td>Reference images only; not shipped as 2D art.</td></tr>
      <tr><td>Tencent Hunyuan3D<br><span style="font-weight:400;color:#8a7460">open source, run locally</span></td><td>Image-to-3D generation of those props from the concept sketches.</td><td>Base meshes, retouched and integrated into the game pipeline.</td></tr>
      <tr><td>Claude<br><span style="font-weight:400;color:#8a7460">Anthropic</span></td><td>Game Jam build changes (standalone packaging, the six-thread fate panel) and the drafting / layout of this document and the AI statement.</td><td>Theme-layer code and document text, reviewed and approved by the team.</td></tr>
    </tbody>
  </table>

  <h3>What generative AI did not do</h3>
  <ul>
    <li>The story, characters, dialogue and the closing letter are original writing by the original developer.</li>
    <li>The core game code, Blender scripts, animation and level layout were authored by the original developer; AI assistance is limited to the Game Jam layer named above.</li>
    <li>All voices, music and ambience are recorded material from the credited sources. No synthetic voice or music is used.</li>
    <li>No AI-generated asset is presented as hand-made, and no AI use is hidden.</li>
  </ul>

  <div class="callout"><b>Why we enter the main competition.</b> The core of the game — its story, characters, code and audio — is human-authored. Generative AI contributed concept art, base 3D meshes for props, and assistance on the Game Jam layer and this document. We are not entering the separate AI-Assisted Game category; we disclose these uses so the judges can weigh them accurately.</div>

  <p class="stmt" style="margin-top:3.5mm"><b>Declaration.</b> To the best of our knowledge, this is a complete list of generative-AI use in the game and in this submission. We understand that concealed AI use can lead to disqualification.</p>

  <div class="sign">
    {sig_rows}
    <p style="margin:0;font-size:7.4pt;line-height:1.5;color:#8a7460">Submit with the Game Jam package by 10 December 2026, 5:00 pm. Each team member should e-sign before sending.</p>
  </div>
  <div class="page-foot"><span>AI-Use Statement · Chaoshan Little Planet</span><span>1 / 1</span></div>
</section>
"""


def document_html(pages: list[str]) -> str:
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><title>Chaoshan Little Planet — Game Jam Submission</title>
<style>{CSS}</style></head>
<body>{''.join(pages)}</body></html>"""


def render(html: str, name: str, pdf_path: Path) -> None:
    """渲染 HTML 并输出 PDF，同时保存每页预览图。"""
    html_path = BUILD / f"{name}.html"
    html_path.write_text(html, encoding="utf-8")

    with sync_playwright() as p:
        browser = p.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page(viewport={"width": 794, "height": 1123})
        page.goto(html_path.as_uri(), wait_until="load")
        page.wait_for_timeout(800)
        page.pdf(path=str(pdf_path), format="A4", print_background=True,
                 margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
                 prefer_css_page_size=True)
        # 预览每页
        pages = page.locator(".page")
        for i in range(pages.count()):
            pages.nth(i).screenshot(path=str(BUILD / f"{name}_p{i+1}.png"))
        browser.close()


def main() -> None:
    a = make_assets()
    submission = document_html([cover_html(a), page_two_html(a), page_three_html(a)])
    ai = document_html([ai_html(a)])

    render(submission, "submission", OUT / "Chaoshan_Little_Planet_GameJam_Submission.pdf")
    render(ai, "ai_statement", OUT / "AI_Use_Statement.pdf")

    # 合并版：一次发送一个文件
    combined = document_html([cover_html(a), page_two_html(a), page_three_html(a), ai_html(a)])
    render(combined, "combined", OUT / "Chaoshan_Little_Planet_GameJam_Complete.pdf")

    print("built:")
    for f in ["Chaoshan_Little_Planet_GameJam_Submission.pdf", "AI_Use_Statement.pdf",
              "Chaoshan_Little_Planet_GameJam_Complete.pdf"]:
        p = OUT / f
        print(" ", p.name, p.stat().st_size, "bytes")


if __name__ == "__main__":
    main()
