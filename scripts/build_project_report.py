from pathlib import Path
from datetime import date
from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.shared import Inches, Pt, RGBColor
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output" / "docx"
FIG = ROOT / "output" / "figures"
OUT.mkdir(parents=True, exist_ok=True)
FIG.mkdir(parents=True, exist_ok=True)
DOCX = OUT / "Vaultline_Project_Report.docx"

INK = "292725"; CORAL = "D7836C"; SAGE = "8F9276"; IVORY = "FAF6F0"; PALE = "EFE7DE"; GREY = "68635F"; WHITE = "FFFFFF"

def font(size, bold=False):
    paths = [r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
             r"C:\Windows\Fonts\calibrib.ttf" if bold else r"C:\Windows\Fonts\calibri.ttf"]
    for p in paths:
        if Path(p).exists(): return ImageFont.truetype(p, size)
    return ImageFont.load_default()

F = font(28); FB = font(30, True); FS = font(23); FSB = font(23, True); FT = font(38, True)

def canvas(title, subtitle=""):
    im = Image.new("RGB", (1800, 1080), "#FAF6F0")
    d = ImageDraw.Draw(im)
    d.rectangle((0,0,1800,18), fill="#D7836C")
    d.text((70,52), title, fill="#292725", font=FT)
    if subtitle: d.text((72,105), subtitle, fill="#68635F", font=FS)
    d.line((70,145,1730,145), fill="#D8CEC3", width=3)
    return im,d

def box(d, xy, text, fill="#FFFFFF", outline="#292725", radius=22, f=FSB):
    if isinstance(fill, str) and len(fill) == 6 and not fill.startswith("#"):
        fill = "#" + fill
    if isinstance(outline, str) and len(outline) == 6 and not outline.startswith("#"):
        outline = "#" + outline
    d.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=3)
    x1,y1,x2,y2=xy
    lines=text.split("\n")
    total=sum(d.textbbox((0,0), t, font=f)[3] for t in lines)+8*(len(lines)-1)
    y=(y1+y2-total)/2
    for t in lines:
        b=d.textbbox((0,0),t,font=f); d.text(((x1+x2-(b[2]-b[0]))/2,y),t,fill="#292725",font=f); y+=(b[3]-b[1])+8

def arrow(d, p1, p2, label="", dashed=False):
    import math
    x1,y1=p1; x2,y2=p2
    if dashed:
        n=18
        for i in range(0,n,2):
            a=i/n; b=min((i+1)/n,1); d.line((x1+(x2-x1)*a,y1+(y2-y1)*a,x1+(x2-x1)*b,y1+(y2-y1)*b),fill="#6A655F",width=4)
    else: d.line((x1,y1,x2,y2),fill="#6A655F",width=4)
    ang=math.atan2(y2-y1,x2-x1); L=18
    for s in (-0.55,0.55): d.line((x2,y2,x2-L*math.cos(ang+s),y2-L*math.sin(ang+s)),fill="#6A655F",width=4)
    if label:
        bx=(x1+x2)//2; by=(y1+y2)//2-32
        bb=d.textbbox((0,0),label,font=FS); d.rectangle((bx-8,by-4,bx+bb[2]+8,by+bb[3]+6),fill="#FAF6F0")
        d.text((bx,by),label,fill="#514D49",font=FS)

def save(im,name):
    p=FIG/f"{name}.png"; im.save(p,dpi=(180,180)); return p

def use_case():
    im,d=canvas("UML Use Case Diagram","Actors and externally visible Vaultline capabilities")
    d.ellipse((90,260,140,310),outline="#292725",width=4); d.line((115,310,115,420),fill="#292725",width=4); d.line((60,355,170,355),fill="#292725",width=4); d.line((115,420,65,500),fill="#292725",width=4); d.line((115,420,165,500),fill="#292725",width=4); d.text((62,520),"Vault owner",font=FSB,fill="#292725")
    d.ellipse((1630,300,1680,350),outline="#292725",width=4); d.line((1655,350,1655,460),fill="#292725",width=4); d.line((1600,395,1710,395),fill="#292725",width=4); d.line((1655,460,1605,540),fill="#292725",width=4); d.line((1655,460,1705,540),fill="#292725",width=4); d.text((1584,560),"Recipient",font=FSB,fill="#292725")
    d.rounded_rectangle((300,180,1510,980),radius=35,outline="#8F9276",width=5); d.text((740,195),"Vaultline",font=FB,fill="#292725")
    cases=[(420,280,"Register / Login"),(810,280,"Manage session"),(1200,280,"Run guided demo"),(420,480,"Encrypt & upload"),(810,480,"List / download"),(1200,480,"Delete owned file"),(520,700,"Share encrypted file"),(990,700,"Revoke access"),(760,850,"Open shared file")]
    for x,y,t in cases: d.ellipse((x-150,y-55,x+150,y+55),fill="#FFFFFF",outline="#D7836C",width=3); bb=d.textbbox((0,0),t,font=FSB); d.text((x-(bb[2]-bb[0])/2,y-14),t,font=FSB,fill="#292725")
    for y in (280,480,700): arrow(d,(190,390 if y==280 else 420 if y==480 else 455),(365,y),dashed=True)
    arrow(d,(1600,420),(1360,500),dashed=True); arrow(d,(1600,455),(1125,850),dashed=True)
    arrow(d,(670,480),(790,480),"<<include>>",True); arrow(d,(1140,700),(1030,700),"owner only",True)
    return save(im,"01_use_case")

