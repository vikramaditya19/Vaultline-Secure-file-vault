"""Draws every diagram in the project report with Pillow.

All diagrams share one width, so text prints at the same size throughout:
30 pixels here is about 8.5 point on an A4 page.
"""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

import report_theme as theme

WIDTH = 1600
INK = theme.INK
WHITE = "#FFFFFF"
# Decisions and failure paths keep their own colours in every phase.
DECIDE, DECIDE_LINE = "#FFEFC2", "#A9760B"
ALERT, ALERT_LINE = "#FBDDD8", "#A23527"
# Set for each diagram from its phase.
ACCENT, FILL, LINE = theme.PHASES[1]
SOFT = "#FAF8F6"


def _use_phase(phase):
    global ACCENT, FILL, LINE, SOFT
    ACCENT, FILL, LINE = theme.PHASES[phase]
    mixed = (int(FILL[i:i + 2], 16) for i in (1, 3, 5))
    SOFT = "#" + "".join(f"{(value + 255) // 2:02X}" for value in mixed)


def _font(size, bold=False):
    names = ("arialbd.ttf", "calibrib.ttf") if bold else ("arial.ttf", "calibri.ttf")
    for name in names:
        path = Path(r"C:\Windows\Fonts") / name
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default(size)


F = _font(29)
FB = _font(30, True)
FS = _font(25)


class Canvas:
    def __init__(self, height):
        self.image = Image.new("RGB", (WIDTH, height), WHITE)
        self.d = ImageDraw.Draw(self.image)
        self.height = height

    # ------------------------------------------------------------ text

    def text(self, cx, cy, value, font=F, fill=INK):
        """Lines of text centred on (cx, cy)."""
        lines = value.split("\n")
        step = font.size + 7
        top = cy - step * (len(lines) - 1) / 2
        for index, line in enumerate(lines):
            self.d.text((cx, top + index * step), line, font=font, fill=fill, anchor="mm")

    def left(self, x, y, value, font=F, fill=INK):
        self.d.text((x, y), value, font=font, fill=fill, anchor="lm")

    def label(self, cx, cy, value, font=FS):
        """Text on a white patch, for labels that sit on a line."""
        lines = value.split("\n")
        width = max(self.d.textlength(line, font=font) for line in lines)
        height = (font.size + 7) * len(lines)
        self.d.rectangle((cx - width / 2 - 6, cy - height / 2 - 2, cx + width / 2 + 6, cy + height / 2 + 2), fill=WHITE)
        self.text(cx, cy, value, font)

    # ------------------------------------------------------------ shapes

    def box(self, x, y, w, h, value="", fill=None, radius=14, font=F, outline=None, ink=INK):
        self.d.rounded_rectangle((x, y, x + w, y + h), radius=radius, fill=fill or SOFT, outline=outline or LINE,
                                 width=3)
        if value:
            self.text(x + w / 2, y + h / 2, value, font, ink)

    def ellipse(self, cx, cy, w, h, value="", fill=None):
        self.d.ellipse((cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), fill=fill or FILL, outline=LINE, width=3)
        self.text(cx, cy, value, FS)

    def diamond(self, cx, cy, w, h, value=""):
        points = [(cx, cy - h / 2), (cx + w / 2, cy), (cx, cy + h / 2), (cx - w / 2, cy)]
        self.d.polygon(points, fill=DECIDE, outline=DECIDE_LINE, width=3)
        self.text(cx, cy, value, FS)

    def start(self, cx, cy, r=20):
        self.d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=ACCENT)

    def end(self, cx, cy, r=24):
        self.d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=WHITE, outline=ACCENT, width=4)
        self.d.ellipse((cx - r + 10, cy - r + 10, cx + r - 10, cy + r - 10), fill=ACCENT)

    def actor(self, cx, top, name):
        d = self.d
        d.ellipse((cx - 22, top, cx + 22, top + 44), fill=FILL, outline=ACCENT, width=5)
        for line in ((cx, top + 44, cx, top + 118), (cx - 46, top + 68, cx + 46, top + 68),
                     (cx, top + 118, cx - 40, top + 176), (cx, top + 118, cx + 40, top + 176)):
            d.line(line, fill=ACCENT, width=5)
        self.text(cx, top + 206, name, FS)

    def datastore(self, x, y, w, h, tag, name):
        """A data flow diagram store: open on the right."""
        self.d.rectangle((x, y, x + w, y + h), fill=SOFT)
        self.d.rectangle((x, y, x + 66, y + h), fill=FILL)
        for line in ((x, y, x + w, y), (x, y + h, x + w, y + h), (x, y, x, y + h), (x + 66, y, x + 66, y + h)):
            self.d.line(line, fill=LINE, width=3)
        self.text(x + 33, y + h / 2, tag, FB)
        self.text(x + 66 + (w - 66) / 2, y + h / 2, name, FS)

    def process(self, cx, cy, r, number, name):
        self.d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=FILL, outline=LINE, width=3)
        self.text(cx, cy - r * 0.45, number, FB)
        self.text(cx, cy + r * 0.12, name, FS)

    def class_box(self, x, y, w, name, attributes, operations):
        """Returns the bottom edge so connectors can attach to it."""
        row = 34
        head = 56
        attrs_h = row * len(attributes) + 16
        ops_h = row * len(operations) + 16
        total = head + attrs_h + ops_h
        self.d.rectangle((x, y, x + w, y + total), fill=WHITE, outline=LINE, width=3)
        self.d.rectangle((x, y, x + w, y + head), fill=ACCENT, outline=LINE, width=3)
        self.text(x + w / 2, y + head / 2, name, FB, WHITE)
        for index, item in enumerate(attributes):
            self.left(x + 14, y + head + 25 + index * row, item, FS)
        self.d.line((x, y + head + attrs_h, x + w, y + head + attrs_h), fill=LINE, width=2)
        for index, item in enumerate(operations):
            self.left(x + 14, y + head + attrs_h + 25 + index * row, item, FS)
        return y + total

    def component(self, x, y, w, h, value, fill=None):
        self.box(x, y, w, h, "", fill=fill, radius=4)
        for offset in (18, 48):
            self.d.rectangle((x + w - 52, y + offset - 6, x + w - 16, y + offset + 12), fill=FILL, outline=LINE, width=2)
        self.text(x + w / 2 - 14, y + h / 2 + 6, value, FS)

    def node(self, x, y, w, h, title):
        """A deployment node drawn as a box with depth."""
        depth = 22
        d = self.d
        d.polygon([(x, y), (x + depth, y - depth), (x + w + depth, y - depth), (x + w, y)], fill=FILL, outline=LINE, width=3)
        d.polygon([(x + w, y), (x + w + depth, y - depth), (x + w + depth, y + h - depth), (x + w, y + h)],
                  fill=FILL, outline=LINE, width=3)
        d.rectangle((x, y, x + w, y + h), fill=WHITE, outline=LINE, width=3)
        self.text(x + w / 2, y + 34, title, FB, ACCENT)

    # ------------------------------------------------------------ connectors

    def _segment(self, a, b, dashed):
        if not dashed:
            self.d.line((*a, *b), fill=LINE, width=3)
            return
        length = math.dist(a, b)
        position = 0
        while position < length:
            s, e = position / length, min(position + 13, length) / length
            self.d.line((a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s,
                         a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e), fill=LINE, width=3)
            position += 23

    def path(self, points, text="", at=None, dashed=False, head="arrow", tail=None):
        """A connector through the given points. Heads: arrow, triangle, diamond or none."""
        for a, b in zip(points, points[1:]):
            self._segment(a, b, dashed)
        if head != "none":
            self._head(points[-2], points[-1], head)
        if tail:
            self._head(points[1], points[0], tail)
        if text:
            if at is None:
                a, b = max(zip(points, points[1:]), key=lambda pair: math.dist(*pair))
                at = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            self.label(*at, text)

    def _head(self, a, b, kind):
        angle = math.atan2(b[1] - a[1], b[0] - a[0])
        wings = [(b[0] - 19 * math.cos(angle + s), b[1] - 19 * math.sin(angle + s)) for s in (-0.45, 0.45)]
        if kind == "arrow":
            self.d.polygon([b, *wings], fill=LINE)
        elif kind == "triangle":
            self.d.polygon([b, *wings], fill=WHITE, outline=LINE, width=3)
        elif kind in ("diamond", "hollow"):
            back = (b[0] - 36 * math.cos(angle), b[1] - 36 * math.sin(angle))
            self.d.polygon([b, wings[0], back, wings[1]], fill=LINE if kind == "diamond" else WHITE, outline=LINE, width=3)


