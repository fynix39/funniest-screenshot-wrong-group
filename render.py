#!/usr/bin/env python3
"""Render a WhatsApp-style phone screenshot (576x1024) with PIL.

Build-time generator for the funniest-screenshot entry. The shipped
entry.png is produced by this script; the entry program (main.ts) only
copies that PNG to /output/entry.png, so grading never needs PIL.

Scenes:
  main  - wrong-group text + "We saw them." + "You left the group"
  alt_a - plain work chat, no punchline (control)
  alt_b - autocorrect "mating / MEETING" fail
  alt_c - dad sends birthday money to the wrong child

Deterministic: fixed layout, fixed fonts, no timestamps in the PNG.
Run twice and the bytes are identical.
"""

import sys
from PIL import Image, ImageDraw, ImageFont

W, H = 576, 1024

FONT = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"

# WhatsApp light-theme palette.
GREEN_DARK = (7, 94, 84)        # status bar
GREEN = (0, 128, 105)           # header
CHAT_BG = (236, 229, 221)       # chat background
BUBBLE_OUT = (217, 253, 211)    # own messages
BUBBLE_IN = (255, 255, 255)     # others' messages
INK = (17, 27, 33)              # message text
MUTED = (102, 120, 129)         # timestamps, subtitles
PILL_BG = (226, 232, 236)       # date / system pills
PILL_INK = (84, 101, 111)
NOTICE_BG = (254, 243, 199)     # encryption notice
NOTICE_INK = (59, 74, 84)
SENDER_RED = (216, 27, 96)      # group sender name colour
TICK_BLUE = (83, 189, 235)      # read ticks
INPUT_BG = (240, 242, 245)
MIC_GREEN = (0, 168, 132)