def component():
    im,d=canvas("UML Component Diagram","Runtime modules and dependency direction")
    items=[((90,230,430,410),"React UI\nPages + Components",CORAL),((520,230,860,410),"Context + Hooks\nSession orchestration",PALE),((950,230,1290,410),"Crypto Layer\nWeb Crypto API",SAGE),((1380,230,1710,410),"Service Layer\nAxios adapters",PALE),((1380,610,1710,790),"FastAPI Routers\nAuth / Files / Sharing",CORAL),((930,610,1270,790),"Security Utilities\nArgon2 + JWT",PALE),((500,610,840,790),"SQLAlchemy ORM\nUser / File / Share",SAGE),((90,610,410,790),"Persistence\nSQLite/Postgres + Disk",PALE)]
    for xy,t,c in items: box(d,xy,t,"#"+c if not c.startswith("#") else c)
    for a,b,l in [((430,320),(520,320),"uses"),((860,320),(950,320),"calls"),((1290,320),(1380,320),"payload"),((1545,410),(1545,610),"HTTPS / JSON"),((1380,700),(1270,700),"verifies"),((930,700),(840,700),"queries"),((500,700),(410,700),"persists")]: arrow(d,a,b,l)
    return save(im,"02_component")

def class_diagram():
    im,d=canvas("UML Class Diagram","Core backend entities and frontend security/session classes")
    def cls(x,y,w,h,name,attrs,ops,accent):
        d.rounded_rectangle((x,y,x+w,y+h),radius=18,fill="#FFFFFF",outline=accent,width=4)
        d.rectangle((x,y,x+w,y+58),fill=accent); bb=d.textbbox((0,0),name,font=FB); d.text((x+(w-bb[2])/2,y+12),name,font=FB,fill="#FFFFFF")
        yy=y+75
        for a in attrs: d.text((x+18,yy),a,font=FS,fill="#292725"); yy+=33
        d.line((x,y+h-95,x+w,y+h-95),fill="#D8CEC3",width=2)
        yy=y+h-80
        for o in ops: d.text((x+18,yy),o,font=FS,fill="#292725"); yy+=31
    cls(70,220,430,360,"User",["+ id: UUID","+ email: String {unique}","- hashedAuthProof: String","+ salt: Base64","+ publicKey: SPKI","- wrappedPrivateKey: Blob"],["+ authenticate()","+ lookupPublicKey()"],"#D7836C")
    cls(680,220,430,360,"EncryptedFile",["+ id: UUID","+ ownerId: UUID","+ ciphertextPath: String","- encryptedMetadata: Blob","- wrappedKey: Blob","+ sizeBytes: Integer"],["+ download()","+ delete()"],"#8F9276")
    cls(1300,220,430,330,"Share",["+ fileId: UUID {PK}","+ recipientId: UUID {PK}","- wrappedKeyForRecipient: Blob","+ sharedAt: DateTime"],["+ grant()","+ revoke()"],"#D7836C")
    cls(340,700,470,250,"AuthContext",["- token: JWT","- privateKey: CryptoKey","+ user: User"],["+ register()  + login()  + logout()"],"#292725")
    cls(1030,700,470,250,"CryptoService",["+ AES-GCM 256","+ RSA-OAEP 3072","+ PBKDF2 + HKDF"],["+ encrypt()  + wrap()  + unwrap()"],"#292725")
    arrow(d,(500,400),(680,400),"1 owns 0..*"); arrow(d,(1110,400),(1300,400),"1 has 0..*"); arrow(d,(1300,500),(500,500),"0..* recipient",True); arrow(d,(810,825),(1030,825),"uses")
    return save(im,"03_class")