# ---------------------------------------------------------------- use cases

def _use_case_frame(c, title):
    c.d.rounded_rectangle((330, 20, 1270, c.height - 20), radius=24, outline=ACCENT, width=3)
    c.text(800, 58, title, FB, ACCENT)


def use_case_system():
    c = Canvas(1000)
    _use_case_frame(c, "Vaultline")
    left = [("Register", 150), ("Sign in", 270), ("Upload a file", 390), ("Share a file", 510),
            ("Revoke access", 630), ("Delete a file", 750)]
    right = [("Download and decrypt", 210), ("Change password", 360), ("View activity", 510),
             ("Lock vault when idle", 660), ("Run the demo", 880)]
    for name, y in left:
        c.ellipse(580, y, 380, 86, name)
        c.path([(190, 420), (390, y)], head="none")
    for name, y in right:
        c.ellipse(1020, y, 380, 86, name)
        if name != "Run the demo":
            c.path([(1410, 420), (1210, y)], head="none")
    c.actor(135, 330, "File owner")
    c.actor(1465, 330, "Registered user")
    c.actor(135, 740, "Visitor")
    c.path([(190, 830), (390, 860), (830, 880)], head="none")
    # An owner is a registered user.
    c.path([(135, 320), (135, 12), (1465, 12), (1465, 320)], head="triangle")
    return c


def use_case_sharing():
    c = Canvas(880)
    _use_case_frame(c, "Sharing and access control")
    c.ellipse(560, 190, 340, 90, "Share a file")
    c.ellipse(560, 520, 340, 90, "Revoke access")
    c.ellipse(1085, 130, 340, 90, "Look up recipient key")
    c.ellipse(1085, 290, 340, 90, "Verify key fingerprint")
    c.ellipse(1085, 430, 340, 90, "Re-encrypt the file")
    c.ellipse(560, 760, 340, 90, "Confirm changed key")
    c.ellipse(1085, 680, 340, 90, "Download shared file")
    c.path([(730, 175), (915, 135)], "«include»", at=(815, 122), dashed=True)
    c.path([(730, 205), (915, 285)], "«include»", at=(815, 272), dashed=True)
    c.path([(915, 440), (730, 510)], "«extend»", at=(815, 438), dashed=True)
    c.path([(420, 735), (352, 660), (352, 260), (445, 224)], "«extend»", at=(425, 365), dashed=True)
    c.actor(135, 290, "File owner")
    c.actor(1465, 570, "Recipient")
    for y in (190, 520):
        c.path([(190, 380), (390, y)], head="none")
    c.path([(1410, 670), (1255, 680)], head="none")
    return c


# ---------------------------------------------------------------- activity