def font(size, bold=False):
    return ImageFont.truetype(FONT_BOLD if bold else FONT, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns a list of lines."""
    words, lines, cur = text.split(" "), [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def rounded(draw, box, radius, fill):
    draw.rounded_rectangle(box, radius=radius, fill=fill)


def draw_status_bar(draw):
    draw.rectangle([0, 0, W, 44], fill=GREEN_DARK)
    draw.text((28, 9), "21:47", font=font(28, bold=True), fill="white")
    # Signal bars.
    x0 = 428
    for i, h in enumerate((8, 13, 18, 23)):
        draw.rectangle([x0 + i * 9, 34 - h, x0 + i * 9 + 6, 34], fill="white")
    # Wi-Fi: three arcs.
    cx, cy = 492, 30
    for r in (8, 14, 20):
        draw.arc([cx - r, cy - r, cx + r, cy + r], start=225, end=315,
                 fill="white", width=3)
    draw.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill="white")
    # Battery: 6% left, red fill.
    draw.rounded_rectangle([518, 12, 552, 32], radius=4, outline="white",
                           width=2)
    draw.rectangle([553, 18, 556, 26], fill="white")
    draw.rectangle([521, 15, 524, 29], fill=(255, 70, 70))


def draw_header(draw, title, subtitle):
    draw.rectangle([0, 44, W, 44 + 92], fill=GREEN)
    # Back chevron (points left).
    draw.line([40, 78, 26, 90], fill="white", width=4)
    draw.line([26, 90, 40, 102], fill="white", width=4)
    # Group avatar: grey circle, two-person silhouette.
    draw.ellipse([52, 66, 104, 118], fill=(207, 216, 220))
    draw.ellipse([68, 78, 88, 98], fill=(144, 164, 174))          # head 1
    draw.ellipse([84, 84, 96, 96], fill=(120, 144, 156))          # head 2
    draw.pieslice([64, 96, 92, 122], 180, 360, fill=(144, 164, 174))
    draw.pieslice([82, 100, 104, 122], 180, 360, fill=(120, 144, 156))
    draw.text((116, 64), title, font=font(30, bold=True), fill="white")
    draw.text((116, 98), subtitle, font=font(22), fill=(205, 225, 220))
    # Video camera icon.
    draw.rounded_rectangle([452, 78, 482, 102], radius=4, outline="white",
                           width=3)
    draw.polygon([(484, 84), (484, 96), (496, 90)], fill="white")
    # Phone icon.
    draw.rounded_rectangle([508, 74, 528, 106], radius=6, outline="white",
                           width=3)
    draw.line([516, 80, 520, 80], fill="white", width=3)
    # Three-dot menu.
    for cy in (78, 90, 102):
        draw.ellipse([548, cy - 3, 554, cy + 3], fill="white")


def draw_pill(draw, y, text, fnt, bg, ink, pad_x=18, h=44):
    tw = draw.textlength(text, font=fnt)
    x0 = (W - tw) / 2 - pad_x
    x1 = (W + tw) / 2 + pad_x
    draw.rounded_rectangle([x0, y, x1, y + h], radius=h // 2, fill=bg)
    draw.text(((W - tw) / 2, y + (h - fnt.size) / 2 - 2), text,
              font=fnt, fill=ink)
    return y + h


def draw_notice(draw, y, lines):
    fnt = font(20)
    lh = 27
    box_h = 16 + lh * len(lines) + 14
    draw.rounded_rectangle([36, y, W - 36, y + box_h], radius=12,
                           fill=NOTICE_BG)
    # Tiny lock: shackle arc + body.
    draw.arc([52, y + 18, 68, y + 34], 180, 360, fill=NOTICE_INK, width=2)
    draw.rounded_rectangle([51, y + 28, 69, y + 44], radius=3, fill=NOTICE_INK)
    for i, line in enumerate(lines):
        draw.text((78, y + 12 + i * lh), line, font=fnt, fill=NOTICE_INK)
    return y + box_h


def bubble_height(draw, text, fnt, max_text_w, sender=None):
    lines = wrap(draw, text, fnt, max_text_w)
    h = 14 + len(lines) * 38 + 28  # top pad + lines + time row
    if sender:
        h += 30
    return h, lines


def draw_bubble(draw, y, text, own, time, sender=None, sender_color=None):
    fnt = font(29)
    max_text_w = 400
    h, lines = bubble_height(draw, text, fnt, max_text_w, sender)
    if own:
        x0, x1 = W - 28 - max_text_w - 44, W - 28
        fill = BUBBLE_OUT
    else:
        x0, x1 = 28, 28 + max_text_w + 44
        fill = BUBBLE_IN
    # Tail.
    if own:
        draw.polygon([(x1 - 8, y + 4), (x1 + 12, y + 4), (x1 - 8, y + 24)],
                     fill=fill)
    else:
        draw.polygon([(x0 + 8, y + 4), (x0 - 12, y + 4), (x0 + 8, y + 24)],
                     fill=fill)
    draw.rounded_rectangle([x0, y, x1, y + h], radius=14, fill=fill)
    tx = x0 + 22
    ty = y + 10
    if sender:
        draw.text((tx, ty), sender, font=font(24, bold=True),
                  fill=sender_color or SENDER_RED)
        ty += 30
    for line in lines:
        draw.text((tx, ty), line, font=fnt, fill=INK)
        ty += 38
    # Time + (for own) double blue ticks, right-aligned at the bottom.
    meta = draw.textlength(time, font=font(20))
    mx = x1 - 18 - meta
    my = y + h - 28
    draw.text((mx, my), time, font=font(20), fill=MUTED)
    if own:
        tx2 = mx - 26
        for k in (0, 9):
            draw.line([(tx2 + k, my + 12), (tx2 + k + 5, my + 17),
                       (tx2 + k + 11, my + 6)], fill=TICK_BLUE, width=2)
    return y + h


def draw_input_bar(draw):
    y0 = H - 92
    draw.rectangle([0, y0, W, H], fill=INPUT_BG)
    # Message field.
    draw.rounded_rectangle([16, y0 + 14, 452, y0 + 78], radius=32,
                           fill="white")
    draw.text((40, y0 + 32), "Message", font=font(26), fill=(134, 150, 160))
    # Smiley in the field.
    draw.ellipse([392, y0 + 32, 420, y0 + 60], outline=(134, 150, 160),
                 width=3)
    draw.ellipse([401, y0 + 41, 405, y0 + 45], fill=(134, 150, 160))
    draw.ellipse([411, y0 + 41, 415, y0 + 45], fill=(134, 150, 160))
    draw.arc([400, y0 + 40, 414, y0 + 56], 20, 160, fill=(134, 150, 160),
             width=2)
    # Attach (+) and camera.
    draw.ellipse([462, y0 + 28, 494, y0 + 60], outline=(134, 150, 160),
                 width=3)
    draw.line([478, y0 + 36, 478, y0 + 52], fill=(134, 150, 160), width=3)
    draw.line([470, y0 + 44, 486, y0 + 44], fill=(134, 150, 160), width=3)
    # Mic button.
    draw.ellipse([506, y0 + 20, 560, y0 + 74], fill=MIC_GREEN)
    draw.rounded_rectangle([527, y0 + 30, 539, y0 + 52], radius=6,
                           fill="white")
    draw.arc([522, y0 + 40, 544, y0 + 58], 0, 180, fill="white", width=3)
    draw.line([533, y0 + 58, 533, y0 + 64], fill="white", width=3)


def render(scene):
    img = Image.new("RGB", (W, H), CHAT_BG)
    _with_alpha(img)
    draw = ImageDraw.Draw(img)
    draw_status_bar(draw)
    draw_header(draw, scene["title"], scene["subtitle"])
    y = 150
    y = draw_pill(draw, y, "Today", font(22), PILL_BG, PILL_INK) + 10
    y = draw_notice(draw, y, scene["notice"]) + 14
    for msg in scene["messages"]:
        y = draw_bubble(draw, y, msg["text"], msg["own"], msg["time"],
                        msg.get("sender"), msg.get("sender_color")) + 10
    if scene.get("system"):
        y = draw_pill(draw, y + 4, scene["system"], font(22), PILL_BG,
                      PILL_INK) + 10
    draw_input_bar(draw)
    return img


def _with_alpha(img):
    """Composite the faint dot pattern onto the chat background."""
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for yy in range(150, H, 46):
        for xx in range(12 + (yy // 46 % 2) * 23, W, 46):
            od.ellipse([xx, yy, xx + 3, yy + 3], fill=(120, 105, 80, 14))
    rgba = img.convert("RGBA")
    rgba.alpha_composite(overlay)
    img.paste(rgba.convert("RGB"), (0, 0))
    return img


SCENES = {
    "main": {
        "title": "WORK — Official",
        "subtitle": "Sarah, Mike, +45 others",
        "notice": ["Messages are end-to-end encrypted. No one",
                   "outside this chat can read them."],
        "messages": [
            {"text": "Q4 deck is in the drive",
             "own": False, "time": "21:38", "sender": "Mike",
             "sender_color": (46, 125, 190)},
            {"text": "Thanks Mike, reviewing now",
             "own": False, "time": "21:39", "sender": "Sarah · HR"},
            {"text": "babe, the pics are in your inbox",
             "own": True, "time": "21:42"},
            {"text": "wrong group. SORRY.",
             "own": True, "time": "21:42"},
            {"text": "We saw them.", "own": False, "time": "21:43",
             "sender": "Sarah · HR"},
        ],
        "system": "You left the group",
    },
    "alt_a": {
        "title": "WORK — Official",
        "subtitle": "Sarah, Mike, +45 others",
        "notice": ["Messages are end-to-end encrypted. No one",
                   "outside this chat can read them."],
        "messages": [
            {"text": "Meeting moved to 10am tomorrow",
             "own": False, "time": "21:40", "sender": "Sarah · HR"},
            {"text": "ok thanks, noted", "own": True, "time": "21:41"},
            {"text": "Please bring the Q4 slides",
             "own": False, "time": "21:41", "sender": "Sarah · HR"},
            {"text": "will do", "own": True, "time": "21:42"},
        ],
    },
    "alt_b": {
        "title": "WORK — Official",
        "subtitle": "Sarah, Mike, +45 others",
        "notice": ["Messages are end-to-end encrypted. No one",
                   "outside this chat can read them."],
        "messages": [
            {"text": "Guys, the client mating is at 9",
             "own": True, "time": "21:42"},
            {"text": "MEETING. MEETING.", "own": True, "time": "21:42"},
            {"text": "autocorrect I swear", "own": True, "time": "21:42"},
            {"text": "My office. 9:15.", "own": False, "time": "21:43",
             "sender": "Sarah · HR"},
        ],
    },
    "alt_c": {
        "title": "FAMILY",
        "subtitle": "Dad, Mum, +3 others",
        "notice": ["Messages are end-to-end encrypted. No one",
                   "outside this chat can read them."],
        "messages": [
            {"text": "Just sent you $500 for your birthday, son",
             "own": False, "time": "21:40", "sender": "Dad"},
            {"text": "thanks dad!! you are the best",
             "own": True, "time": "21:41"},
            {"text": "Wrong number. That was for your sister.",
             "own": False, "time": "21:42", "sender": "Dad"},
            {"text": "already spent it", "own": True, "time": "21:43"},
        ],
    },
}


def main():
    name = sys.argv[1] if len(sys.argv) > 1 else "main"
    out = sys.argv[2] if len(sys.argv) > 2 else "/output/entry.png"
    img = render(SCENES[name])
    img.save(out, format="PNG")
    print(f"wrote {out} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
