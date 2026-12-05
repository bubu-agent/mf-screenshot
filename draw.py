#!/usr/bin/env python3
"""Draw a fake phone screenshot: a WhatsApp-style autocorrect disaster.

Build time only (needs Pillow). Writes entry.png (768x1024, PNG, < 1 MiB).
main.py copies the committed entry.png to the output directory.
"""
from PIL import Image, ImageDraw, ImageFont

W, H = 768, 1024
BG = (236, 229, 221)          # WhatsApp chat background
TEAL = (7, 94, 84)            # WhatsApp header
IN_BUBBLE = (255, 255, 255)
OUT_BUBBLE = (220, 248, 198)
INK = (20, 20, 20)
TIME_COL = (130, 130, 130)

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONTB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

FS = 31          # message font size
LH = 40          # message line height
PAD_X, PAD_TOP, PAD_BOT = 22, 12, 10
GAP = 10
TIME_RES = 130   # horizontal room reserved for timestamp on every line


def font(size, bold=False):
    return ImageFont.truetype(FONTB if bold else FONT, size)


def wrap(draw, text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def bubble(draw, x, y, max_w, text, outgoing, time, bold=False):
    """Draw one chat bubble; returns bottom y."""
    fnt = font(FS, bold=bold)
    tfnt = font(24)
    lines = wrap(draw, text, fnt, max_w - 2 * PAD_X - TIME_RES)
    bw = max(draw.textlength(ln, font=fnt) for ln in lines) + 2 * PAD_X + TIME_RES
    bh = PAD_TOP + len(lines) * LH + PAD_BOT
    fill = OUT_BUBBLE if outgoing else IN_BUBBLE
    bx = x + max_w - bw if outgoing else x
    draw.rounded_rectangle([bx, y, bx + bw, y + bh], radius=18, fill=fill)
    if outgoing:
        draw.polygon([(bx + bw - 4, y + 10), (bx + bw + 14, y + 2),
                      (bx + bw + 2, y + 30)], fill=fill)
    else:
        draw.polygon([(bx + 4, y + 10), (bx - 12, y + 2),
                      (bx - 2, y + 30)], fill=fill)
    ty = y + PAD_TOP
    for ln in lines:
        draw.text((bx + PAD_X, ty), ln, font=fnt, fill=INK)
        ty += LH
    tw = draw.textlength(time, font=tfnt)
    tx = bx + bw - PAD_X - tw - (34 if outgoing else 0)
    draw.text((tx, y + bh - PAD_BOT - 26), time, font=tfnt, fill=TIME_COL)
    if outgoing:
        draw.text((bx + bw - PAD_X - 30, y + bh - PAD_BOT - 27), "\u2713\u2713",
                  font=font(26, bold=True), fill=(83, 189, 235))
    return y + bh + GAP


def draw_mic(d, cx, cy):
    """Simple microphone glyph inside the green send button."""
    d.rounded_rectangle([cx - 7, cy - 14, cx + 7, cy + 4], radius=7,
                        fill=(255, 255, 255))
    d.arc([cx - 12, cy - 6, cx + 12, cy + 16], start=0, end=180,
          fill=(255, 255, 255), width=3)
    d.line([cx, cy + 15, cx, cy + 20], fill=(255, 255, 255), width=3)
    d.line([cx - 6, cy + 20, cx + 6, cy + 20], fill=(255, 255, 255), width=3)


def main():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # --- status bar ---
    d.rectangle([0, 0, W, 46], fill=(0, 0, 0))
    d.text((28, 8), "09:41", font=font(28, bold=True), fill=(255, 255, 255))
    # 5G + signal bars + battery, laid out right to left with room
    d.text((W - 208, 9), "5G", font=font(26, bold=True), fill=(255, 255, 255))
    for i, hgt in enumerate((10, 15, 20, 25)):
        bx = W - 168 + i * 9
        d.rectangle([bx, 34 - hgt, bx + 6, 34], fill=(255, 255, 255))
    d.text((W - 122, 9), "87%", font=font(26), fill=(255, 255, 255))
    d.rounded_rectangle([W - 56, 12, W - 20, 34], radius=5,
                        outline=(255, 255, 255), width=2)
    d.rectangle([W - 52, 16, W - 30, 30], fill=(255, 255, 255))
    d.rectangle([W - 17, 19, W - 14, 27], fill=(255, 255, 255))

    # --- WhatsApp header ---
    d.rectangle([0, 46, W, 146], fill=TEAL)
    d.text((26, 78), "\u2039", font=font(52, bold=True), fill=(255, 255, 255))
    d.ellipse([70, 66, 130, 126], fill=(160, 190, 200))
    d.text((88, 82), "D", font=font(34, bold=True), fill=(255, 255, 255))
    d.text((146, 68), "Dad", font=font(36, bold=True), fill=(255, 255, 255))
    d.text((146, 110), "online", font=font(26), fill=(180, 220, 210))
    d.text((W - 128, 84), "\u260f", font=font(34), fill=(255, 255, 255))
    d.text((W - 58, 82), "\u22ee", font=font(34, bold=True), fill=(255, 255, 255))

    # --- date pill ---
    pill = "TODAY"
    pw = d.textlength(pill, font=font(24, bold=True)) + 36
    d.rounded_rectangle([(W - pw) / 2, 164, (W + pw) / 2, 196], radius=16,
                        fill=(200, 215, 225))
    d.text(((W - d.textlength(pill, font=font(24, bold=True))) / 2, 170),
           pill, font=font(24, bold=True), fill=(90, 110, 120))

    # --- chat bubbles ---
    y = 206
    msgs = [
        ("Son, your mother and I are very proud of you", False, "09:12", False),
        ("Thanks Dad \u2764", True, "09:13", False),
        ("We just wish you would stop SLEEPING WITH YOUR TEACHER", False, "09:13", True),
        ("DAD. WHAT.", True, "09:14", True),
        ("Sorry. *sleeping in class. Autocorrect.", False, "09:14", False),
        ("Please never text again", True, "09:15", False),
        ("Ok. Don't tell your mother about the teacher thing.", False, "09:15", False),
    ]
    for text, out, t, bold in msgs:
        y = bubble(d, 26, y, W - 52 - 60, text, out, t, bold=bold)

    # --- input bar ---
    d.rectangle([0, H - 104, W, H - 40], fill=BG)
    d.rounded_rectangle([20, H - 94, W - 96, H - 50], radius=24, fill=(255, 255, 255))
    d.text((44, H - 86), "Message", font=font(32), fill=(150, 150, 150))
    d.text((W - 152, H - 88), "+", font=font(36, bold=True), fill=(120, 120, 120))
    d.ellipse([W - 78, H - 94, W - 22, H - 50], fill=(0, 168, 132))
    draw_mic(d, W - 50, H - 72)

    # --- home indicator ---
    d.rounded_rectangle([W // 2 - 90, H - 24, W // 2 + 90, H - 14], radius=5,
                        fill=(60, 60, 60))

    img.save("entry.png", optimize=True)
    print("wrote entry.png", img.size)


if __name__ == "__main__":
    main()