def _flow(c, x, nodes, width=520):
    """A vertical chain of actions. Returns the centre y of each node."""
    centres = []
    previous = None
    y = 40
    for kind, text in nodes:
        height = {"start": 40, "end": 48, "action": 78, "decision": 120}[kind]
        cy = y + height / 2
        if previous is not None:
            c.path([(x, previous), (x, cy - height / 2)])
        if kind == "start":
            c.start(x, cy)
        elif kind == "end":
            c.end(x, cy)
        elif kind == "decision":
            c.diamond(x, cy, 280, height, text)
        else:
            c.box(x - width / 2, y, width, height, text, fill=FILL, radius=34, font=FS)
        centres.append(cy)
        previous = cy + height / 2
        y = previous + 44
    return centres


def activity_upload():
    c = Canvas(1260)
    ys = _flow(c, 520, [
        ("start", ""), ("action", "Choose one or more files"), ("decision", "Over 100 MB?"),
        ("action", "Generate a new AES-256 file key"), ("action", "Encrypt content and metadata"),
        ("action", "Wrap the key with own public key"), ("action", "Send ciphertext and envelope"),
        ("decision", "Stored?"), ("action", "Show the file in the list"), ("end", ""),
    ])
    c.label(555, ys[2] + 82, "no")
    c.label(555, ys[7] + 82, "yes")
    c.box(1000, ys[2] - 39, 480, 78, "Refuse the file", fill=ALERT, outline=ALERT_LINE, radius=34, font=FS)
    c.path([(660, ys[2]), (1000, ys[2])], "yes")
    c.box(1000, ys[7] - 39, 480, 78, "Remove partial data, report", fill=ALERT, outline=ALERT_LINE, radius=34, font=FS)
    c.path([(660, ys[7]), (1000, ys[7])], "no")
    c.path([(1480, ys[2]), (1540, ys[2]), (1540, ys[9]), (544, ys[9])])
    c.path([(1480, ys[7]), (1540, ys[7])], head="none")
    return c


def activity_sign_in():
    c = Canvas(1140)
    ys = _flow(c, 520, [
        ("start", ""), ("action", "Enter email and password"), ("decision", "Account found?"),
        ("action", "Server returns the stored salt"), ("action", "Derive login proof and wrap key"),
        ("decision", "Proof valid?"), ("action", "Receive token and encrypted key"),
        ("action", "Decrypt private key in the browser"), ("end", ""),
    ])
    c.label(555, ys[2] + 82, "yes")
    c.label(555, ys[5] + 82, "yes")
    c.box(1000, ys[2] - 39, 480, 78, "Report unknown account", fill=ALERT, outline=ALERT_LINE, radius=34, font=FS)
    c.path([(660, ys[2]), (1000, ys[2])], "no")
    c.box(1000, ys[5] - 39, 480, 78, "Log failure, answer 401", fill=ALERT, outline=ALERT_LINE, radius=34, font=FS)
    c.path([(660, ys[5]), (1000, ys[5])], "no")
    c.path([(1480, ys[2]), (1540, ys[2]), (1540, ys[8]), (544, ys[8])])
    c.path([(1480, ys[5]), (1540, ys[5])], head="none")
    return c


# ---------------------------------------------------------------- swimlanes

def _swimlanes(height, lanes):
    c = Canvas(height)
    width = (WIDTH - 20) / len(lanes)
    for index, name in enumerate(lanes):
        x = 10 + index * width
        c.d.rectangle((x, 10, x + width, height - 10), outline=LINE, width=3)
        c.d.rectangle((x, 10, x + width, 78), fill=ACCENT, outline=LINE, width=3)
        c.text(x + width / 2, 44, name, FB, WHITE)
    return c, [10 + width * (index + 0.5) for index in range(len(lanes))]


def swimlane_sharing():
    c, x = _swimlanes(1180, ["Owner", "Browser", "Server", "Recipient"])
    w = 350

    def act(lane, y, text):
        c.box(x[lane] - w / 2, y - 45, w, 90, text, fill=FILL, radius=36, font=FS)

    c.start(x[0], 120)
    act(0, 210, "Enter recipient\nemail")
    act(1, 210, "Request public key")
    act(2, 320, "Return public key")
    act(1, 430, "Compute fingerprint,\ncompare with pin")
    act(0, 540, "Compare fingerprint\nand confirm")
    act(1, 650, "Wrap file key for\nthe recipient")
    act(2, 760, "Check ownership,\nsave the envelope")
    act(3, 870, "Open Shared\nwith me")
    act(2, 970, "Send ciphertext\nand envelope")
    act(3, 1080, "Decrypt and save")
    c.path([(x[0], 140), (x[0], 165)])
    c.path([(x[0] + w / 2, 210), (x[1] - w / 2, 210)])
    c.path([(x[1] + w / 2, 210), (x[2], 210), (x[2], 275)])
    c.path([(x[2] - w / 2, 320), (x[1], 320), (x[1], 385)])
    c.path([(x[1] - w / 2, 430), (x[0], 430), (x[0], 495)])
    c.path([(x[0], 585), (x[0], 650), (x[1] - w / 2, 650)])
    c.path([(x[1], 695), (x[1], 760), (x[2] - w / 2, 760)])
    c.path([(x[2] + w / 2, 760), (x[3], 760), (x[3], 825)])
    c.path([(x[3], 915), (x[3], 970), (x[2] + w / 2, 970)])
    c.path([(x[2], 1015), (x[2], 1080), (x[3] - w / 2, 1080)])
    c.end(x[3] + 165, 1140)
    c.path([(x[3] + 100, 1125), (x[3] + 141, 1140)])
    return c