def sequence(name,title,actors,steps):
    im,d=canvas(title,"UML sequence diagram — browser/server trust boundary preserved")
    xs=[150+i*(1500//(len(actors)-1)) for i in range(len(actors))]
    for x,a in zip(xs,actors): box(d,(x-125,180,x+125,260),a,"#FFFFFF",CORAL); d.line((x,260,x,1000),fill="#B9AEA4",width=3)
    y=320
    for src,dst,label,kind in steps:
        arrow(d,(xs[src],y),(xs[dst],y),label,dashed=(kind=="return")); y+=82
    return save(im,name)

def activity(name,title,nodes,edges):
    im,d=canvas(title,"UML activity diagram — control flow, decisions, and terminal states")
    pos={}
    for key,x,y,w,h,label,kind in nodes:
        pos[key]=(x,y,w,h)
        if kind=="start": d.ellipse((x,y,x+w,y+h),fill="#292725")
        elif kind=="end": d.ellipse((x,y,x+w,y+h),outline="#292725",width=5); d.ellipse((x+9,y+9,x+w-9,y+h-9),fill="#D7836C")
        elif kind=="decision":
            pts=[(x+w/2,y),(x+w,y+h/2),(x+w/2,y+h),(x,y+h/2)]; d.polygon(pts,fill="#EFE7DE",outline="#292725"); bb=d.textbbox((0,0),label,font=FSB); d.text((x+w/2-(bb[2]-bb[0])/2,y+h/2-12),label,font=FSB,fill="#292725")
        else: box(d,(x,y,x+w,y+h),label,"#FFFFFF",CORAL if kind=="action" else SAGE)
    for a,b,label in edges:
        ax,ay,aw,ah=pos[a]; bx,by,bw,bh=pos[b]; arrow(d,(ax+aw/2,ay+ah),(bx+bw/2,by),label)
    return save(im,name)

def state_diagram():
    im,d=canvas("UML State Machine","Encrypted file and share-grant lifecycle")
    states=[(250,240,"Local plaintext"),(700,240,"Encrypted locally"),(1150,240,"Owned in vault"),(1150,540,"Shared"),(700,740,"Revoked"),(250,740,"Deleted")]
    for x,y,t in states: box(d,(x-155,y-55,x+155,y+55),t,"#FFFFFF",CORAL if "Encrypted" in t or "Shared" in t else SAGE)
    arrow(d,(405,240),(545,240),"encrypt"); arrow(d,(855,240),(995,240),"upload"); arrow(d,(1150,295),(1150,485),"grant"); arrow(d,(995,560),(855,710),"revoke"); arrow(d,(545,740),(405,740),"owner delete"); arrow(d,(995,260),(405,700),"delete",True)
    d.ellipse((70,220,110,260),fill="#292725"); arrow(d,(110,240),(95,240)); d.ellipse((70,720,115,765),outline="#292725",width=5); d.ellipse((80,730,105,755),fill="#D7836C")
    return save(im,"09_state_machine")

def deployment():
    im,d=canvas("UML Deployment Diagram","Development topology and production substitution points")
    box(d,(80,220,630,880),"Client device / Browser\n\nReact 18 + Vite\nWeb Crypto API\nIn-memory private key\nAES-GCM / RSA-OAEP", "#FFFFFF", CORAL)
    box(d,(760,220,1260,880),"API host\n\nFastAPI + Uvicorn\nJWT + Argon2id\nSQLAlchemy ORM\nEncrypted upload service", "#FFFFFF", SAGE)
    box(d,(1390,220,1730,510),"Database node\nSQLite (demo)\nPostgreSQL (prod)", "#FFFFFF", CORAL)
    box(d,(1390,620,1730,880),"Ciphertext store\nLocal disk (demo)\nObject storage (prod)", "#FFFFFF", CORAL)
    arrow(d,(630,410),(760,410),"HTTPS / REST"); arrow(d,(1260,400),(1390,365),"SQL"); arrow(d,(1260,690),(1390,735),"opaque bytes")
    return save(im,"10_deployment")

def er_diagram():
    im,d=canvas("Entity Relationship Diagram","Relational persistence model and cardinalities")
    entities=[((90,230,540,800),"USERS",["PK  id","UQ  email","hashed_auth_proof","salt","public_key","wrapped_private_key","created_at","updated_at"],CORAL),((680,230,1130,800),"FILES",["PK  id","FK  owner_id","ciphertext_path","encrypted_metadata","wrapped_key","size_bytes","created_at","updated_at"],SAGE),((1270,230,1720,800),"SHARES",["PK/FK  file_id","PK/FK  recipient_id","wrapped_key_for_recipient","shared_at"],CORAL)]
    for xy,n,attrs,c in entities:
        x1,y1,x2,y2=xy; d.rounded_rectangle(xy,radius=20,fill="#FFFFFF",outline="#"+c,width=4); d.rectangle((x1,y1,x2,y1+70),fill="#"+c); d.text((x1+25,y1+18),n,font=FB,fill="#FFFFFF"); y=y1+95
        for a in attrs: d.text((x1+25,y),a,font=FS,fill="#292725"); y+=48
    arrow(d,(540,430),(680,430),"1 owns N"); arrow(d,(1130,540),(1270,540),"1 has N"); arrow(d,(1270,690),(540,690),"N received by 1",True)
    return save(im,"11_er")

DIAGRAMS=[]
DIAGRAMS.append(use_case()); DIAGRAMS.append(component()); DIAGRAMS.append(class_diagram())
DIAGRAMS.append(sequence("04_registration_sequence","UML Sequence — Registration",["User","React","Web Crypto","FastAPI","Database"],[(0,1,"email + password","call"),(1,2,"salt; PBKDF2/HKDF; RSA keypair","call"),(2,1,"proof + wrapped keys","return"),(1,3,"POST /auth/register","call"),(3,4,"Argon2 hash + persist exact salt","call"),(4,3,"user record","return"),(3,1,"JWT + wrapped private key + salt","return")]))
DIAGRAMS.append(sequence("05_login_sequence","UML Sequence — Repeat Login",["User","React","FastAPI","Database","Web Crypto"],[(0,1,"email + password","call"),(1,2,"POST /auth/fetch-salt","call"),(2,3,"lookup normalized email","call"),(3,1,"original salt","return"),(1,4,"derive same proof + wrapKey","call"),(1,2,"POST /auth/login (proof)","call"),(2,3,"Argon2 verify","call"),(2,1,"JWT + wrapped private key","return"),(1,4,"unwrap private key","call")]))
DIAGRAMS.append(sequence("06_sharing_sequence","UML Sequence — Secure Sharing",["Owner","Browser Crypto","FastAPI","Database","Recipient"],[(0,1,"unwrap DEK locally","call"),(1,2,"lookup recipient public key","call"),(2,3,"read public key","call"),(3,1,"public key","return"),(1,1,"RSA-wrap DEK for recipient","call"),(1,2,"POST /sharing/share","call"),(2,3,"persist Share grant","call"),(4,2,"download ciphertext","call"),(2,4,"same bytes + recipient envelope","return")]))
DIAGRAMS.append(activity("07_file_activity","UML Activity — Encrypted File Lifecycle",[("s",870,175,45,45,"","start"),("pick",690,260,400,75,"Select file","action"),("dek",690,380,400,75,"Generate AES-256 DEK","action"),("enc",690,500,400,75,"Encrypt content + metadata","action"),("wrap",690,620,400,75,"RSA-wrap DEK for owner","action"),("up",690,740,400,75,"Upload ciphertext + envelopes","action"),("ok",800,850,180,110,"Stored?","decision"),("end",870,1000,45,45,"","end"),("err",1180,865,390,75,"Rollback and show error","action")],[("s","pick",""),("pick","dek",""),("dek","enc",""),("enc","wrap",""),("wrap","up",""),("up","ok",""),("ok","end","yes"),("ok","err","no")]))
DIAGRAMS.append(activity("08_login_activity","UML Activity — Repeat Login and Recovery",[("s",350,175,45,45,"","start"),("email",190,275,360,75,"Submit normalized email","action"),("found",270,400,200,110,"User found?","decision"),("salt",190,560,360,75,"Return persisted salt","action"),("derive",190,690,360,75,"Re-derive authProof + wrapKey","action"),("valid",270,820,200,110,"Proof valid?","decision"),("unlock",120,970,360,75,"Issue JWT and unwrap key","action"),("reject1",720,410,350,75,"Return account error","action"),("reject2",720,835,350,75,"Return 401; keep vault locked","action"),("end",1280,600,45,45,"","end")],[("s","email",""),("email","found",""),("found","salt","yes"),("salt","derive",""),("derive","valid",""),("valid","unlock","yes"),("found","reject1","no"),("valid","reject2","no"),("reject1","end",""),("reject2","end","")]))
DIAGRAMS.append(state_diagram()); DIAGRAMS.append(deployment()); DIAGRAMS.append(er_diagram())

doc=Document(); sec=doc.sections[0]; sec.page_height=Inches(11); sec.page_width=Inches(8.5); sec.top_margin=Inches(.7); sec.bottom_margin=Inches(.65); sec.left_margin=Inches(.75); sec.right_margin=Inches(.75)
styles=doc.styles
styles['Normal'].font.name='Aptos'; styles['Normal'].font.size=Pt(10.2); styles['Normal'].font.color.rgb=RGBColor.from_string(INK)
styles['Normal'].paragraph_format.space_after=Pt(6); styles['Normal'].paragraph_format.line_spacing=1.12
for nm,size in [('Title',31),('Heading 1',20),('Heading 2',14),('Heading 3',11)]:
    s=styles[nm]; s.font.name='Georgia'; s.font.size=Pt(size); s.font.bold=True; s.font.color.rgb=RGBColor.from_string(INK); s.paragraph_format.space_before=Pt(12); s.paragraph_format.space_after=Pt(7)

def shade(cell,color):
    tcPr=cell._tc.get_or_add_tcPr(); shd=OxmlElement('w:shd'); shd.set(qn('w:fill'),color); tcPr.append(shd)
def borders(cell,color='D8CEC3'):
    tcPr=cell._tc.get_or_add_tcPr(); b=tcPr.first_child_found_in('w:tcBorders')
    if b is None: b=OxmlElement('w:tcBorders'); tcPr.append(b)
    for e in ('top','left','bottom','right'):
        x=OxmlElement('w:'+e); x.set(qn('w:val'),'single'); x.set(qn('w:sz'),'4'); x.set(qn('w:color'),color); b.append(x)
def table(headers,rows,widths=None):
    t=doc.add_table(rows=1,cols=len(headers)); t.alignment=WD_TABLE_ALIGNMENT.CENTER; t.autofit=True
    for i,h in enumerate(headers):
        c=t.rows[0].cells[i]; c.text=h; shade(c,INK); borders(c); c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
        for r in c.paragraphs[0].runs: r.font.bold=True; r.font.color.rgb=RGBColor(255,255,255); r.font.size=Pt(9)
    for ri,row in enumerate(rows):
        cells=t.add_row().cells
        for i,v in enumerate(row):
            cells[i].text=str(v); borders(cells[i]);
            if ri%2: shade(cells[i],IVORY)
            for p in cells[i].paragraphs:
                for r in p.runs: r.font.size=Pt(8.5)
    doc.add_paragraph()
    return t
def p(text,boldlead=None):
    x=doc.add_paragraph()
    if boldlead and text.startswith(boldlead): x.add_run(boldlead).bold=True; x.add_run(text[len(boldlead):])
    else: x.add_run(text)
    return x
def bullets(items):
    for x in items: doc.add_paragraph(x,style='List Bullet')
def numbered(items):
    for x in items: doc.add_paragraph(x,style='List Number')
def figure(path,caption):
    q=doc.add_paragraph(); q.alignment=WD_ALIGN_PARAGRAPH.CENTER; run=q.add_run(); run.add_picture(str(path),width=Inches(6.75))
    try: run._r.xpath('.//wp:docPr')[0].set('descr',caption)
    except Exception: pass
    c=doc.add_paragraph(caption); c.alignment=WD_ALIGN_PARAGRAPH.CENTER
    for r in c.runs: r.italic=True; r.font.size=Pt(8.5); r.font.color.rgb=RGBColor.from_string(GREY)
def page(): doc.add_page_break()
def h1(x): doc.add_heading(x,level=1)
def h2(x): doc.add_heading(x,level=2)
def code(text):
    q=doc.add_paragraph(); q.paragraph_format.left_indent=Inches(.25); q.paragraph_format.right_indent=Inches(.25); shade(q._p.get_or_add_pPr(),IVORY) if False else None
    r=q.add_run(text); r.font.name='Consolas'; r.font.size=Pt(8.5); return q

# Header/footer
header=sec.header.paragraphs[0]; header.text='VAULTLINE  /  PROJECT REPORT'; header.alignment=WD_ALIGN_PARAGRAPH.RIGHT
for r in header.runs: r.font.name='Aptos'; r.font.bold=True; r.font.size=Pt(8); r.font.color.rgb=RGBColor.from_string(SAGE)
footer=sec.footer.paragraphs[0]; footer.alignment=WD_ALIGN_PARAGRAPH.CENTER; footer.add_run('Ishjaap Singh  •  1024030327     |     ')
fld=OxmlElement('w:fldSimple'); fld.set(qn('w:instr'),'PAGE'); footer._p.append(fld)

# Cover
doc.add_paragraph().paragraph_format.space_after=Pt(65)
t=doc.add_paragraph('VAULTLINE'); t.alignment=WD_ALIGN_PARAGRAPH.CENTER
for r in t.runs: r.font.name='Georgia'; r.font.size=Pt(18); r.font.bold=True; r.font.color.rgb=RGBColor.from_string(CORAL); r.font.letter_spacing if False else None
title=doc.add_paragraph('Vaultline Secure File Vault',style='Title'); title.alignment=WD_ALIGN_PARAGRAPH.CENTER
sub=doc.add_paragraph('Software Engineering Project Report'); sub.alignment=WD_ALIGN_PARAGRAPH.CENTER
for r in sub.runs: r.font.name='Georgia'; r.font.size=Pt(17); r.font.color.rgb=RGBColor.from_string(SAGE)
doc.add_paragraph('Zero-knowledge encrypted file storage and cryptographic envelope sharing').alignment=WD_ALIGN_PARAGRAPH.CENTER
doc.add_paragraph().paragraph_format.space_after=Pt(70)
table(['PROJECT IDENTITY','DETAIL'],[['Lead contributor','Ishjaap Singh'],['Registration number','1024030327'],['Team','Vikramaditya (1024030315); Sukhansh Mittal (1024030318)'],['Technology','React 18 • FastAPI • SQLAlchemy • Web Crypto API'],['Report date',date.today().strftime('%d %B %Y')],['Release status','Academic release candidate; automated gates passing']])
doc.add_paragraph('Prepared for academic evaluation and technical defence').alignment=WD_ALIGN_PARAGRAPH.CENTER
page()

h1('Executive Summary')
p('Vaultline is a full-stack secure file vault whose central design decision is that plaintext and usable decryption keys remain inside the user’s browser. The server authenticates users, stores opaque ciphertext, records ownership and share grants, and transports wrapped keys; it is not trusted with file content, filenames, MIME types, master passwords, unwrapped private keys, or file data-encryption keys.')
p('The finished system combines a React 18 and Vite client, browser-native Web Crypto primitives, a FastAPI REST service, SQLAlchemy persistence, SQLite for zero-setup evaluation, optional PostgreSQL for production-style deployment, Argon2id verification of client-derived authentication proofs, and signed JWT access tokens. The website also contains an interactive guided demonstration at /demo, so evaluation is not dependent on terminal choreography.')
table(['QUALITY SIGNAL','CURRENT RESULT'],[['Frontend lint','PASS'],['Frontend unit/boundary tests','3 passed in 2 test files'],['Production frontend build','PASS; 148 modules transformed'],['Backend integration/security tests','4 passed'],['Node dependency audit','0 vulnerabilities'],['Repository state at inspection','Clean working tree']])
h2('Key outcome')
p('The previously broken second-login flow was repaired by persisting the exact client-generated salt and fetching it before derivation. The multipart upload failure was repaired by preventing Axios from imposing a JSON content type on FormData. These fixes are protected by automated regression tests and documented as engineering incidents rather than hidden implementation details.')

h1('Contents')
numbered(['Project Definition and Scope','Requirements Specification','Technology Stack','Architecture and Trust Boundaries','UML and Data Diagrams','Implementation Details','Authentication and Cryptographic Design','API and Persistence Design','Security and Threat Model','Testing and Verification','User Experience and In-Website Demonstration','Engineering Journal and Contribution Record','Deployment and Operations','Known Limitations and Roadmap','Conclusion','Appendices'])
page()

h1('1 Project Definition and Scope')
h2('1.1 Problem statement')
p('Conventional file-storage services can often inspect content or recover encryption keys. Vaultline explores an alternative: a browser-enforced zero-knowledge boundary where the backend remains useful for identity, authorization, persistence, and sharing without learning plaintext.')
h2('1.2 Objectives')
bullets(['Encrypt file bytes and sensitive metadata before network transmission.','Generate one independent AES data-encryption key per file.','Allow multi-user sharing by wrapping the same DEK for each recipient.','Keep the user private key encrypted at rest and unwrapped only in volatile session memory.','Provide persistent, repeatable authentication and authorization.','Deliver a refined editorial interface and a self-contained in-website product demonstration.','Provide reproducible tests, deployment instructions, architecture records, and weekly journals.'])
h2('1.3 Scope boundaries')
p('The release supports registration, login, logout, authenticated file upload/list/detail/download/delete, public-key lookup, grant listing, sharing, revocation, files-shared-with-me, health checks, API documentation, and the guided demo. It does not claim hard cryptographic revocation of previously downloaded copies, multi-gigabyte streaming encryption, or protection against a malicious public-key substitution service.')

page()
h1('2 Requirements Specification')
table(['ID','FUNCTIONAL REQUIREMENT','EVIDENCE'],[['FR-01','Register with client-generated key material','POST /api/auth/register'],['FR-02','Repeat login using the persisted original salt','fetch-salt + login regression test'],['FR-03','Encrypt content and metadata locally','src/crypto/fileCrypto.js'],['FR-04','Upload only ciphertext and wrapped material','multipart /api/files/upload'],['FR-05','List, inspect, decrypt and download authorized files','file routes + client service'],['FR-06','Share by recipient public-key envelope','/api/sharing/share'],['FR-07','Revoke future server access','/api/sharing/revoke'],['FR-08','Run guided tour in the website','React route /demo']])
table(['QUALITY ATTRIBUTE','TARGET / DESIGN RESPONSE'],[['Confidentiality','AES-256-GCM; no plaintext server storage'],['Integrity','GCM authentication tag rejects modification'],['Authentication','PBKDF2/HKDF client derivation + Argon2id server hash + JWT'],['Usability','Warm editorial UI; dashboard and guided demo'],['Portability','SQLite default; PostgreSQL override'],['Maintainability','Layered UI/context/crypto/service/API/ORM structure'],['Auditability','Tests, changelog, canonical docs, individual and combined journals']])
page()

h1('3 Technology Stack')
table(['LAYER','TECHNOLOGY','RESPONSIBILITY'],[['Presentation','React 18.3, React Router 7, CSS','Pages, layouts, components, navigation and design system'],['Build and QA','Vite 8, Vitest 5, ESLint 10','Development server, bundling, tests and lint'],['Transport','Axios 1.7','Bearer tokens, JSON calls, multipart and binary responses'],['Cryptography','Web Crypto API','PBKDF2, HKDF, AES-GCM, RSA-OAEP and secure randomness'],['API','FastAPI 0.141, Uvicorn','Validation, routing, middleware and OpenAPI'],['Persistence','SQLAlchemy 2, Alembic','ORM mapping and migrations'],['Database','SQLite / PostgreSQL','Identity, metadata and share-grant records'],['Server security','Passlib Argon2, python-jose','Proof hashing and JWT signing']])
h2('3.1 Repository organization')
code('src/                 React application, crypto, state and services\nbackend-integration/ FastAPI service, ORM, schemas, tests and migrations\ndocs/                Architecture, security, API, testing and demo guides\njournals/             Individual logs and combined weekly retrospective\nscripts/              Reproducible changelog and report generation')

h1('4 Architecture and Trust Boundaries')
p('Vaultline separates a trusted browser boundary from an untrusted transport and server boundary. Only the browser handles plaintext, the master password, the derived wrap key, the unwrapped RSA private key, and unwrapped file DEKs. The API receives an authentication proof, public key, encrypted private key, opaque ciphertext, encrypted metadata, and recipient-specific wrapped DEKs.')
figure(DIAGRAMS[1],'Figure 1. Component-level architecture and dependency direction.')
h2('4.1 Layer responsibilities')
table(['LAYER','KEY MODULES','RULE'],[['UI','pages, layouts, components','No direct persistence or cryptographic shortcuts'],['State/orchestration','contexts and hooks','Owns session state and workflow sequencing'],['Crypto','src/crypto','All plaintext transformation occurs here in-browser'],['Services','src/services and src/api','Maps domain payloads to REST contracts'],['API','FastAPI routers and schemas','Authenticates, authorizes and validates'],['Persistence','models, database, uploads','Stores records and opaque encrypted bytes']])
page()

h1('5 UML and Data Diagrams')
figure(DIAGRAMS[0],'Figure 2. UML use-case diagram covering owner, recipient, and evaluation workflows.')
figure(DIAGRAMS[2],'Figure 3. UML class diagram for persistent entities and core client services.')
page()
figure(DIAGRAMS[3],'Figure 4. Registration sequence: client derivation, key generation, proof hashing, persistence and token issue.')
figure(DIAGRAMS[4],'Figure 5. Repeat-login sequence: persisted salt retrieval restores deterministic derivation.')
page()
figure(DIAGRAMS[5],'Figure 6. Secure-sharing sequence: the ciphertext is not re-uploaded; only a new recipient envelope is stored.')
figure(DIAGRAMS[6],'Figure 7. Activity diagram for the encrypted-file lifecycle, including rollback on storage failure.')
page()
figure(DIAGRAMS[7],'Figure 8. Activity diagram for repeat login, proof verification, rejection, and vault unlocking.')
figure(DIAGRAMS[8],'Figure 9. State machine for file and share-grant states.')
page()
figure(DIAGRAMS[9],'Figure 10. Deployment diagram for classroom and production profiles.')
figure(DIAGRAMS[10],'Figure 11. Entity-relationship diagram with ownership and share cardinalities.')
page()

h1('6 Implementation Details')
h2('6.1 Frontend')
p('App.jsx defines public landing and demo routes, authentication routes, protected application views, and shared toast/modal providers. AuthContext holds the user, JWT, and unwrapped CryptoKey in memory. useFiles coordinates encryption, upload, download, sharing and UI state. Service adapters isolate HTTP behavior, while the page and component hierarchy remains focused on interaction and presentation.')
h2('6.2 Backend')
p('FastAPI mounts authentication, file and sharing routers under /api, exposes root and health endpoints, initializes the database during application lifespan, measures request time, configures CORS, and normalizes validation and database errors. SQLAlchemy models represent users, files and composite-key share grants. Ciphertext is stored separately on disk, with its path referenced from the database.')
h2('6.3 Fault handling')
bullets(['Upload size is checked against the configured 100 MB limit.','If disk writing fails after the database row is created, the row is rolled back.','Owner-only operations return 403 for recipients.','Unauthorized downloads are concealed behind not-found behavior.','Duplicate accounts and shares return conflict responses.','Production mode refuses the shared development signing key or a secret shorter than 32 characters.'])

h1('7 Authentication and Cryptographic Design')
h2('7.1 Registration')
numbered(['Generate a random 16-byte salt in the browser.','Run PBKDF2-HMAC-SHA-256 for 600,000 iterations to derive 256 bits of master material.','Use HKDF-SHA-256 domain separation with vaultline-auth-v1 and vaultline-wrap-v1.','Generate a 3072-bit RSA-OAEP key pair with SHA-256.','Encrypt the PKCS#8 private key with the non-extractable AES-GCM wrap key.','Send only the auth proof, public key, wrapped private key, email and salt.','Store Argon2id(authProof), not the master password or raw proof.'])
h2('7.2 Repeat-login defect and repair')
p('Root cause: the old flow regenerated a new salt during later login attempts. A password KDF is deterministic only for the same password and salt, so the new salt produced a different authentication proof and a different private-key wrapping key. Authentication and private-key recovery therefore failed by design.')
p('Repair: registration persists the exact client salt. Login first performs /auth/fetch-salt, derives with that original salt, submits the reproduced proof, receives the wrapped private key and JWT, and unwraps the private key locally. Email normalization makes case variants resolve to the same account. The backend test performs registration, salt retrieval, login, authenticated /me, a second uppercase-email login, and wrong-proof rejection.')
h2('7.3 File envelope encryption')
table(['ITEM','ALGORITHM / FORMAT','LOCATION'],[['Per-file DEK','AES-GCM, 256-bit key','Generated in browser'],['Content nonce','Random 96-bit IV, packed with ciphertext','Browser-generated'],['Metadata','JSON encrypted independently with distinct AES-GCM IV','Browser-generated'],['User key pair','RSA-OAEP 3072, SHA-256','Generated in browser'],['Owner/recipient envelope','RSA-wrapped raw DEK','Browser-generated'],['Private-key protection','AES-GCM under password-derived wrap key','Browser-generated']])

h1('8 API and Persistence Design')
table(['METHOD','ENDPOINT','AUTH','PURPOSE'],[['POST','/api/auth/register','No','Create account and key record'],['POST','/api/auth/fetch-salt','No','Retrieve original KDF salt'],['POST','/api/auth/login','No','Verify proof and issue JWT'],['POST','/api/auth/logout','Yes','Acknowledge client-side logout'],['GET','/api/auth/me','Yes','Validate token/current user'],['POST','/api/auth/lookup-public-key','Yes','Resolve sharing recipient key'],['POST','/api/files/upload','Yes','Store multipart ciphertext'],['GET','/api/files','Yes','List owned and shared files'],['GET','/api/files/{id}','Yes','Return authorized encrypted metadata'],['GET','/api/files/{id}/download','Yes','Stream authorized ciphertext and headers'],['DELETE','/api/files/{id}','Owner','Delete row, grants and ciphertext'],['POST','/api/sharing/share','Owner','Create recipient envelope grant'],['GET','/api/sharing/file/{id}','Owner','List recipients'],['DELETE','/api/sharing/revoke','Owner','Remove future server access'],['GET','/api/sharing/shared-with-me','Yes','List received grants']])
h2('8.1 Relational model')
p('User owns zero or more File rows. A File owns zero or more Share rows. Share uses the composite key (file_id, recipient_id), preventing duplicate grants. Cascades remove owned files and dependent grants with their parent. Sensitive metadata and key envelopes are stored as opaque text; ciphertext bytes are stored outside the relational database.')

h1('9 Security and Threat Model')
table(['STRIDE THREAT','CONTROL','RESIDUAL RISK'],[['Spoofing','Argon2id proof verification and signed expiring JWT','Token theft remains possible on a compromised client'],['Tampering','AES-GCM authenticated encryption','Availability attacks and record deletion remain possible'],['Repudiation','Ownership, share and timestamps','No immutable audit ledger yet'],['Information disclosure','Client-only plaintext; metadata encryption; wrapped keys','File size and timing metadata remain visible'],['Denial of service','Upload limit and validation','No distributed rate limiting in academic build'],['Elevation of privilege','Owner/recipient checks on every protected route','Server compromise can disrupt availability and key lookup']])
h2('9.1 Explicit invariants')
bullets(['The master password is never sent to the server.','The auth proof is never used as an encryption key.','The wrap key and unwrapped private key stay in volatile browser state.','Each file has a fresh DEK and independent IVs for content and metadata.','Sharing adds a wrapped DEK; it does not duplicate or decrypt the file.','Revocation removes future API authorization but cannot erase a recipient’s prior local copy.'])
h2('9.2 Production hardening')
bullets(['Set ENVIRONMENT=production and a unique 32+ character SECRET_KEY.','Use HTTPS, secure reverse-proxy headers and restricted CORS origins.','Move ciphertext to hardened object storage and PostgreSQL to managed persistence.','Add rate limiting, structured redacted logs, backup/restore testing and secret rotation.','Add key pinning or a signed transparency log to mitigate public-key substitution.'])
page()

h1('10 Testing and Verification')
p('Verification was rerun on 14 September 2026 against the inspected repository. A first sandboxed frontend attempt was blocked by Windows EPERM when Vite tried to spawn its helper; the identical command passed outside that restricted execution sandbox. This is an execution-environment constraint, not a source failure.')
table(['GATE','COMMAND','RESULT'],[['Lint + frontend tests + production build','npm run verify','PASS'],['Vitest','vitest run','2 files, 3 tests passed'],['Vite production compilation','vite build','148 modules; build passed'],['Backend integration/security','pytest tests -q','4 passed'],['Dependency vulnerability scan','npm audit --audit-level=high','0 vulnerabilities'],['Git working tree','git status --short','Clean at inspection']])
h2('10.1 Automated coverage')
table(['TEST','BEHAVIOR PROTECTED'],[['KDF determinism','Same password and salt reproduce the same authentication proof'],['Private-key recovery','RSA private key survives AES-GCM wrap/unwrap'],['Multipart boundary','FormData is not mutated to application/json'],['Repeat login','Persisted salt works across successive logins and email case variation'],['JWT/auth','A real JWT authorizes /auth/me; wrong proof receives 401'],['File lifecycle','Upload, list, binary download, headers and owner deletion'],['Sharing controls','Pre-share denial, grant, shared-with-me, recipient denial, revoke and post-revoke denial'],['Production settings','Default or short JWT secrets are rejected']])
h2('10.2 Warnings')
p('The backend suite emits dependency deprecation warnings from Starlette/httpx compatibility, anyio aliases, and Passlib’s Argon2 version inspection. These warnings do not fail tests, but dependency upgrades should be scheduled before long-term production maintenance.')

h1('11 User Experience and In-Website Demonstration')
p('The visual system replaces generic AI-dashboard styling with a warm, restrained editorial language: ivory surfaces, charcoal typography, muted coral actions, sage secondary accents, generous whitespace, serif display type, clear hierarchy, and deliberate motion. The protected vault remains task-oriented while the public landing page communicates the security model in plain language.')
h2('11.1 Guided demo')
p('The /demo route is part of the React website and requires no terminal-only walkthrough. It presents the cryptographic lifecycle as an evaluator-friendly narrative: derive and separate keys, encrypt bytes and metadata, inspect transport-safe payloads, share through a recipient envelope, open and verify locally, and audit security guarantees.')
table(['DEMO CHAPTER','WHAT THE EVALUATOR SEES'],[['Overview / derivation','Trusted browser boundary and password-derived separation'],['Encrypt','AES-GCM transformation with independent nonces'],['Journey','Only opaque payloads cross the network'],['Share','Recipient lookup and RSA re-wrapping without file duplication'],['Open / tamper','Local unwrap, authenticated decrypt and tamper rejection'],['Proof','Algorithm parameters, invariants and threat mitigations']])

page()
h1('12 Engineering Journal and Contribution Record')
table(['CONTRIBUTOR','REGISTRATION','PRIMARY CONTRIBUTION'],[['Ishjaap Singh','1024030327','Full-stack integration, repeat-login repair, persistent auth/JWT, multipart repair, API alignment, UI redesign, in-site demo, automated tests and canonical documentation'],['Vikramaditya','1024030315','React component architecture, browser cryptography, encrypted metadata, envelope workflow and mock service boundary'],['Sukhansh Mittal','1024030318','FastAPI/SQLAlchemy foundation, Alembic setup, database troubleshooting and Python dependency triage']])
h2('12.1 Week-by-week journal')
table(['WEEK','ISSUE / OBJECTIVE','RESOLUTION'],[['1','Define trust boundary and frontend scaffold','Separated UI, state, crypto and services; chose per-file envelope encryption'],['2','Backend scaffold and Python 3.14 compatibility','FastAPI/SQLAlchemy/Alembic setup; Argon2 and missing validation dependencies resolved'],['3','Second login failed','Persisted exact salt; added fetch-salt; normalized email; protected with regression test'],['4','Connect encrypted file and sharing lifecycle','Implemented real service adapters, ownership checks and recipient envelopes'],['5','Interface appeared generic and AI-like','Introduced warm editorial Apple-inspired design language and clearer hierarchy'],['6','Demo existed only as technical workflow','Built interactive /demo inside the website'],['7','Upload boundary and release confidence','Removed global JSON header, protected FormData, added tests, production guards and canonical docs']])
h2('12.2 Engineering decisions')
bullets(['SQLite became the default evaluator profile to eliminate external database friction; PostgreSQL remains configurable.','Session key material is deliberately not persisted. Refreshing requires re-authentication, preventing a plaintext-equivalent private key from resting on disk.','Sharing uses one ciphertext and multiple small key envelopes, reducing bandwidth and server-side cryptographic trust.','Known limitations are documented explicitly to support honest technical defence.'])

h1('13 Deployment and Operations')
h2('13.1 Local evaluator runbook')
code('Terminal 1\ncd backend-integration\n.\\.venv\\Scripts\\python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload\n\nTerminal 2\nnpm install\nnpm run dev')
table(['SURFACE','URL'],[['Website','http://localhost:5173'],['In-site guided demo','http://localhost:5173/demo'],['Backend API','http://127.0.0.1:8000'],['Interactive OpenAPI','http://127.0.0.1:8000/docs'],['Health check','http://127.0.0.1:8000/health']])
h2('13.2 Configuration')
table(['VARIABLE','DEVELOPMENT DEFAULT','PRODUCTION ACTION'],[['DATABASE_URL','SQLite vaultline.db','Set PostgreSQL DSN'],['SECRET_KEY','Shared development value','Replace with unique high-entropy secret'],['ENVIRONMENT','development','Set production'],['UPLOAD_DIR','backend-integration/uploads','Use protected durable storage'],['MAX_FILE_SIZE','100 MB','Tune with proxy and storage limits'],['CORS_ORIGINS','localhost origins','Restrict to deployed frontend']])

h1('14 Known Limitations and Roadmap')
table(['LIMITATION','WHY IT MATTERS','ROADMAP'],[['Whole-file memory buffering','Large files can exhaust browser/API memory','Chunked streaming AEAD with unique nonces'],['Soft revocation','Previously downloaded copies remain readable','Rotate DEK and re-encrypt for remaining users'],['Server-managed public keys','Malicious server could substitute a key','Key pinning, signed directory or transparency log'],['JWT logout acknowledgement','JWT remains valid until expiry if copied','Short-lived access tokens and refresh-token rotation'],['Local ciphertext disk','Single-host durability and scaling','Encrypted object storage plus lifecycle policy'],['Limited observability','Operational incidents may be hard to investigate','Structured redacted audit events and metrics'],['Academic test depth','No browser E2E or load suite yet','Playwright flows, property tests, fuzzing and load tests']])

h1('15 Conclusion')
p('Vaultline is a viable, presentable academic full-stack security project with a defensible architecture and an honest threat model. Its strongest contribution is not a single cipher call; it is the end-to-end preservation of a browser-side plaintext boundary across authentication, storage, download and sharing. The critical repeat-login and multipart failures were traced to precise protocol causes, repaired at the correct layers, and converted into regression tests.')
p('The system is ready for classroom demonstration and repository submission in its current academic-release-candidate scope. Production deployment would require the hardening and scalability items stated in this report, but those limitations do not invalidate the implemented zero-knowledge workflow.')

h1('Appendix A Evidence Map')
table(['CLAIM','PRIMARY REPOSITORY EVIDENCE'],[['Architecture and diagrams','docs/ARCHITECTURE.md'],['Cryptographic model and STRIDE','docs/SECURITY.md'],['REST contracts','docs/API_REFERENCE.md'],['Verification commands and matrix','docs/TESTING.md'],['Presentation script','docs/DEMO_GUIDE.md'],['Deployment profiles','DEPLOYMENT_GUIDE.md'],['Release readiness','STATUS.md'],['Incident history','CHANGELOG.md'],['Team retrospective','journals/COMBINED_TEAM_JOURNAL.md'],['Ishjaap Singh record','journals/1024030327-Ishjaap-Singh/week1-2.md'],['Frontend cryptography','src/crypto/*.js'],['Backend identity and authorization','backend-integration/app/routers/*.py'],['Regression tests','src/**/*.test.js; backend-integration/tests/test_api.py']])
h1('Appendix B Glossary')
table(['TERM','DEFINITION'],[['AEAD','Authenticated encryption with associated data; provides confidentiality and integrity'],['AES-GCM','Symmetric authenticated cipher used for file and metadata encryption'],['DEK','Per-file data-encryption key'],['Envelope encryption','Encrypting data with a DEK and wrapping that DEK for authorized identities'],['HKDF','Key-expansion function used for domain-separated subkeys'],['JWT','Signed access token used for API authorization'],['PBKDF2','Password-based derivation function run for 600,000 iterations'],['RSA-OAEP','Asymmetric wrapping scheme used for owner and recipient DEK envelopes'],['Zero knowledge','Here: the storage service lacks plaintext and usable decryption keys']])
h1('Appendix C Document References')
bullets(['Vaultline source repository and canonical documentation, inspected 14 September 2026.','NIST SP 800-38D, Galois/Counter Mode for authenticated encryption.','NIST SP 800-132, password-based key derivation guidance.','RFC 5869, HMAC-based Extract-and-Expand Key Derivation Function.','RFC 7519, JSON Web Token.','Web Cryptography API, W3C Recommendation.'])

doc.core_properties.title='Vaultline Secure File Vault'
doc.core_properties.subject='Software engineering project report with UML, security analysis, verification and engineering journal'
doc.core_properties.author='Ishjaap Singh (1024030327) and the Vaultline team'
doc.core_properties.keywords='Vaultline, zero knowledge, file vault, UML, AES-GCM, RSA-OAEP, FastAPI, React'
doc.save(DOCX)
print(DOCX)
