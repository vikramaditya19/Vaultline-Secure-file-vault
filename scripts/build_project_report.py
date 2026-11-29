"""Builds the end-semester project report as DOCX and PDF.

Needs Windows with Microsoft Word, plus the Pillow and pywin32 packages.

    python scripts/build_project_report.py

The verification figures below are a record of one run. Update RESULTS after
running the test suites again.
"""
import math
from datetime import date
from pathlib import Path

import win32com.client
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output" / "docx"
FIG = ROOT / "output" / "figures"
PDF = ROOT / "output" / "pdf" / "Vaultline_EndSem_Report.pdf"
DOCX = OUT / "Vaultline_EndSem_Report.docx"

RESULTS = {
    "date": date(2026, 11, 30),
    "frontend_tests": "58 passed in 12 files",
    "backend_tests": "15 passed",
    "build": "passed, 168 modules",
    "audit": "0 vulnerabilities",
    "pip": "no broken requirements",
}

INK = "292725"
CORAL = "D7836C"
SAGE = "8F9276"
IVORY = "FAF6F0"
PALE = "EFE7DE"
GREY = "68635F"
LINE = "#6A655F"


# ---------------------------------------------------------------- diagrams

def font(size, bold=False):
    paths = [r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
             r"C:\Windows\Fonts\calibrib.ttf" if bold else r"C:\Windows\Fonts\calibri.ttf"]
    for path in paths:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


F = font(28)
FB = font(30, True)
FS = font(23)
FSB = font(23, True)
FT = font(38, True)


def canvas(title, subtitle=""):
    image = Image.new("RGB", (1800, 1080), "#" + IVORY)
    d = ImageDraw.Draw(image)
    d.rectangle((0, 0, 1800, 18), fill="#" + CORAL)
    d.text((70, 52), title, fill="#" + INK, font=FT)
    if subtitle:
        d.text((72, 105), subtitle, fill="#" + GREY, font=FS)
    d.line((70, 145, 1730, 145), fill="#D8CEC3", width=3)
    return image, d


def save(image, name):
    path = FIG / f"{name}.png"
    image.save(path, dpi=(180, 180))
    return path


def centered(d, cx, cy, text, f=FSB, fill="#" + INK):
    left, top, right, bottom = d.textbbox((0, 0), text, font=f)
    d.text((cx - (right - left) / 2 - left, cy - (bottom - top) / 2 - top), text, font=f, fill=fill)


def box(d, xy, text, outline=INK, fill="#FFFFFF"):
    d.rounded_rectangle(xy, radius=20, fill=fill, outline="#" + outline, width=3)
    x1, y1, x2, y2 = xy
    lines = text.split("\n")
    step = 34
    y = (y1 + y2) / 2 - step * (len(lines) - 1) / 2
    for line in lines:
        centered(d, (x1 + x2) / 2, y, line)
        y += step


def segment(d, p1, p2, dashed):
    if not dashed:
        d.line((*p1, *p2), fill=LINE, width=4)
        return
    length = math.dist(p1, p2)
    position = 0
    while position < length:
        a = position / length
        b = min(position + 14, length) / length
        d.line((p1[0] + (p2[0] - p1[0]) * a, p1[1] + (p2[1] - p1[1]) * a,
                p1[0] + (p2[0] - p1[0]) * b, p1[1] + (p2[1] - p1[1]) * b), fill=LINE, width=4)
        position += 26


def label(d, cx, cy, text):
    left, top, right, bottom = d.textbbox((0, 0), text, font=FS)
    w, h = right - left, bottom - top
    d.rectangle((cx - w / 2 - 8, cy - h / 2 - 6, cx + w / 2 + 8, cy + h / 2 + 6), fill="#" + IVORY)
    centered(d, cx, cy, text, FS, "#514D49")


def route(d, points, text="", at=None, dashed=False, head="arrow"):
    """A connector through the given points, so lines can go around boxes."""
    for p1, p2 in zip(points, points[1:]):
        segment(d, p1, p2, dashed)
    (x1, y1), (x2, y2) = points[-2], points[-1]
    angle = math.atan2(y2 - y1, x2 - x1)
    wings = [(x2 - 20 * math.cos(angle + s), y2 - 20 * math.sin(angle + s)) for s in (-0.5, 0.5)]
    if head == "arrow":
        for wing in wings:
            d.line((x2, y2, *wing), fill=LINE, width=4)
    elif head == "triangle":
        d.polygon([(x2, y2), *wings], fill="#" + IVORY, outline=LINE)
    if text:
        if at is None:
            middle = len(points) // 2
            (a, b), (c, e) = points[middle - 1], points[middle]
            at = ((a + c) / 2, (b + e) / 2 - 22)
        label(d, *at, text)


def actor(d, cx, top, name):
    d.ellipse((cx - 25, top, cx + 25, top + 50), outline="#" + INK, width=4)
    for line in ((cx, top + 50, cx, top + 150), (cx - 55, top + 90, cx + 55, top + 90),
                 (cx, top + 150, cx - 48, top + 220), (cx, top + 150, cx + 48, top + 220)):
        d.line(line, fill="#" + INK, width=4)
    centered(d, cx, top + 250, name)


def use_case():
    image, d = canvas("UML Use Case Diagram", "Actors and externally visible capabilities")
    d.rounded_rectangle((370, 215, 1430, 1040), radius=35, outline="#" + SAGE, width=5)
    centered(d, 900, 250, "Vaultline", FB)

    def oval(cx, cy, text):
        d.ellipse((cx - 145, cy - 48, cx + 145, cy + 48), fill="#FFFFFF", outline="#" + CORAL, width=3)
        centered(d, cx, cy, text)

    owner_cases = [(340, "Encrypt and upload"), (480, "Share a file"), (620, "Revoke access"), (760, "Delete a file")]
    user_cases = [(340, "Register / sign in"), (480, "Open shared file"), (620, "Change password"), (760, "View activity")]
    for y, text in owner_cases:
        oval(580, y, text)
        route(d, [(185, 530), (435, y)], head="none")
    for y, text in user_cases:
        oval(1230, y, text)
        route(d, [(1615, 530), (1375, y)], head="none")
    oval(905, 480, "Check fingerprint")
    oval(905, 620, "Re-encrypt file")
    route(d, [(725, 480), (760, 480)], dashed=True)
    route(d, [(760, 620), (725, 620)], dashed=True)
    centered(d, 905, 408, "<<include>>", FS)
    centered(d, 905, 692, "<<extend>>", FS)
    oval(580, 940, "Run guided demo")
    actor(d, 130, 420, "Vault owner")
    actor(d, 1670, 420, "Registered user")
    actor(d, 130, 800, "Visitor")
    route(d, [(185, 900), (435, 940)], head="none")
    # Generalisation: an owner is a registered user.
    route(d, [(130, 405), (130, 180), (1670, 180), (1670, 405)], head="triangle")
    return save(image, "01_use_case")