def swimlane_password():
    c, x = _swimlanes(1070, ["User", "Browser", "Server"])
    w = 440

    def act(lane, y, text):
        c.box(x[lane] - w / 2, y - 45, w, 90, text, fill=FILL, radius=36, font=FS)

    c.start(x[0], 120)
    act(0, 210, "Enter current and\nnew password")
    act(1, 210, "Request current salt")
    act(2, 320, "Return salt")
    act(1, 430, "Derive old key and\ndecrypt private key")
    act(1, 560, "New salt, new proof,\nencrypt private key again")
    act(2, 690, "Verify old proof")
    act(2, 820, "Replace hash, salt and key;\nold tokens stop working")
    act(1, 930, "Store the new token")
    act(0, 930, "See confirmation")
    c.path([(x[0], 140), (x[0], 165)])
    c.path([(x[0] + w / 2, 210), (x[1] - w / 2, 210)])
    c.path([(x[1] + w / 2, 210), (x[2], 210), (x[2], 275)])
    c.path([(x[2] - w / 2, 320), (x[1], 320), (x[1], 385)])
    c.path([(x[1], 475), (x[1], 515)])
    c.path([(x[1], 605), (x[1], 690), (x[2] - w / 2, 690)])
    c.path([(x[2], 735), (x[2], 775)])
    c.path([(x[2], 865), (x[2], 930), (x[1] + w / 2, 930)])
    c.path([(x[1] - w / 2, 930), (x[0] + w / 2, 930)])
    c.end(x[0], 1020)
    c.path([(x[0], 975), (x[0], 996)])
    return c


# ---------------------------------------------------------------- data flow

def dfd_context():
    c = Canvas(640)
    c.process(800, 320, 170, "0", "Vaultline\nfile vault")
    c.box(40, 260, 300, 120, "User\n(file owner)", fill=FILL, radius=4)
    c.box(1260, 260, 300, 120, "Recipient", fill=FILL, radius=4)
    c.path([(190, 260), (190, 110), (800, 110), (800, 150)], "account details, encrypted file,\nshare and revoke requests", at=(470, 100))
    c.path([(800, 490), (800, 540), (190, 540), (190, 380)], "token, file list, ciphertext,\nactivity", at=(470, 550))
    c.path([(1410, 260), (1410, 140), (920, 140), (920, 200)], "sign-in, download request", at=(1170, 130))
    c.path([(920, 440), (920, 520), (1410, 520), (1410, 380)], "ciphertext, wrapped key", at=(1170, 540))
    return c


def dfd_level1():
    c = Canvas(1100)
    c.box(30, 300, 230, 120, "User", fill=FILL, radius=4)
    c.box(30, 910, 230, 120, "Recipient", fill=FILL, radius=4)
    c.process(640, 150, 125, "1", "Manage\naccounts")
    c.process(640, 400, 120, "2", "Manage\nfiles")
    c.process(640, 665, 105, "4", "Report\nactivity")
    c.process(640, 940, 125, "3", "Share\nfiles")
    c.datastore(1120, 110, 440, 80, "D1", "Users")
    c.datastore(1120, 330, 440, 80, "D2", "File records")
    c.datastore(1120, 480, 440, 80, "D3", "Ciphertext files")
    c.datastore(1120, 650, 440, 80, "D5", "Activity events")
    c.datastore(1120, 900, 440, 80, "D4", "Shares")
    c.path([(145, 300), (145, 150), (515, 150)], "credentials", at=(330, 150))
    c.path([(260, 345), (390, 345), (390, 400), (520, 400)], "encrypted file", at=(390, 373))
    c.path([(200, 420), (200, 660), (535, 660)], "activity query", at=(360, 660))
    c.path([(95, 420), (95, 830), (545, 865)], "share request", at=(300, 843))
    c.path([(260, 975), (516, 960)], "download", at=(385, 968))
    c.path([(765, 150), (1120, 150)], "account record", tail="arrow")
    c.path([(759, 370), (1120, 370)], "file record", tail="arrow")
    c.path([(748, 450), (1120, 520)], "ciphertext", at=(870, 473), tail="arrow")
    c.path([(765, 955), (1120, 940)], "envelope", tail="arrow")
    c.path([(1120, 690), (746, 668)], "events", at=(1040, 686))
    c.path([(1120, 180), (905, 300), (905, 855), (740, 872)], "public key", at=(1010, 240))
    c.path([(1120, 400), (975, 470), (975, 885), (760, 910)], "ownership", at=(975, 790))
    c.path([(720, 490), (1120, 655)], "file events", at=(820, 531))
    return c


def dfd_level2_files():
    c = Canvas(1100)
    c.box(30, 470, 220, 120, "User", fill=FILL, radius=4)
    c.process(600, 140, 115, "2.1", "Store\nupload")
    c.process(600, 410, 115, "2.2", "List\nfiles")
    c.process(600, 680, 115, "2.3", "Serve\ndownload")
    c.process(600, 950, 115, "2.4", "Delete\nfile")
    c.datastore(1110, 110, 420, 80, "D3", "Ciphertext files")
    c.datastore(1110, 380, 420, 80, "D2", "File records")
    c.datastore(1110, 640, 420, 80, "D4", "Shares")
    c.datastore(1110, 920, 420, 80, "D5", "Activity events")
    c.path([(110, 470), (110, 140), (485, 140)], "ciphertext, envelope", at=(300, 140))
    c.path([(180, 470), (180, 410), (485, 410)], "list request", at=(335, 410))
    c.path([(180, 590), (180, 680), (485, 680)], "file ID", at=(335, 680))
    c.path([(110, 590), (110, 950), (485, 950)], "delete request", at=(300, 950))
    c.path([(715, 135), (1110, 145)], "write")
    c.path([(695, 205), (1110, 385)], "new record", at=(850, 272))
    c.path([(1110, 415), (715, 410)], "records", at=(960, 413))
    c.path([(1110, 660), (705, 455)], "shared with user", at=(990, 599))
    c.path([(1110, 175), (685, 600)], "bytes", at=(1025, 260))
    c.path([(1110, 440), (708, 645)], "owner, path", at=(815, 591))
    c.path([(1110, 690), (715, 690)], "access check", at=(930, 690))
    c.path([(715, 950), (1110, 960)], "event")
    c.path([(690, 880), (1140, 460)], "remove record", at=(805, 773))
    c.path([(660, 1050), (660, 1070), (1575, 1070), (1575, 150), (1530, 150)], "remove ciphertext", at=(1000, 1070))
    return c


