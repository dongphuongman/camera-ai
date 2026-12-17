"""Vẽ lại logo Camera AI và mọi biểu tượng từ một bản SVG, để web, app điện thoại và app Android TV luôn giống nhau.

Chạy trên máy dev (không cần trên máy chủ):
    uv run --with cairosvg python scripts/make_icons.py
macOS cần thư viện cairo: `brew install cairo`, rồi chạy kèm DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib.

Tạo ra:
    static/icons/logo.svg, favicon-32.png, icon-192.png, icon-512.png   (favicon, logo trong app, cài PWA)
    static/icons/maskable-512.png                                       (Android: logo thu vào vùng an toàn)
    static/icons/apple-touch-icon.png                                   (iPhone: nền tràn viền, iOS tự bo góc)
    android-tv/.../mipmap-*/ic_launcher.png, drawable-xhdpi/banner.png  (app Android TV)
    docs/logo.svg                                                       (README)
"""
import re
from pathlib import Path

import cairosvg

ROOT = Path(__file__).resolve().parent.parent
ICONS = ROOT / "static" / "icons"
RES = ROOT / "android-tv" / "app" / "src" / "main" / "res"


def logo(rounded=True, scale=1.0):
    """Logo 512x512: khung quét (AI nhận diện) quanh ống kính, chấm xanh = đang hoạt động.
    rounded=False: nền vuông tràn viền (maskable / iPhone); scale < 1 thu hình vào giữa."""
    rx = 116 if rounded else 0
    t = 256 * (1 - scale)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512">
<defs>
 <linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3b82f6"/><stop offset="1" stop-color="#4338ca"/></linearGradient>
 <radialGradient id="h" cx=".25" cy="0" r=".9"><stop offset="0" stop-color="#fff" stop-opacity=".28"/><stop offset=".6" stop-color="#fff" stop-opacity="0"/></radialGradient>
 <radialGradient id="l" cx=".38" cy=".35" r=".75"><stop offset="0" stop-color="#3730a3"/><stop offset="1" stop-color="#0b1033"/></radialGradient>
</defs>
<rect width="512" height="512" rx="{rx}" fill="url(#g)"/><rect width="512" height="512" rx="{rx}" fill="url(#h)"/>
<g transform="translate({t} {t}) scale({scale})">
 <g fill="none" stroke="#fff" stroke-width="30" stroke-linecap="round" stroke-linejoin="round" opacity=".95">
  <path d="M112 186v-38a36 36 0 0 1 36-36h38"/><path d="M326 112h38a36 36 0 0 1 36 36v38"/>
  <path d="M400 326v38a36 36 0 0 1-36 36h-38"/><path d="M186 400h-38a36 36 0 0 1-36-36v-38"/>
 </g>
 <circle cx="256" cy="256" r="96" fill="#fff"/>
 <circle cx="256" cy="256" r="62" fill="url(#l)"/>
 <circle cx="256" cy="256" r="26" fill="none" stroke="#60a5fa" stroke-width="7" opacity=".9"/>
 <circle cx="232" cy="230" r="13" fill="#fff" opacity=".9"/>
 <circle cx="327" cy="185" r="15" fill="#22c55e" stroke="#fff" stroke-width="7"/>
</g>
</svg>'''


def banner():
    """Banner 640x360 trên màn hình chính Android TV: logo + tên app trên nền tối của giao diện."""
    inner = re.search(r"<svg[^>]*>(.*)</svg>", logo(), re.S).group(1)
    font = "Helvetica Neue, Helvetica, Arial, sans-serif"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 360" width="640" height="360">
<defs>
 <radialGradient id="glow" cx=".22" cy=".5" r=".6"><stop offset="0" stop-color="#2563eb" stop-opacity=".45"/><stop offset="1" stop-color="#2563eb" stop-opacity="0"/></radialGradient>
 <radialGradient id="glow2" cx="1" cy="1" r=".7"><stop offset="0" stop-color="#7c3aed" stop-opacity=".3"/><stop offset="1" stop-color="#7c3aed" stop-opacity="0"/></radialGradient>
</defs>
<rect width="640" height="360" fill="#0c0e13"/><rect width="640" height="360" fill="url(#glow)"/><rect width="640" height="360" fill="url(#glow2)"/>
<svg x="52" y="90" width="180" height="180" viewBox="0 0 512 512">{inner}</svg>
<text x="262" y="182" font-family="{font}" font-weight="700" font-size="58" fill="#ffffff" letter-spacing="-1">Camera AI</text>
<text x="264" y="226" font-family="{font}" font-weight="500" font-size="24" fill="#a5b4fc">Giám sát thông minh</text>
</svg>'''


def png(svg, path, w, h=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    cairosvg.svg2png(bytestring=svg.encode(), write_to=str(path), output_width=w, output_height=h or w)
    print("  ", path.relative_to(ROOT))


def main():
    (ICONS / "logo.svg").write_text(logo())
    (ROOT / "docs" / "logo.svg").write_text(logo())
    png(logo(), ICONS / "favicon-32.png", 32)
    png(logo(), ICONS / "icon-192.png", 192)
    png(logo(), ICONS / "icon-512.png", 512)
    png(logo(rounded=False, scale=.78), ICONS / "maskable-512.png", 512)
    png(logo(rounded=False, scale=.9), ICONS / "apple-touch-icon.png", 180)
    for d, px in {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}.items():
        png(logo(), RES / f"mipmap-{d}" / "ic_launcher.png", px)
    png(banner(), RES / "drawable-xhdpi" / "banner.png", 640, 360)


if __name__ == "__main__":
    main()