def component():
    image, d = canvas("UML Component Diagram", "Runtime modules and dependency direction")
    items = [((90, 260, 430, 440), "React UI\nPages and components", CORAL),
             ((540, 260, 880, 440), "Contexts and hooks\nSession in memory", INK),
             ((990, 260, 1290, 440), "Crypto layer\nWeb Crypto API", SAGE),
             ((1400, 260, 1710, 440), "Service layer\nAxios, key pins", INK),
             ((1400, 680, 1710, 860), "FastAPI routers\nAuth, Files,\nSharing, Activity", CORAL),
             ((990, 680, 1290, 860), "Security\nArgon2, JWT,\nrate limit, access", INK),
             ((540, 680, 880, 860), "SQLAlchemy ORM\nUser, File, Share,\nActivityEvent", SAGE),
             ((90, 680, 430, 860), "Persistence\nSQLite / PostgreSQL\nand disk", INK)]
    for xy, text, colour in items:
        box(d, xy, text, colour)
    route(d, [(430, 350), (540, 350)], "uses")
    route(d, [(880, 350), (990, 350)], "calls")
    route(d, [(710, 260), (710, 200), (1555, 200), (1555, 260)], "calls", at=(1130, 200))
    route(d, [(1555, 440), (1555, 680)], "HTTPS /api", at=(1555, 560))
    route(d, [(1400, 770), (1290, 770)], "checks")
    route(d, [(1555, 860), (1555, 940), (710, 940), (710, 860)], "queries", at=(1130, 940))
    route(d, [(540, 770), (430, 770)], "persists")
    return save(image, "02_component")


def class_box(d, x, y, w, h, name, attrs, ops, accent):
    d.rounded_rectangle((x, y, x + w, y + h), radius=18, fill="#FFFFFF", outline="#" + accent, width=4)
    d.rectangle((x, y, x + w, y + 58), fill="#" + accent)
    centered(d, x + w / 2, y + 29, name, FB, "#FFFFFF")
    yy = y + 74
    for attr in attrs:
        d.text((x + 18, yy), attr, font=FS, fill="#" + INK)
        yy += 32
    d.line((x, y + h - 80, x + w, y + h - 80), fill="#D8CEC3", width=2)
    yy = y + h - 66
    for op in ops:
        d.text((x + 18, yy), op, font=FS, fill="#" + INK)
        yy += 30


def class_diagram():
    image, d = canvas("UML Class Diagram", "Persistent entities and core client classes")
    class_box(d, 70, 240, 430, 360, "User",
              ["+ id: UUID", "+ email: String {unique}", "- hashedAuthProof: String", "+ salt: Base64",
               "+ publicKey: SPKI", "- wrappedPrivateKey: Text"], ["+ register()", "+ changePassword()"], CORAL)
    class_box(d, 685, 240, 430, 360, "File",
              ["+ id: UUID", "+ ownerId: UUID", "+ ciphertextPath: String", "- encryptedMetadata: Text",
               "- wrappedKey: Text", "+ sizeBytes: Integer"], ["+ download()  + delete()", "+ rotateKey()"], SAGE)
    class_box(d, 1300, 240, 430, 360, "Share",
              ["+ fileId: UUID {PK}", "+ recipientId: UUID {PK}", "- wrappedKeyForRecipient", "+ sharedAt: DateTime"],
              ["+ grant()", "+ revoke()"], CORAL)
    class_box(d, 70, 700, 430, 330, "ActivityEvent",
              ["+ id: Integer", "+ userId: UUID", "+ action: String", "+ fileId: UUID [0..1]", "+ createdAt: DateTime"],
              ["+ record()"], SAGE)
    class_box(d, 685, 700, 430, 300, "AuthContext",
              ["- token: JWT", "- privateKey: CryptoKey", "- publicKey: CryptoKey"],
              ["+ login()  + logout()", "+ changePassword()"], INK)
    class_box(d, 1300, 700, 430, 300, "CryptoService",
              ["AES-GCM 256", "RSA-OAEP 3072", "PBKDF2 and HKDF"], ["+ encrypt()  + wrap()", "+ reencrypt()"], INK)
    route(d, [(500, 420), (685, 420)], "1 owns 0..*")
    route(d, [(1115, 420), (1300, 420)], "1 has 0..*")
    route(d, [(1515, 240), (1515, 185), (285, 185), (285, 240)], "0..* recipient", at=(900, 185))
    route(d, [(285, 600), (285, 700)], "1 sees 0..*", at=(285, 650))
    route(d, [(1115, 850), (1300, 850)], "uses")
    return save(image, "03_class")