def dfd_level2_sharing():
    c = Canvas(1080)
    c.box(30, 440, 220, 120, "Owner", fill=FILL, radius=4)
    c.process(600, 140, 115, "3.1", "Look up\nkey")
    c.process(600, 400, 115, "3.2", "Grant\naccess")
    c.process(600, 660, 115, "3.3", "Revoke\naccess")
    c.process(600, 920, 115, "3.4", "Replace\nfile key")
    c.datastore(1130, 100, 430, 80, "D1", "Users")
    c.datastore(1130, 360, 430, 80, "D4", "Shares")
    c.datastore(1130, 580, 430, 80, "D5", "Activity events")
    c.datastore(1130, 780, 430, 80, "D2", "File records")
    c.datastore(1130, 940, 430, 80, "D3", "Ciphertext files")
    c.path([(100, 440), (100, 140), (485, 140)], "recipient email", at=(300, 125))
    c.path([(485, 175), (140, 175), (140, 440)], "public key", at=(300, 205))
    c.path([(250, 465), (350, 465), (350, 400), (485, 400)], "envelope", at=(360, 400))
    c.path([(250, 535), (350, 535), (350, 660), (485, 660)], "revoke", at=(360, 660))
    c.path([(140, 560), (140, 920), (485, 920)], "new ciphertext,\nall envelopes", at=(300, 920))
    c.path([(1130, 135), (715, 140)], "public key")
    c.path([(715, 395), (1130, 390)], "new share")
    c.path([(710, 630), (1130, 420)], "delete share", at=(880, 545))
    c.path([(710, 690), (1130, 620)], "event", at=(1035, 636))
    c.path([(715, 905), (1130, 820)], "new envelope", at=(930, 862))
    c.path([(715, 940), (1130, 980)], "new file", at=(930, 962))
    c.path([(680, 840), (1150, 440)], "update shares", at=(840, 705))
    return c


# ---------------------------------------------------------------- classes

def class_domain():
    c = Canvas(1010)
    user_bottom = c.class_box(40, 40, 480, "User", [
        "id : UUID", "email : String {unique}", "hashedAuthProof : String", "salt : String",
        "publicKey : Text", "wrappedPrivateKey : Text", "createdAt : DateTime", "updatedAt : DateTime",
    ], ["register()", "changePassword()"])
    file_bottom = c.class_box(1080, 40, 480, "File", [
        "id : UUID", "ownerId : UUID", "ciphertextPath : String", "encryptedMetadata : Text",
        "wrappedKey : Text", "sizeBytes : Integer", "createdAt : DateTime", "updatedAt : DateTime",
    ], ["upload()", "rotateKey()", "delete()"])
    c.class_box(40, 640, 480, "ActivityEvent", [
        "id : Integer", "userId : UUID", "actorEmail : String", "action : String",
        "fileId : UUID [0..1]", "targetEmail : String [0..1]",
    ], ["record()"])
    c.class_box(1080, 640, 480, "Share", [
        "fileId : UUID {PK}", "recipientId : UUID {PK}", "wrappedKeyForRecipient : Text", "sharedAt : DateTime",
    ], ["grant()", "revoke()"])
    c.path([(520, 240), (1080, 240)], "owns   1  to  0..*", head="none", tail="diamond")
    c.path([(1320, file_bottom), (1320, 640)], "1  to  0..*", head="none", tail="diamond")
    c.path([(520, 400), (800, 400), (800, 740), (1080, 740)], "receives   1  to  0..*", at=(800, 570), head="none")
    c.path([(280, user_bottom), (280, 640)], "1  to  0..*", head="none", tail="diamond")
    return c


def class_client():
    c = Canvas(1220)
    c.class_box(560, 30, 480, "AuthContext", [
        "- user", "- token", "- privateKey : CryptoKey", "- publicKey : CryptoKey",
    ], ["+ register()", "+ login()", "+ changePassword()", "+ logout()"])
    c.class_box(30, 520, 470, "«module» passwordAuth", ["PBKDF2_ITERATIONS = 600000"],
                ["+ deriveAuthAndWrapKeys()"])
    c.class_box(30, 800, 470, "«module» keyManagement", [], [
        "+ generateUserKeyPair()", "+ wrapPrivateKey()", "+ openKeyPair()", "+ importPublicKey()"])
    c.class_box(565, 800, 470, "«module» fileCrypto", [], [
        "+ generateFileKey()", "+ encryptFile()", "+ decryptToFile()", "+ wrapFileKey()", "+ unwrapFileKey()"])
    c.class_box(1100, 800, 470, "«module» keyPins", ["stored in localStorage"], ["+ checkPin()", "+ savePin()"])
    c.class_box(565, 520, 470, "ShareDialog", ["- candidate"], ["+ handleShare()", "+ handleRevoke()"])
    c.class_box(1100, 340, 470, "«service» authService", [], [
        "+ fetchSalt()", "+ login()", "+ lookupPublicKey()"])
    c.class_box(1100, 570, 470, "«service» fileService", [], ["+ upload()", "+ download()", "+ rotate()"])
    c.path([(560, 200), (265, 200), (265, 520)], "uses", at=(265, 370), dashed=True)
    c.path([(560, 260), (520, 260), (520, 850), (500, 850)], "uses", at=(520, 440), dashed=True)
    c.path([(1040, 200), (1335, 200), (1335, 340)], "calls", at=(1220, 200), dashed=True)
    c.path([(800, 760), (800, 800)], dashed=True)
    c.path([(1035, 610), (1070, 610), (1070, 470), (1100, 470)], dashed=True)
    c.path([(1035, 640), (1100, 640)], dashed=True)
    c.path([(1035, 700), (1070, 700), (1070, 870), (1100, 870)], dashed=True)
    return c


# ---------------------------------------------------------------- sequence

def _sequence(actors, steps):
    c = Canvas(190 + 82 * len(steps))
    gap = (WIDTH - 300) / (len(actors) - 1)
    xs = [150 + index * gap for index in range(len(actors))]
    for x, name in zip(xs, actors):
        c.box(x - 130, 20, 260, 76, name, fill=ACCENT, radius=6, font=FS, ink=WHITE)
        c.path([(x, 96), (x, c.height - 20)], dashed=True, head="none")
    y = 165
    for number, (source, target, text, kind) in enumerate(steps, 1):
        text = f"{number}. {text}"
        if source == target:
            x = xs[source]
            c.path([(x, y - 14), (x + 60, y - 14), (x + 60, y + 18), (x + 3, y + 18)])
            width = c.d.textlength(text, font=FS)
            offset = x + 76 + width / 2 if x + 90 + width < WIDTH else x - 16 - width / 2
            c.label(offset, y, text)
        else:
            c.path([(xs[source], y), (xs[target], y)], dashed=kind == "return")
            middle = (xs[source] + xs[target]) / 2
            c.label(middle, y - 21, text)
        y += 82
    return c


def sequence_register():
    return _sequence(["User", "Browser (UI)", "Web Crypto", "API", "Database"], [
        (0, 1, "email, password", "call"), (1, 2, "derive keys (new salt)", "call"),
        (2, 1, "proof, wrap key", "return"), (1, 2, "make RSA pair", "call"),
        (2, 1, "key pair, locked", "return"), (1, 3, "POST /auth/register", "call"),
        (3, 4, "hash proof, insert user", "call"), (4, 3, "saved", "return"),
        (3, 1, "201 token", "return"), (1, 0, "open dashboard", "return"),
    ])


def sequence_sign_in():
    return _sequence(["User", "Browser (UI)", "Web Crypto", "API", "Database"], [
        (0, 1, "email, password", "call"), (1, 3, "POST /auth/fetch-salt", "call"),
        (3, 4, "find user", "call"), (3, 1, "salt", "return"),
        (1, 2, "derive proof, wrap key", "call"), (1, 3, "POST /auth/login", "call"),
        (3, 4, "verify, log event", "call"), (3, 1, "token, encrypted key", "return"),
        (1, 2, "decrypt private key", "call"), (1, 0, "vault unlocked", "return"),
    ])


def sequence_sharing():
    return _sequence(["Owner", "Browser (UI)", "API", "Database", "Recipient"], [
        (0, 1, "recipient email", "call"), (1, 2, "look up public key", "call"),
        (2, 1, "public key", "return"), (1, 0, "show fingerprint", "return"),
        (0, 1, "confirm share", "call"), (1, 2, "GET file details", "call"),
        (1, 1, "wrap file key", "call"), (1, 2, "POST /sharing/share", "call"),
        (2, 3, "insert share, log", "call"), (4, 2, "download", "call"),
        (2, 4, "ciphertext, envelope", "return"),
    ])


def sequence_rotation():
    return _sequence(["Owner", "Browser (UI)", "API", "Database", "Disk"], [
        (0, 1, "revoke recipient", "call"), (1, 2, "get remaining keys", "call"),
        (1, 1, "check pins", "call"), (1, 2, "download ciphertext", "call"),
        (1, 1, "decrypt, re-encrypt", "call"), (1, 2, "POST /files/{id}/rotate", "call"),
        (2, 3, "check share list", "call"), (2, 4, "write new file", "call"),
        (2, 3, "update shares", "call"), (2, 4, "delete old file", "call"),
        (2, 1, "200 file details", "return"),
    ])


# ---------------------------------------------------------------- collaboration

def _object(c, x, y, name, w=330):
    c.box(x - w / 2, y - 45, w, 90, name, fill=FILL, radius=4, font=FS)
    for index, line in enumerate(name.split("\n")):
        width = c.d.textlength(line, font=FS)
        base = y - (len(name.split("\n")) - 1) * 16 + index * 32 + 15
        c.d.line((x - width / 2, base, x + width / 2, base), fill=INK, width=2)


def _messages(c, x, y, lines):
    for index, line in enumerate(lines):
        c.left(x, y + index * 36, line, FS)


def collaboration_upload():
    c = Canvas(890)
    _object(c, 200, 120, ":User")
    _object(c, 800, 120, ":FilesPage")
    _object(c, 1400, 120, ":fileCrypto")
    _object(c, 800, 460, ":fileService")
    _object(c, 800, 740, ":FilesRouter")
    _object(c, 1400, 740, ":Database")
    _object(c, 200, 740, ":Storage")
    c.path([(365, 120), (635, 120)], head="none")
    c.path([(965, 120), (1235, 120)], head="none")
    c.path([(800, 165), (800, 415)], head="none")
    c.path([(800, 505), (800, 695)], head="none")
    c.path([(965, 740), (1235, 740)], head="none")
    c.path([(635, 740), (365, 740)], head="none")
    _messages(c, 385, 72, ["1: choose file →"])
    _messages(c, 970, 175, ["2: generateFileKey() →", "3: encryptFile() →", "4: wrapFileKey() →"])
    _messages(c, 820, 295, ["5: upload(ciphertext,", "     envelope) ↓"])
    _messages(c, 820, 585, ["6: POST /files/upload ↓"])
    _messages(c, 375, 695, ["← 7: save_upload()"])
    _messages(c, 975, 795, ["8: insert File →", "9: record event →"])
    _messages(c, 385, 170, ["← 10: refresh list"])
    return c