def sequence(name, title, actors, steps):
    image, d = canvas(title, "UML sequence diagram")
    xs = [170 + i * (1460 // (len(actors) - 1)) for i in range(len(actors))]
    for x, who in zip(xs, actors):
        box(d, (x - 130, 180, x + 130, 260), who, CORAL)
        d.line((x, 260, x, 1050), fill="#B9AEA4", width=3)
    y = 325
    spacing = min(82, 700 // max(len(steps) - 1, 1))
    for src, dst, text, kind in steps:
        if src == dst:
            x = xs[src]
            route(d, [(x, y - 18), (x + 70, y - 18), (x + 70, y + 14), (x, y + 14)])
            width = d.textlength(text, font=FS)
            label(d, x + 92 + width / 2, y - 2, text)
        else:
            route(d, [(xs[src], y), (xs[dst], y)], text, dashed=(kind == "return"))
        y += spacing
    return save(image, name)


def activity_shapes(d, nodes):
    for kind, xy, text in nodes:
        x1, y1, x2, y2 = xy
        if kind == "start":
            d.ellipse(xy, fill="#" + INK)
        elif kind == "end":
            d.ellipse(xy, outline="#" + INK, width=5)
            d.ellipse((x1 + 9, y1 + 9, x2 - 9, y2 - 9), fill="#" + CORAL)
        elif kind == "decision":
            cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
            d.polygon([(cx, y1), (x2, cy), (cx, y2), (x1, cy)], fill="#" + PALE, outline="#" + INK)
            centered(d, cx, cy, text)
        else:
            box(d, xy, text, CORAL)


def file_activity():
    image, d = canvas("UML Activity: Upload", "Encrypt in the browser, then store")
    activity_shapes(d, [
        ("start", (878, 175, 922, 219), ""),
        ("action", (690, 255, 1110, 325), "Select file (up to 100 MB)"),
        ("action", (690, 365, 1110, 435), "Generate AES-256 file key"),
        ("action", (690, 475, 1110, 545), "Encrypt content and metadata"),
        ("action", (690, 585, 1110, 655), "Wrap key with own public key"),
        ("action", (690, 695, 1110, 765), "Upload ciphertext and envelope"),
        ("decision", (800, 810, 1000, 920), "Stored?"),
        ("action", (1220, 830, 1640, 900), "Remove partial data, show error"),
        ("end", (876, 990, 924, 1038), ""),
    ])
    for a, b in ((219, 255), (325, 365), (435, 475), (545, 585), (655, 695), (765, 810)):
        route(d, [(900, a), (900, b)])
    route(d, [(900, 920), (900, 990)], "yes", at=(940, 955))
    route(d, [(1000, 865), (1220, 865)], "no")
    route(d, [(1430, 900), (1430, 1014), (924, 1014)])
    return save(image, "07_file_activity")


def login_activity():
    image, d = canvas("UML Activity: Sign In", "Salt retrieval, proof check and unlock")
    activity_shapes(d, [
        ("start", (448, 165, 492, 209), ""),
        ("action", (250, 240, 690, 310), "Submit email and password"),
        ("decision", (360, 345, 580, 455), "Found?"),
        ("action", (250, 490, 690, 560), "Return the stored salt"),
        ("action", (250, 595, 690, 665), "Derive proof and wrap key"),
        ("decision", (360, 700, 580, 810), "Valid?"),
        ("action", (250, 845, 690, 915), "Issue token, unlock private key"),
        ("end", (446, 970, 494, 1018), ""),
        ("action", (950, 365, 1370, 435), "Show account error"),
        ("action", (950, 720, 1370, 790), "401, log the failed attempt"),
    ])
    for a, b in ((209, 240), (310, 345), (560, 595), (665, 700), (915, 970)):
        route(d, [(470, a), (470, b)])
    route(d, [(470, 455), (470, 490)], "yes", at=(515, 472))
    route(d, [(470, 810), (470, 845)], "yes", at=(515, 827))
    route(d, [(580, 400), (950, 400)], "no")
    route(d, [(580, 755), (950, 755)], "no")
    route(d, [(1370, 400), (1520, 400), (1520, 994), (494, 994)])
    route(d, [(1370, 755), (1520, 755)], head="none")
    return save(image, "08_login_activity")


def state_machine():
    image, d = canvas("UML State Machine", "A file from selection to deletion")
    for x, y, text in [(260, 300, "Local plaintext"), (800, 300, "Encrypted locally"), (1400, 300, "Owned"),
                       (1400, 720, "Shared"), (260, 720, "Deleted")]:
        box(d, (x - 165, y - 55, x + 165, y + 55), text, CORAL if text in ("Owned", "Shared") else SAGE)
    d.ellipse((30, 282, 66, 318), fill="#" + INK)
    route(d, [(66, 300), (95, 300)])
    route(d, [(425, 300), (635, 300)], "encrypt")
    route(d, [(965, 300), (1235, 300)], "upload")
    route(d, [(1330, 355), (1330, 665)], "share", at=(1330, 510))
    route(d, [(1480, 665), (1480, 355)], "revoke last", at=(1480, 510))
    route(d, [(1565, 700), (1680, 700), (1680, 750), (1565, 750)])
    label(d, 1600, 830, "revoke one, re-encrypt")
    route(d, [(1235, 330), (1120, 330), (1120, 500), (260, 500), (260, 665)], "owner deletes", at=(690, 500))
    route(d, [(1235, 720), (425, 720)], "owner deletes")
    route(d, [(260, 775), (260, 880)])
    d.ellipse((236, 880, 284, 928), outline="#" + INK, width=5)
    d.ellipse((246, 890, 274, 918), fill="#" + CORAL)
    return save(image, "09_state_machine")


def deployment():
    image, d = canvas("UML Deployment Diagram", "Development setup and production substitutions")
    box(d, (80, 220, 620, 880), "Browser\n\nReact 18\nWeb Crypto API\nKeys in memory\nKey pins in localStorage", CORAL)
    box(d, (800, 220, 1280, 880), "API host\n\nFastAPI and Uvicorn\nArgon2id and JWT\nRate limiter\nSQLAlchemy", SAGE)
    box(d, (1440, 220, 1730, 510), "Database\nSQLite (demo)\nPostgreSQL (prod)", CORAL)
    box(d, (1440, 620, 1730, 880), "Ciphertext store\nLocal disk (demo)\nObject store (prod)", CORAL)
    route(d, [(620, 550), (800, 550)], "HTTP(S)")
    route(d, [(1280, 365), (1440, 365)], "SQL")
    route(d, [(1280, 750), (1440, 750)], "bytes")
    return save(image, "10_deployment")


def er_diagram():
    image, d = canvas("Entity Relationship Diagram", "Relational model")
    entities = [
        (60, "USERS", ["PK  id", "UQ  email", "hashed_auth_proof", "salt", "public_key",
                       "wrapped_private_key", "created_at", "updated_at"], CORAL),
        (505, "FILES", ["PK  id", "FK  owner_id", "ciphertext_path", "encrypted_metadata", "wrapped_key",
                        "size_bytes", "created_at", "updated_at"], SAGE),
        (950, "SHARES", ["PK FK  file_id", "PK FK  recipient_id", "wrapped_key_for_", "recipient", "shared_at"], CORAL),
        (1395, "ACTIVITY_EVENTS", ["PK  id", "FK  user_id", "actor_email", "action", "file_id (no FK)",
                                   "target_email", "created_at"], SAGE),
    ]
    for x, name, attrs, colour in entities:
        d.rounded_rectangle((x, 260, x + 350, 820), radius=20, fill="#FFFFFF", outline="#" + colour, width=4)
        d.rectangle((x, 260, x + 350, 330), fill="#" + colour)
        centered(d, x + 175, 295, name, FB, "#FFFFFF")
        y = 355
        for attr in attrs:
            d.text((x + 22, y), attr, font=FS, fill="#" + INK)
            y += 48
    route(d, [(410, 540), (505, 540)], "1 : N")
    route(d, [(855, 540), (950, 540)], "1 : N")
    route(d, [(235, 260), (235, 195), (1125, 195), (1125, 260)], "1 receives N", at=(680, 195))
    route(d, [(235, 820), (235, 920), (1570, 920), (1570, 820)], "1 sees N", at=(900, 920))
    return save(image, "11_er")


def build_diagrams():
    registration = sequence("04_registration_sequence", "UML Sequence: Registration",
                            ["User", "React", "Web Crypto", "FastAPI", "Database"],
                            [(0, 1, "email and password", "call"), (1, 2, "salt, derive, RSA pair", "call"),
                             (2, 1, "proof, encrypted key", "return"), (1, 3, "POST /auth/register", "call"),
                             (3, 4, "Argon2id hash, save", "call"), (4, 3, "user row", "return"),
                             (3, 1, "token", "return")])
    login = sequence("05_login_sequence", "UML Sequence: Sign In",
                     ["User", "React", "FastAPI", "Database", "Web Crypto"],
                     [(0, 1, "email and password", "call"), (1, 2, "POST /auth/fetch-salt", "call"),
                      (2, 3, "find user", "call"), (2, 1, "stored salt", "return"),
                      (1, 4, "derive proof and wrap key", "call"), (1, 2, "POST /auth/login", "call"),
                      (2, 3, "verify, log sign-in", "call"), (2, 1, "token, encrypted key", "return"),
                      (1, 4, "unlock private key", "call")])
    sharing = sequence("06_sharing_sequence", "UML Sequence: Sharing",
                       ["Owner", "Browser", "FastAPI", "Database", "Recipient"],
                       [(0, 1, "enter email", "call"), (1, 2, "look up public key", "call"),
                        (2, 1, "public key", "return"), (1, 0, "show fingerprint", "return"),
                        (0, 1, "confirm", "call"), (1, 1, "wrap file key", "call"),
                        (1, 2, "POST /sharing/share", "call"), (2, 3, "save share", "call"),
                        (4, 2, "download", "call"), (2, 4, "ciphertext, envelope", "return")])
    rotation = sequence("12_rotation_sequence", "UML Sequence: Revoke and Re-encrypt",
                        ["Owner", "Browser", "FastAPI", "Database", "Disk"],
                        [(0, 1, "revoke recipient", "call"), (1, 2, "remaining keys", "call"),
                         (2, 1, "public keys", "return"), (1, 1, "check pins", "call"),
                         (1, 2, "download file", "call"), (1, 1, "re-encrypt, wrap", "call"),
                         (1, 2, "POST rotate", "call"), (2, 4, "write new ciphertext", "call"),
                         (2, 3, "swap keys, drop share", "call"), (2, 4, "delete old ciphertext", "call")])
    return {
        "use_case": use_case(), "component": component(), "class": class_diagram(),
        "registration": registration, "login": login, "sharing": sharing, "rotation": rotation,
        "upload": file_activity(), "signin": login_activity(), "state": state_machine(),
        "deployment": deployment(), "er": er_diagram(),
    }


# ---------------------------------------------------------------- document

# Word object model constants. Built-in style numbers work in any display language.
NORMAL, HEADING_1, HEADING_2, TITLE, LIST_BULLET = -1, -2, -3, -63, -49
LEFT, CENTER, RIGHT = 0, 1, 2


def inches(value):
    return value * 72


def colour(hex_value):
    """Word stores colours as blue-green-red integers."""
    red, green, blue = (int(hex_value[i:i + 2], 16) for i in (0, 2, 4))
    return red + (green << 8) + (blue << 16)


class Report:
    def __init__(self, word):
        self.doc = word.Documents.Add()
        self.figures = 0
        self.new_page = False
        setup = self.doc.PageSetup
        setup.PageWidth, setup.PageHeight = inches(8.5), inches(11)
        setup.TopMargin, setup.BottomMargin = inches(0.7), inches(0.65)
        setup.LeftMargin = setup.RightMargin = inches(0.75)

        normal = self.doc.Styles(NORMAL)
        normal.Font.Name, normal.Font.Size, normal.Font.Color = "Aptos", 10.2, colour(INK)
        normal.ParagraphFormat.SpaceBefore = 0
        normal.ParagraphFormat.SpaceAfter = 6
        normal.ParagraphFormat.LineSpacingRule = 5  # multiple
        normal.ParagraphFormat.LineSpacing = 13.4
        for style_id, size in [(TITLE, 31), (HEADING_1, 20), (HEADING_2, 14)]:
            style = self.doc.Styles(style_id)
            style.Font.Name, style.Font.Size, style.Font.Bold = "Georgia", size, True
            style.Font.Color = colour(INK)
            style.ParagraphFormat.SpaceBefore = 12
            style.ParagraphFormat.SpaceAfter = 7

        section = self.doc.Sections(1)
        header = section.Headers(1).Range
        header.Text = "VAULTLINE  /  END-SEMESTER PROJECT REPORT"
        header.ParagraphFormat.Alignment = RIGHT
        header.Font.Bold, header.Font.Size, header.Font.Color = True, 8, colour(SAGE)
        footer = section.Footers(1).Range
        footer.Text = "Ishjaap Singh  \u2022  1024030327     |     "
        footer.ParagraphFormat.Alignment = CENTER
        end = section.Footers(1).Range
        end.MoveEnd(1, -1)
        end.Collapse(0)
        self.doc.Fields.Add(end, 33)  # page number

    def p(self, text, style=NORMAL):
        """Fill the empty last paragraph, then open the next one."""
        paragraph = self.doc.Paragraphs.Last.Range
        paragraph.Style = style
        paragraph.ParagraphFormat.Reset()
        paragraph.Font.Reset()
        paragraph.InsertBefore(text)
        if self.new_page:
            paragraph.ParagraphFormat.PageBreakBefore = True
            self.new_page = False
        paragraph.InsertParagraphAfter()
        return self.doc.Paragraphs(self.doc.Paragraphs.Count - 1).Range

    def h1(self, text):
        self.p(text, HEADING_1)

    def h2(self, text):
        self.p(text, HEADING_2)

    def bullets(self, items):
        for item in items:
            self.p(item, LIST_BULLET).ParagraphFormat.SpaceAfter = 2

    def steps(self, items):
        """Numbered by hand so every list starts at 1."""
        for number, item in enumerate(items, 1):
            fmt = self.p(f"{number}.\t{item}").ParagraphFormat
            fmt.TabStops.ClearAll()
            fmt.LeftIndent, fmt.FirstLineIndent = inches(0.45), inches(-0.3)
            fmt.TabStops.Add(inches(0.45))
            fmt.SpaceAfter = 2

    def table(self, headers, rows, widths):
        data = [headers, *rows]
        blob = "".join("\t".join(str(value) for value in row) + "\r" for row in data)
        last = self.doc.Paragraphs.Last.Range
        last.Style = NORMAL
        last.ParagraphFormat.Reset()
        last.Font.Reset()
        start = last.Start
        self.doc.Range(start, start).InsertBefore(blob)
        area = self.doc.Range(start, self.doc.Content.End - 1)
        table = area.ConvertToTable(Separator=1, NumRows=len(data), NumColumns=len(headers))
        table.Borders.Enable = True
        table.Borders.OutsideColor = table.Borders.InsideColor = colour("D8CEC3")
        table.Range.Font.Size = 8.5
        table.Range.ParagraphFormat.SpaceAfter = 1
        table.Range.ParagraphFormat.SpaceBefore = 1
        table.Rows.AllowBreakAcrossPages = False
        table.Rows.Alignment = CENTER
        for index, width in enumerate(widths, 1):
            table.Columns(index).Width = inches(width)
        head = table.Rows(1)
        head.HeadingFormat = True  # repeat on the next page
        head.Shading.BackgroundPatternColor = colour(INK)
        head.Range.Font.Color = colour("FFFFFF")
        head.Range.Font.Bold = True
        head.Range.Font.Size = 9
        for index in range(3, len(data) + 1, 2):
            table.Rows(index).Shading.BackgroundPatternColor = colour(IVORY)
        if self.new_page:
            head.Range.ParagraphFormat.PageBreakBefore = True
            self.new_page = False
        self.p("")

    def figure(self, path, caption):
        self.figures += 1
        text = f"Figure {self.figures}. {caption}"
        holder = self.p("")
        holder.ParagraphFormat.Alignment = CENTER
        holder.ParagraphFormat.KeepWithNext = True
        holder.ParagraphFormat.LineSpacingRule = 0  # single, so the picture is not stretched
        anchor = self.doc.Range(holder.Start, holder.Start)
        picture = self.doc.InlineShapes.AddPicture(str(path), False, True, anchor)
        picture.Width, picture.Height = inches(6.6), inches(6.6 * 1080 / 1800)
        picture.AlternativeText = text
        note = self.p(text)
        note.ParagraphFormat.Alignment = CENTER
        note.Font.Italic, note.Font.Size, note.Font.Color = True, 8.5, colour(GREY)

    def code(self, text):
        paragraph = self.p(text.replace("\n", "\v"))
        paragraph.ParagraphFormat.LeftIndent = inches(0.25)
        paragraph.Font.Name, paragraph.Font.Size = "Consolas", 8.5

    def page(self):
        self.new_page = True


def build_document(word, figures):
    r = Report(word)
    report_date = RESULTS["date"].strftime("%d %B %Y")

    # Cover
    def centred(text, style=NORMAL, size=None, tint=None, space_before=0, serif=False):
        paragraph = r.p(text, style)
        paragraph.ParagraphFormat.Alignment = CENTER
        paragraph.ParagraphFormat.SpaceBefore = space_before
        if serif:
            paragraph.Font.Name = "Georgia"
        if size:
            paragraph.Font.Size = size
        if tint:
            paragraph.Font.Color = colour(tint)

    centred("VAULTLINE", size=18, tint=CORAL, space_before=72, serif=True)
    centred("Vaultline Secure File Vault", TITLE)
    centred("End-Semester Software Engineering Project Report", size=16, tint=SAGE, serif=True)
    centred("Encrypted file storage with browser-side keys and envelope sharing")
    centred("", space_before=60)
    r.table(["PROJECT", "DETAIL"], [
        ["Lead contributor", "Ishjaap Singh (1024030327)"],
        ["Team", "Vikramaditya (1024030315); Sukhansh Mittal (1024030318)"],
        ["Technology", "React 18, Web Crypto API, FastAPI, SQLAlchemy"],
        ["Report date", report_date],
        ["Stage", "End-semester submission"],
    ], [1.8, 4.6])
    r.page()

    r.h1("Executive Summary")
    r.p("Vaultline is a file vault in which plaintext and usable decryption keys stay in the user's browser. The "
        "server authenticates users, stores ciphertext, records ownership and sharing, and passes wrapped keys "
        "around. It is not given file content, filenames, MIME types, passwords, private keys or file keys. This "
        "protection assumes the server delivers unmodified application code; section 9 states the limits.")
    r.p("The mid-semester submission delivered registration, sign-in, encrypted upload and download, sharing, "
        "revocation and a guided demonstration. The end-semester iteration reviewed that code, fixed the defects it "
        "found, closed several documented gaps and tightened the backend.")
    r.table(["CHECK", f"RESULT ON {report_date.upper()}"], [
        ["Frontend lint", "passed"],
        ["Frontend unit tests", RESULTS["frontend_tests"]],
        ["Production build", RESULTS["build"]],
        ["Backend API tests", RESULTS["backend_tests"]],
        ["npm audit", RESULTS["audit"]],
        ["pip check", RESULTS["pip"]],
    ], [2.4, 4.0])
    r.h2("Contents")
    r.steps(["End-Semester Work", "Scope and Requirements", "Technology Stack", "Architecture",
             "UML and Data Diagrams", "Implementation", "Authentication and Cryptography", "API and Data Design",
             "Security and Threat Model", "Testing", "Interface and Demonstration", "Team Record",
             "Deployment", "Limitations and Roadmap", "Conclusion and Appendices"])
    r.page()

    r.h1("1 End-Semester Work")
    r.h2("1.1 Defects found and fixed")
    r.table(["DEFECT", "EFFECT", "FIX"], [
        ["Upload fetched the owner's public key from the server",
         "A dishonest server could substitute its key and read new uploads",
         "Public key is derived from the private key in the browser"],
        ["Sign-out waited for the server", "Keys stayed in memory if the call failed", "Keys are always dropped"],
        ["Timestamps sent without a time zone", "Upload times shifted by the local offset", "Stored and sent as UTC"],
        ["Sharing downloaded the whole file", "Wasted bandwidth and memory", "Reads only the key envelope"],
        ["Retry reloaded the page", "Signed the user out", "Retries the request only"],
        ["Upload read fully into server memory", "Large requests used memory before rejection",
         "Early length check and chunked copy to disk"],
        ["Outdated npm packages", "Known vulnerabilities", "Updated"],
    ], [2.1, 2.2, 2.1])
    r.h2("1.2 Capabilities added")
    r.table(["CAPABILITY", "WHAT IT DOES", "GAP IT ADDRESSES"], [
        ["Key fingerprints and pinning", "Shows the recipient key fingerprint and blocks on change",
         "Public-key substitution"],
        ["Re-encryption on revoke", "New file key for everyone who keeps access", "Old keys staying useful"],
        ["Password change", "Re-encrypts only the private key", "Missing from mid-semester build"],
        ["Activity log", "Sign-ins, failed attempts, file and sharing events", "No audit trail"],
        ["Idle lock", "Drops keys after 15 minutes without input", "Unattended sessions"],
        ["Rate limiting", "Limits sign-in routes per address and account", "Password guessing"],
        ["Token retirement", "Password change ends earlier tokens", "Tokens outliving credentials"],
        ["Continuous integration", "Runs both suites on push and pull request", "Manual checks only"],
    ], [1.7, 2.8, 1.9])
    r.h2("1.3 Maintenance")
    r.bullets(["Removed unused mock services, database scripts, a legacy schema module and old changelog tooling.",
               "Trimmed backend modules and moved file access rules into one module.",
               "Replaced passlib with argon2-cffi; existing password hashes still verify.",
               "Rewrote the README and documentation."])
    r.page()

    r.h1("2 Scope and Requirements")
    r.h2("2.1 Problem")
    r.p("Ordinary cloud storage can read what it stores. Vaultline explores keeping encryption in the browser while "
        "the server still provides identity, storage, authorization and sharing.")
    r.h2("2.2 Functional requirements")
    r.table(["ID", "REQUIREMENT", "WHERE"], [
        ["FR-01", "Register with browser-generated key material", "POST /api/auth/register"],
        ["FR-02", "Sign in repeatedly using the stored salt", "fetch-salt, login"],
        ["FR-03", "Encrypt content and metadata locally", "src/crypto/fileCrypto.js"],
        ["FR-04", "Upload only ciphertext and wrapped keys", "POST /api/files/upload"],
        ["FR-05", "List, download, decrypt and delete files", "file routes"],
        ["FR-06", "Share by recipient public-key envelope", "POST /api/sharing/share"],
        ["FR-07", "Revoke access", "DELETE /api/sharing/revoke"],
        ["FR-08", "Guided demonstration in the website", "/demo"],
        ["FR-09", "Verify a recipient key before sharing", "ShareDialog, keyPins.js"],
        ["FR-10", "Revoke and re-encrypt", "POST /api/files/{id}/rotate"],
        ["FR-11", "Change password without re-encrypting files", "POST /api/auth/change-password"],
        ["FR-12", "Show account activity", "GET /api/activity"],
        ["FR-13", "Lock after inactivity", "src/utils/idleTimer.js"],
        ["FR-14", "Limit repeated sign-in attempts", "app/rate_limit.py"],
    ], [0.7, 3.2, 2.5])
    r.h2("2.3 Quality requirements")
    r.table(["ATTRIBUTE", "DESIGN RESPONSE"], [
        ["Confidentiality", "AES-256-GCM in the browser; no plaintext on the server"],
        ["Integrity", "GCM authentication tag rejects modified data"],
        ["Authentication", "PBKDF2 and HKDF in the browser, Argon2id on the server, signed tokens"],
        ["Portability", "SQLite by default, PostgreSQL by configuration"],
        ["Maintainability", "Separate interface, session, crypto, service, route and model layers"],
        ["Verifiability", "Automated tests in both layers, run in CI"],
    ], [1.6, 4.8])

    r.h1("3 Technology Stack")
    r.table(["LAYER", "TECHNOLOGY", "ROLE"], [
        ["Interface", "React 18, React Router 7, CSS", "Pages, components and navigation"],
        ["Build and quality", "Vite 8, Vitest 5, ESLint 10", "Development, bundling, tests, lint"],
        ["Transport", "Axios", "Tokens, multipart and binary requests"],
        ["Cryptography", "Web Crypto API", "PBKDF2, HKDF, AES-GCM, RSA-OAEP, randomness"],
        ["API", "FastAPI, Uvicorn", "Routing, validation, OpenAPI"],
        ["Persistence", "SQLAlchemy 2, Alembic", "Models and migrations"],
        ["Database", "SQLite or PostgreSQL", "Accounts, files, shares, activity"],
        ["Server security", "argon2-cffi, python-jose", "Proof hashing and tokens"],
    ], [1.4, 2.2, 2.8])
    r.page()

    r.h1("4 Architecture")
    r.p("The browser is the only place that handles plaintext, the password, the wrap key, the unlocked private key "
        "and file keys. The API receives a login proof, public key, encrypted private key, ciphertext, encrypted "
        "metadata and wrapped file keys.")
    r.figure(figures["component"], "Components and dependency direction.")
    r.table(["LAYER", "MODULES", "RULE"], [
        ["Interface", "pages, components", "Reaches keys only through src/crypto"],
        ["Session", "context, hooks", "Keys held in memory"],
        ["Cryptography", "src/crypto", "All plaintext handling"],
        ["Services", "services, api", "HTTP and recipient key pins"],
        ["Routes", "app/routers", "Authenticate, authorize, validate"],
        ["Storage", "models.py, storage.py", "Rows and ciphertext files"],
    ], [1.4, 2.0, 3.0])
    r.page()

    r.h1("5 UML and Data Diagrams")
    r.figure(figures["use_case"], "Use cases for owners, registered users and visitors.")
    r.figure(figures["class"], "Persistent entities and core client classes.")
    r.page()
    r.figure(figures["registration"], "Registration.")
    r.figure(figures["login"], "Sign-in using the stored salt.")
    r.page()
    r.figure(figures["sharing"], "Sharing with a fingerprint check.")
    r.figure(figures["rotation"], "Revocation with re-encryption.")
    r.page()
    r.figure(figures["upload"], "Upload activity.")
    r.figure(figures["signin"], "Sign-in activity.")
    r.page()
    r.figure(figures["state"], "File lifecycle states.")
    r.figure(figures["deployment"], "Deployment.")
    r.page()
    r.figure(figures["er"], "Entity relationships.")

    r.h1("6 Implementation")
    r.h2("6.1 Frontend")
    r.p("App.jsx defines public, authentication and protected routes. AuthContext holds the user, token and keys, "
        "and ends the session on sign-out, inactivity or a rejected token. useFiles coordinates encryption and "
        "file requests. The share window shows the recipient fingerprint and runs revocation.")
    r.h2("6.2 Backend")
    r.p("FastAPI mounts authentication, file, sharing and activity routers under /api. Access rules for files live "
        "in one module. Ciphertext is written to disk in chunks and referenced from the database.")
    r.h2("6.3 Fault handling")
    r.bullets(["Oversized requests are refused from their declared length; accepted uploads are checked while copied.",
               "A failed database write removes the new ciphertext file.",
               "Re-encryption writes the new file first and removes the old one only after the database commit.",
               "A re-encryption request that does not match the current share list returns 409 and changes nothing.",
               "Owner-only actions return 403; reading a file without access returns 404.",
               "Production startup refuses a default or short signing key."])

    r.page()
    r.h1("7 Authentication and Cryptography")
    r.h2("7.1 Registration")
    r.steps(["Generate a random 16-byte salt in the browser.",
             "Run PBKDF2-HMAC-SHA-256 for 600,000 iterations.",
             "Use HKDF-SHA-256 with two labels to derive an auth proof and a wrap key.",
             "Generate a 3072-bit RSA-OAEP key pair.",
             "Encrypt the private key with AES-GCM under the wrap key.",
             "Send the email, proof, salt, public key and encrypted private key.",
             "The server stores an Argon2id hash of the proof and the salt unchanged."])
    r.h2("7.2 Keys and envelopes")
    r.table(["ITEM", "ALGORITHM", "MADE IN"], [
        ["File key", "AES-GCM, 256-bit, one per file", "Browser"],
        ["Content and metadata IVs", "Random 96-bit, one each", "Browser"],
        ["User key pair", "RSA-OAEP 3072, SHA-256", "Browser"],
        ["Owner and recipient envelopes", "RSA-wrapped file key", "Browser"],
        ["Private key at rest", "AES-GCM under the wrap key", "Browser"],
        ["Unlocked private key", "Non-extractable CryptoKey", "Browser memory"],
        ["Key fingerprint", "First 128 bits of SHA-256 of the public key", "Browser"],
    ], [2.2, 2.9, 1.3])
    r.h2("7.3 Password change")
    r.p("The old password decrypts the private key, which is encrypted again under a key from the new password and a "
        "new salt. The RSA pair is unchanged, so files and shares are untouched. Each token carries a fingerprint "
        "of the stored credential, so earlier tokens stop working.")
    r.h2("7.4 Incident from mid-semester: repeat login")
    r.p("The server replaced the browser's salt with one of its own, so later sign-ins derived a different proof and "
        "wrap key. The fix stores the salt exactly as sent and returns it before derivation. A regression test "
        "covers it.")

    r.h1("8 API and Data Design")
    r.table(["METHOD", "ENDPOINT", "ACCESS", "PURPOSE"], [
        ["POST", "/api/auth/register", "Public", "Create account"],
        ["POST", "/api/auth/fetch-salt", "Public", "Get the stored salt"],
        ["POST", "/api/auth/login", "Public", "Verify proof, issue token"],
        ["POST", "/api/auth/change-password", "User", "Replace the credential"],
        ["POST", "/api/auth/logout", "User", "Acknowledge sign-out"],
        ["GET", "/api/auth/me", "User", "Current user"],
        ["POST", "/api/auth/lookup-public-key", "User", "Recipient key"],
        ["POST", "/api/files/upload", "User", "Store ciphertext"],
        ["GET", "/api/files", "User", "Owned and shared files"],
        ["GET", "/api/files/{id}", "Reader", "Encrypted details"],
        ["GET", "/api/files/{id}/download", "Reader", "Ciphertext and envelope"],
        ["POST", "/api/files/{id}/rotate", "Owner", "Re-encrypt, optionally revoke"],
        ["DELETE", "/api/files/{id}", "Owner", "Delete file and shares"],
        ["POST", "/api/sharing/share", "Owner", "Add a recipient envelope"],
        ["GET", "/api/sharing/file/{id}", "Owner", "List recipients"],
        ["DELETE", "/api/sharing/revoke", "Owner", "Remove access"],
        ["GET", "/api/sharing/shared-with-me", "User", "Files received"],
        ["GET", "/api/activity", "User", "Activity feed"],
    ], [0.8, 2.6, 0.8, 2.2])
    r.p("A user owns files; each file has share rows keyed by file and recipient, which prevents duplicates. "
        "Deleting a file removes its shares. Activity events keep the file ID without a foreign key so history "
        "outlives the file.")

    r.h1("9 Security and Threat Model")
    r.table(["THREAT (STRIDE)", "CONTROL", "REMAINING RISK"], [
        ["Spoofing", "Argon2id, signed tokens, rate limits", "A stolen token works until expiry or password change"],
        ["Tampering", "AES-GCM authentication", "The server can delete or replace files"],
        ["Repudiation", "Activity log", "The server controls the log"],
        ["Information disclosure", "Browser encryption, fingerprints and pins",
         "Sizes, timing and sharing relationships are visible"],
        ["Denial of service", "Upload limit, sign-in rate limits", "No quotas; limits are per process"],
        ["Elevation of privilege", "Ownership and share checks", "Relies on an honest server"],
    ], [1.5, 2.3, 2.6])
    r.h2("9.1 What is not protected")
    r.bullets(["A server that delivers altered JavaScript can capture passwords and keys.",
               "Files are not signed, so someone with a user's public key could create a file that decrypts for them.",
               "Ciphertext is not bound to a file ID.",
               "The first share to a person trusts the server unless fingerprints are compared.",
               "Revocation cannot remove a file that was already saved.",
               "A password change keeps the same RSA pair.",
               "Account existence can be discovered through registration and lookup.",
               "A forgotten password cannot be recovered."])

    r.page()
    r.h1("10 Testing")
    r.p(f"Both suites were run on {report_date}. The application was also checked in a browser with two "
        "accounts: registration, upload, fingerprint check, sharing, download by the recipient, password change, "
        "revocation with re-encryption and the activity page.")
    r.table(["GATE", "COMMAND", "RESULT"], [
        ["Lint, tests and build", "npm run verify", "passed"],
        ["Frontend tests", "vitest run", RESULTS["frontend_tests"]],
        ["Backend tests", "pytest tests -q", RESULTS["backend_tests"]],
        ["Node packages", "npm audit", RESULTS["audit"]],
        ["Python packages", "pip check", RESULTS["pip"]],
    ], [2.0, 2.2, 2.2])
    r.table(["AREA", "BEHAVIOUR PROTECTED"], [
        ["Key derivation", "Repeatable proof; private key recovery; local public key; non-extractable key"],
        ["Sign-in", "Stored salt, mixed-case email, wrong proof, rate limit"],
        ["Sessions", "Expired token locks; password change retires tokens; idle lock"],
        ["Files", "Upload, download, delete, UTC times, size limits"],
        ["Sharing", "Grant, owner-only actions, revoke, fingerprint pins"],
        ["Re-encryption", "Remaining readers decrypt; old key fails; incomplete requests rejected"],
        ["Activity", "Events visible only to the people involved"],
        ["Compatibility", "Multipart uploads; password hashes from the previous library"],
        ["Utilities", "Random salts and IVs, encoding, formatting, input validation"],
    ], [1.6, 4.8])
    r.p("Not covered: automated browser tests, PostgreSQL and load testing.")

    r.h1("11 Interface and Demonstration")
    r.p("The interface uses an ivory and charcoal palette with coral actions and sage accents. The /demo route runs "
        "the cryptography in the browser with sample data and needs no backend.")
    r.table(["DEMO CHAPTER", "SHOWS"], [
        ["Key Derivation", "Password split into proof and wrap key"],
        ["Telemetry Encrypt", "AES-GCM encryption and RSA wrapping"],
        ["Storage and Journey", "What reaches the server"],
        ["Zero-Copy Share", "A new envelope without copying the file"],
        ["Tamper Sandbox", "Modified ciphertext being rejected"],
        ["Formal Audit", "Parameters and threat summary"],
    ], [2.0, 4.4])

    r.page()
    r.h1("12 Team Record")
    r.h2("12.1 Contributions recorded at mid-semester")
    r.table(["CONTRIBUTOR", "ROLL NUMBER", "CONTRIBUTION"], [
        ["Ishjaap Singh", "1024030327",
         "Integration, repeat-login repair, authentication, upload repair, interface redesign, demo, tests, documents"],
        ["Vikramaditya", "1024030315",
         "React components, browser cryptography, encrypted metadata, envelope workflow, mock services"],
        ["Sukhansh Mittal", "1024030318", "FastAPI and SQLAlchemy foundation, Alembic, database and dependency work"],
    ], [1.5, 1.2, 3.7])
    r.p("Section 1 lists the end-semester changes. The repository history and journals folder hold the detailed record.")
    r.h2("12.2 Engineering decisions")
    r.bullets(["SQLite is the default so the project runs without database setup.",
               "Keys are never persisted, so a refresh requires signing in again.",
               "One ciphertext with several small envelopes keeps sharing cheap.",
               "Re-encryption is optional because it re-uploads the file.",
               "Rate limiting stays in process memory to avoid another service."])

    r.h1("13 Deployment")
    r.code("Terminal 1\ncd backend-integration\npython -m uvicorn app.main:app --port 8000 --reload\n\n"
           "Terminal 2\nnpm install\nnpm run dev")
    r.table(["VARIABLE", "DEFAULT", "PRODUCTION"], [
        ["ENVIRONMENT", "development", "production"],
        ["SECRET_KEY", "development value", "unique, 32+ characters"],
        ["DATABASE_URL", "SQLite file", "PostgreSQL"],
        ["UPLOAD_DIR", "backend-integration/uploads", "durable storage"],
        ["MAX_FILE_SIZE", "100 MB", "match the proxy"],
        ["CORS_ORIGINS", "localhost", "deployed frontend"],
        ["AUTH_RATE_LIMIT", "10 per minute", "tune"],
    ], [1.9, 2.3, 2.2])

    r.h1("14 Limitations and Roadmap")
    r.table(["LIMITATION", "NEXT STEP"], [
        ["Whole files held in browser memory", "Chunked authenticated encryption"],
        ["No file signatures", "Per-user signing keys; bind ciphertext to file ID"],
        ["Pins stored per browser", "Signed key directory or transparency log"],
        ["Sign-out does not revoke the token", "Short-lived tokens with refresh rotation"],
        ["Rate limits per process", "Shared store"],
        ["Local ciphertext storage", "Object storage with backups and quotas"],
        ["No browser tests", "Automated end-to-end tests"],
    ], [3.0, 3.4])

    r.h1("15 Conclusion")
    r.p("The end-semester build keeps plaintext in the browser through registration, storage, sharing, revocation and "
        "password change. It is suitable for demonstration and academic assessment. Public deployment would need the "
        "items above and an independent security review.")
    r.h2("Appendix A: Evidence")
    r.table(["CLAIM", "WHERE TO LOOK"], [
        ["Architecture", "docs/ARCHITECTURE.md"],
        ["Threat model and limits", "docs/SECURITY.md"],
        ["API contracts", "docs/API_REFERENCE.md"],
        ["Test coverage", "docs/TESTING.md"],
        ["Demonstration script", "docs/DEMO_GUIDE.md"],
        ["Configuration", "docs/DEPLOYMENT.md"],
        ["Change history", "CHANGELOG.md and git log"],
        ["Journals", "journals/"],
        ["Browser cryptography", "src/crypto/"],
        ["Authorization", "backend-integration/app/routers/"],
        ["Tests", "src/**/*.test.js; backend-integration/tests/test_api.py"],
    ], [2.2, 4.2])
    r.h2("Appendix B: Glossary")
    r.table(["TERM", "MEANING"], [
        ["AES-GCM", "Symmetric encryption that also detects modification"],
        ["File key", "The per-file data encryption key"],
        ["Envelope encryption", "Encrypting data with one key and wrapping that key for each reader"],
        ["HKDF", "Derives separate keys from one secret"],
        ["PBKDF2", "Slow password-based key derivation"],
        ["RSA-OAEP", "Public-key encryption used to wrap file keys"],
        ["JWT", "Signed access token"],
        ["Pin", "A remembered key fingerprint"],
    ], [1.8, 4.6])
    r.h2("Appendix C: References")
    r.bullets(["NIST SP 800-38D, Galois/Counter Mode.", "NIST SP 800-132, password-based key derivation.",
               "RFC 5869, HKDF.", "RFC 7519, JSON Web Token.", "RFC 9106, Argon2.",
               "W3C Web Cryptography API."])

    closing = r.doc.Paragraphs.Last.Range
    closing.Style = NORMAL
    properties = r.doc.BuiltInDocumentProperties
    properties("Title").Value = "Vaultline Secure File Vault: End-Semester Report"
    properties("Author").Value = "Ishjaap Singh (1024030327) and the Vaultline team"
    properties("Keywords").Value = "Vaultline, encrypted file vault, UML, AES-GCM, RSA-OAEP, FastAPI, React"
    return r.doc


def main():
    for folder in (OUT, FIG, PDF.parent):
        folder.mkdir(parents=True, exist_ok=True)
    figures = build_diagrams()
    word = win32com.client.DispatchEx("Word.Application")
    try:
        word.Visible = False
        word.DisplayAlerts = 0
        document = build_document(word, figures)
        document.SaveAs2(str(DOCX), 16)
        document.ExportAsFixedFormat(str(PDF), 17)
        print(f"{DOCX}\n{PDF}")
        document.Close(False)
    finally:
        word.Quit(False)


if __name__ == "__main__":
    main()