def collaboration_sharing():
    c = Canvas(910)
    _object(c, 200, 120, ":Owner")
    _object(c, 800, 120, ":ShareDialog")
    _object(c, 1400, 120, ":keyPins")
    _object(c, 200, 480, ":fileCrypto")
    _object(c, 800, 480, ":sharingService")
    _object(c, 1400, 480, ":authService")
    _object(c, 800, 760, ":SharingRouter")
    _object(c, 1400, 760, ":Database")
    c.path([(365, 120), (635, 120)], head="none")
    c.path([(965, 120), (1235, 120)], head="none")
    c.path([(700, 165), (260, 435)], head="none")
    c.path([(800, 165), (800, 435)], head="none")
    c.path([(900, 165), (1340, 435)], head="none")
    c.path([(800, 525), (800, 715)], head="none")
    c.path([(965, 760), (1235, 760)], head="none")
    _messages(c, 385, 55, ["1: enter email →", "6: confirm →"])
    _messages(c, 650, 40, ["3: fingerprintPublicKey()"])
    _messages(c, 1130, 270, ["2: lookupPublicKey() ↓"])
    _messages(c, 985, 55, ["4: checkPin() →", "12: savePin() →"])
    _messages(c, 140, 260, ["7: unwrapFileKey(),", "     wrapFileKey() ↓"])
    _messages(c, 385, 175, ["← 5: show fingerprint"])
    _messages(c, 820, 330, ["8: shareFile() ↓"])
    _messages(c, 820, 620, ["9: POST /sharing/share ↓"])
    _messages(c, 975, 815, ["10: insert Share →", "11: record event →"])
    return c


# ---------------------------------------------------------------- states

def state_file():
    c = Canvas(760)
    c.start(50, 140)
    c.box(130, 90, 340, 100, "Selected\n(plaintext in browser)", fill=FILL, radius=36, font=FS)
    c.box(630, 90, 340, 100, "Encrypted\n(in browser)", fill=FILL, radius=36, font=FS)
    c.box(1160, 90, 340, 100, "Stored\n(owner only)", fill=FILL, radius=36, font=FS)
    c.box(1160, 470, 340, 100, "Shared", fill=FILL, radius=36, font=FS)
    c.box(130, 470, 340, 100, "Deleted", fill=FILL, radius=36, font=FS)
    c.path([(70, 140), (130, 140)])
    c.path([(470, 140), (630, 140)], "encrypt")
    c.path([(970, 140), (1160, 140)], "upload")
    c.path([(1260, 190), (1260, 470)], "share")
    c.path([(1400, 470), (1400, 190)], "revoke last\nrecipient")
    c.path([(1500, 495), (1560, 495), (1560, 545), (1503, 545)])
    c.label(1330, 625, "share again, or revoke and re-encrypt\nwhile others keep access")
    c.path([(1160, 170), (1040, 170), (1040, 300), (300, 300), (300, 470)], "owner deletes", at=(660, 300))
    c.path([(1160, 520), (470, 520)], "owner deletes")
    c.path([(300, 570), (300, 660)])
    c.end(300, 690)
    return c


def state_session():
    c = Canvas(780)
    c.start(60, 150)
    c.box(150, 90, 340, 120, "Signed out\n(no keys)", fill=FILL, radius=36, font=FS)
    c.box(1100, 90, 380, 120, "Authenticating\n(deriving keys)", fill=FILL, radius=36, font=FS)
    c.box(1100, 520, 380, 120, "Unlocked\n(keys in memory)", fill=FILL, radius=36, font=FS)
    c.path([(80, 150), (150, 150)])
    c.path([(490, 120), (1100, 120)], "submit email and password")
    c.path([(1100, 185), (490, 185)], "wrong password or error")
    c.path([(1290, 210), (1290, 520)], "key decrypted")
    c.path([(1480, 545), (1550, 545), (1550, 615), (1483, 615)])
    c.label(1320, 690, "user input restarts the idle timer")
    c.path([(1100, 540), (420, 210)], "sign out", at=(760, 375))
    c.path([(1100, 590), (320, 590), (320, 210)], "15 minutes without input", at=(700, 590))
    c.path([(1100, 630), (220, 630), (220, 210)], "token rejected or page reloaded", at=(660, 630))
    return c


# ---------------------------------------------------------------- components

def component_system():
    c = Canvas(780)
    c.d.rectangle((20, 40, 700, 740), outline=ACCENT, width=3)
    c.text(360, 76, "Browser", FB)
    c.d.rectangle((900, 40, 1580, 740), outline=ACCENT, width=3)
    c.text(1240, 76, "Server", FB)
    c.component(80, 130, 560, 110, "React pages and components")
    c.component(80, 320, 260, 110, "Contexts\nand hooks")
    c.component(380, 320, 260, 110, "Crypto layer")
    c.component(80, 540, 560, 110, "Service layer (Axios, key pins)")
    c.component(960, 130, 560, 110, "FastAPI routers")
    c.component(960, 320, 260, 110, "Security\nutilities")
    c.component(1260, 320, 260, 110, "SQLAlchemy\nmodels")
    c.component(960, 540, 260, 110, "Ciphertext\nstorage")
    c.component(1260, 540, 260, 110, "Database")
    c.path([(210, 240), (210, 320)], dashed=True)
    c.path([(340, 375), (380, 375)], dashed=True)
    c.path([(210, 430), (210, 540)], dashed=True)
    c.path([(640, 595), (800, 595), (800, 185), (960, 185)], "HTTPS /api", at=(800, 390))
    c.path([(1090, 240), (1090, 320)], dashed=True)
    c.path([(1390, 240), (1390, 320)], dashed=True)
    c.path([(1240, 240), (1240, 540), (1220, 560)], dashed=True)
    c.path([(1390, 430), (1390, 540)], "SQL")
    return c


def component_backend():
    c = Canvas(900)
    c.component(40, 40, 1520, 100, "main.py: application, request size check, CORS, error handlers", fill=SOFT)
    for index, name in enumerate(["auth router", "files router", "sharing router", "activity router"]):
        c.component(40 + index * 390, 240, 350, 100, name, fill=FILL)
        c.path([(215 + index * 390, 140), (215 + index * 390, 240)], dashed=True)
    c.component(40, 470, 350, 100, "rate_limit")
    c.component(430, 470, 350, 100, "utils: Argon2, JWT")
    c.component(820, 470, 350, 100, "routers/access")
    c.component(1210, 470, 350, 100, "activity, storage")
    c.component(430, 700, 740, 100, "models and database (SQLAlchemy)")
    c.path([(150, 340), (150, 470)], dashed=True)
    c.path([(300, 340), (520, 470)], dashed=True)
    c.path([(610, 340), (900, 470)], dashed=True)
    c.path([(1000, 340), (990, 470)], dashed=True)
    c.path([(690, 340), (1290, 470)], dashed=True)
    c.path([(1380, 340), (1380, 470)], dashed=True)
    c.path([(605, 570), (605, 700)], dashed=True)
    c.path([(995, 570), (995, 700)], dashed=True)
    c.path([(1385, 570), (1385, 750), (1170, 750)], dashed=True)
    c.path([(40, 290), (20, 290), (20, 850), (800, 850), (800, 800)], "queries", at=(300, 850), dashed=True)
    return c


# ---------------------------------------------------------------- deployment

def deployment_local():
    c = Canvas(700)
    c.node(40, 80, 1500, 580, "«device» Developer laptop")
    c.node(100, 220, 420, 360, "«browser»")
    c.component(130, 300, 360, 110, "Vaultline web app")
    c.component(130, 440, 360, 110, "localStorage:\nkey pins")
    c.node(660, 220, 380, 150, "«process» Vite :5173")
    c.text(850, 320, "serves the app,\nproxies /api", FS)
    c.node(660, 440, 380, 160, "«process» Uvicorn :8000")
    c.text(850, 540, "FastAPI application", FS)
    c.component(1180, 270, 320, 110, "SQLite file")
    c.component(1180, 470, 320, 110, "uploads folder")
    c.path([(520, 295), (660, 295)], "HTTP", at=(590, 265))
    c.path([(850, 370), (850, 418)], "/api", at=(900, 395))
    c.path([(1062, 480), (1180, 330)], "SQL", at=(1112, 405))
    c.path([(1062, 525), (1180, 525)], "files", at=(1120, 495))
    return c


def deployment_production():
    c = Canvas(720)
    c.node(40, 250, 330, 250, "«device» Client")
    c.component(70, 340, 270, 110, "Web browser")
    c.node(520, 110, 400, 520, "«server» Web host")
    c.component(550, 210, 340, 110, "Reverse proxy\nTLS, body limit")
    c.component(550, 360, 340, 100, "Static web files")
    c.component(550, 500, 340, 100, "FastAPI workers")
    c.node(1120, 110, 420, 180, "«server» PostgreSQL")
    c.text(1330, 215, "accounts, files,\nshares, activity", FS)
    c.node(1120, 380, 420, 150, "«service» Object storage")
    c.text(1330, 480, "ciphertext", FS)
    c.node(1120, 600, 420, 100, "«service» Rate-limit store")
    c.path([(392, 380), (550, 270)], "HTTPS", at=(455, 320))
    c.path([(720, 320), (720, 360)])
    c.path([(550, 265), (535, 265), (535, 550), (550, 550)])
    c.path([(890, 525), (1120, 210)], "TLS", at=(1015, 355))
    c.path([(890, 550), (1120, 470)], "TLS", at=(1005, 510))
    c.path([(890, 580), (1120, 645)], "limits", at=(1005, 612))
    return c


DIAGRAMS = (
    use_case_system, use_case_sharing, activity_upload, activity_sign_in, swimlane_sharing, swimlane_password,
    dfd_context, dfd_level1, dfd_level2_files, dfd_level2_sharing, class_domain, class_client,
    sequence_register, sequence_sign_in, sequence_sharing, sequence_rotation, collaboration_upload,
    collaboration_sharing, state_file, state_session, component_system, component_backend, deployment_local,
    deployment_production,
)


def build(folder):
    """Draw every diagram into `folder` and return {name: (path, width, height)}."""
    folder.mkdir(parents=True, exist_ok=True)
    figures = {}
    for draw in DIAGRAMS:
        kind = draw.__name__.split("_")[0]
        _use_phase(3 if kind in ("class", "sequence", "collaboration", "state")
                   else 4 if kind in ("component", "deployment") else 2)
        canvas = draw()
        path = folder / f"{draw.__name__}.png"
        canvas.image.save(path, dpi=(255, 255))
        figures[draw.__name__] = (path, WIDTH, canvas.height)
    return figures
