"""Builds the UCS503 end-semester project report as DOCX and PDF.

Needs Windows with Microsoft Word, the Pillow and pywin32 packages, and the
project's own dependencies, because the test suites are run during the build and
their results go into the report.

    python scripts/build_project_report.py

The layout follows the course's table of contents. Manual system test results
are read from docs/report/system-tests.json; rerun those by hand after changes.
"""
import json
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

import win32com.client

sys.dont_write_bytecode = True
import report_content as content  # noqa: E402
import report_diagrams  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "docs" / "report"
SCREENSHOTS = ROOT / "docs" / "screenshots"
OUT = ROOT / "output" / "docx"
FIG = ROOT / "output" / "figures"
PDF = ROOT / "output" / "pdf" / "Vaultline_EndSem_Report.pdf"
DOCX = OUT / "Vaultline_EndSem_Report.docx"

# Word object model constants. Built-in style numbers work in any display language.
NORMAL, HEADING_1, HEADING_2, HEADING_3, LIST_BULLET = -1, -2, -3, -4, -49
LEFT, CENTER, RIGHT, JUSTIFY = 0, 1, 2, 3
FONT = "Times New Roman"
# A4 with the template's margins, in points.
PAGE_WIDTH, PAGE_HEIGHT = 595.3, 841.9
MARGIN_LEFT, MARGIN_RIGHT, MARGIN_TOP, MARGIN_BOTTOM = 72, 71.3, 50, 64
BODY_WIDTH = PAGE_WIDTH - MARGIN_LEFT - MARGIN_RIGHT


# ---------------------------------------------------------------- test results

def _run(command, cwd=ROOT):
    return subprocess.run(command, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")


def run_checks():
    """Run the project's checks and return what actually happened."""
    npm, npx = shutil.which("npm"), shutil.which("npx")
    backend = ROOT / "backend-integration"
    venv = backend / ".venv" / "Scripts" / "python.exe"
    python = str(venv) if venv.exists() else sys.executable
    tests = []

    with tempfile.TemporaryDirectory() as folder:
        frontend_json = Path(folder) / "vitest.json"
        _run([npx, "vitest", "run", "--reporter=json", f"--outputFile={frontend_json}"])
        report = json.loads(frontend_json.read_text(encoding="utf-8"))
        for suite in sorted(report["testResults"], key=lambda item: item["name"]):
            name = Path(suite["name"]).relative_to(ROOT / "src").as_posix()
            for case in suite["assertionResults"]:
                tests.append(("Unit", name, case["title"], "Pass" if case["status"] == "passed" else "Fail"))

        junit = Path(folder) / "pytest.xml"
        _run([python, "-B", "-m", "pytest", "tests", "-q", "-p", "no:cacheprovider", f"--junitxml={junit}"], backend)
        for case in ET.parse(junit).getroot().iter("testcase"):
            failed = any(child.tag in ("failure", "error", "skipped") for child in case)
            title = case.get("name").removeprefix("test_").replace("_", " ")
            tests.append(("API", "tests/test_api.py", title, "Fail" if failed else "Pass"))

    def outcome(result):
        return "Pass" if result.returncode == 0 else "Fail"

    gates = [
        ["Lint", "npm run lint", outcome(_run([npm, "run", "lint"]))],
        ["Production build", "npm run build", outcome(_run([npm, "run", "build"]))],
        ["Node packages", "npm audit", outcome(_run([npm, "audit"]))],
        ["Python packages", "pip check", outcome(_run([python, "-m", "pip", "check"]))],
    ]
    return tests, gates


# ---------------------------------------------------------------- document

class Report:
    def __init__(self, word):
        self.doc = word.Documents.Add()
        self.figures = 0
        self.tables = 0
        self.new_page = False
        setup = self.doc.PageSetup
        setup.PageWidth, setup.PageHeight = PAGE_WIDTH, PAGE_HEIGHT
        setup.LeftMargin, setup.RightMargin = MARGIN_LEFT, MARGIN_RIGHT
        setup.TopMargin, setup.BottomMargin = MARGIN_TOP, MARGIN_BOTTOM
        setup.HeaderDistance, setup.FooterDistance = 26, 30

        normal = self.doc.Styles(NORMAL)
        normal.Font.Name, normal.Font.Size, normal.Font.Color = FONT, 12, 0
        normal.ParagraphFormat.SpaceBefore = 0
        normal.ParagraphFormat.SpaceAfter = 8
        normal.ParagraphFormat.LineSpacingRule = 0
        for style_id, size, before in [(HEADING_1, 16, 0), (HEADING_2, 14, 12), (HEADING_3, 12, 8)]:
            style = self.doc.Styles(style_id)
            style.Font.Name, style.Font.Size, style.Font.Bold, style.Font.Color = FONT, size, True, 0
            style.ParagraphFormat.SpaceBefore = before
            style.ParagraphFormat.SpaceAfter = 8
            style.ParagraphFormat.KeepWithNext = True
        self.doc.Styles(HEADING_1).ParagraphFormat.Alignment = CENTER
        bullet = self.doc.Styles(LIST_BULLET)
        bullet.Font.Name, bullet.Font.Size = FONT, 12

        section = self.doc.Sections(1)
        section.PageSetup.DifferentFirstPageHeaderFooter = True
        for index in (1, 2):  # primary and first page
            header = section.Headers(index).Range
            header.Text = "UCS503- Software Engineering Lab"
            header.ParagraphFormat.Alignment = RIGHT
            header.Font.Name, header.Font.Size, header.Font.Bold = FONT, 11, True
        footer = section.Footers(1).Range
        footer.ParagraphFormat.Alignment = CENTER
        footer.Font.Name, footer.Font.Size = FONT, 11
        self.doc.Fields.Add(footer, 33)  # page number

    # -------------------------------------------------------- text

    def p(self, text, style=NORMAL, align=None, size=None, bold=None, before=None, after=None):
        """Fill the empty last paragraph, then open the next one."""
        if self.new_page and self.doc.Paragraphs.Count > 1:
            # A spacer left at the foot of a full page would print as a blank page.
            spacer = self.doc.Paragraphs(self.doc.Paragraphs.Count - 1).Range
            if spacer.Text == "\r" and not spacer.Information(12):  # 12: inside a table
                spacer.Delete()
        paragraph = self.doc.Paragraphs.Last.Range
        paragraph.Style = style
        paragraph.ParagraphFormat.Reset()
        paragraph.Font.Reset()
        paragraph.InsertBefore(text)
        if align is not None:
            paragraph.ParagraphFormat.Alignment = align
        if size is not None:
            paragraph.Font.Size = size
        if bold is not None:
            paragraph.Font.Bold = bold
        if before is not None:
            paragraph.ParagraphFormat.SpaceBefore = before
        if after is not None:
            paragraph.ParagraphFormat.SpaceAfter = after
        if self.new_page:
            paragraph.ParagraphFormat.PageBreakBefore = True
            self.new_page = False
        paragraph.InsertParagraphAfter()
        return self.doc.Paragraphs(self.doc.Paragraphs.Count - 1).Range

    def body(self, text):
        return self.p(text, align=JUSTIFY)

    def heading(self, number, title):
        """A numbered heading that the table of contents can point at."""
        level = number.rstrip(".").count(".")
        style = (HEADING_1, HEADING_2, HEADING_3)[level]
        paragraph = self.p(f"{number}  {title}", style)
        self.doc.Bookmarks.Add(bookmark(number), paragraph)

    def bullets(self, items):
        for item in items:
            self.p(item, LIST_BULLET, after=3)

    def page(self):
        self.new_page = True

    # -------------------------------------------------------- tables

    def table(self, rows, widths, header=True, size=10.5, caption=None, label_column=False, keep=False, borders=True):
        if caption:
            self.tables += 1
            note = self.p(f"Table {self.tables}: {caption}", align=CENTER, size=11, bold=True, after=4)
            note.ParagraphFormat.KeepWithNext = True
        # A line break inside a cell would split the row during conversion, so add it afterwards.
        multiline = [(r, c, str(value)) for r, row in enumerate(rows, 1) for c, value in enumerate(row, 1)
                     if "\v" in str(value)]
        blob = "".join("\t".join(str(value).replace("\v", " ") for value in row) + "\r" for row in rows)
        last = self.doc.Paragraphs.Last.Range
        last.Style = NORMAL
        last.ParagraphFormat.Reset()
        last.Font.Reset()
        start = last.Start
        self.doc.Range(start, start).InsertBefore(blob)
        area = self.doc.Range(start, self.doc.Content.End - 1)
        table = area.ConvertToTable(Separator=1, NumRows=len(rows), NumColumns=len(rows[0]))
        for row, column, value in multiline:
            table.Cell(row, column).Range.Text = value
        table.Borders.Enable = borders
        table.Range.Font.Size = size
        table.Range.ParagraphFormat.SpaceAfter = 1
        table.Range.ParagraphFormat.SpaceBefore = 1
        table.Rows.AllowBreakAcrossPages = False
        table.Rows.Alignment = CENTER
        for index, width in enumerate(widths, 1):
            table.Columns(index).Width = width
        if header:
            head = table.Rows(1)
            head.HeadingFormat = True  # repeat on the next page
            head.Shading.BackgroundPatternColor = 0xE3E9F7  # light coral, stored blue-green-red
            head.Range.Font.Bold = True
        if label_column:
            for row in range(1, len(rows) + 1):
                cell = table.Cell(row, 1)
                cell.Range.Font.Bold = True
                cell.Shading.BackgroundPatternColor = 0xEEF2F4
        if keep:
            for row in range(1, len(rows)):
                table.Rows(row).Range.ParagraphFormat.KeepWithNext = True
        if self.new_page:
            table.Rows(1).Range.ParagraphFormat.PageBreakBefore = True
            self.new_page = False
        self.p("", after=4)
        return table

    # -------------------------------------------------------- pictures

    def picture(self, path, width, height, caption, border=False):
        self.figures += 1
        text = f"Figure {self.figures}: {caption}"
        holder = self.p("", align=CENTER, after=2)
        holder.ParagraphFormat.KeepWithNext = True
        anchor = self.doc.Range(holder.Start, holder.Start)
        shape = self.doc.InlineShapes.AddPicture(str(path), False, True, anchor)
        shape.Width, shape.Height = width, height
        shape.AlternativeText = text
        if border:
            shape.Line.Visible = True
            shape.Line.ForeColor.RGB = 0xBBBBBB
            shape.Line.Weight = 0.75
        self.p(text, align=CENTER, size=11, bold=True, after=12)

    def diagram(self, figures, name, caption, max_height=600):
        path, width, height = figures[name]
        scale = min(BODY_WIDTH / width, max_height / height)
        self.picture(path, width * scale, height * scale, caption)


def bookmark(number):
    return "s_" + number.rstrip(".").replace(".", "_")


# ---------------------------------------------------------------- sections

def cover(r):
    c = content.COVER

    def line(text, size=14, before=0, after=8, bold=True):
        return r.p(text, align=CENTER, size=size, bold=bold, before=before, after=after)

    line(c["title"], 16, before=24, after=22)
    line(c["course"])
    line(c["evaluation"], after=26)
    line("Submitted by:")
    for student in c["students"]:
        line(student)
    line(c["year"], 13, before=18)
    line(c["group"], 13, after=18)
    line("Submitted to:", 13)
    line(c["faculty"], bold=False, after=18)
    holder = r.p("", align=CENTER, after=26)
    logo = r.doc.InlineShapes.AddPicture(str(ASSETS / "tiet-logo.png"), False, True,
                                         r.doc.Range(holder.Start, holder.Start))
    logo.Width, logo.Height = 97, 94
    logo.AlternativeText = "Thapar Institute of Engineering and Technology"
    line(c["department"], 12, after=4)
    line(c["institute"], 12, after=4)
    line(c["month"], 12)


def contents(r):
    """Returns the table so page numbers can be filled in at the end."""
    r.page()
    r.p("TABLE OF CONTENTS", align=CENTER, size=14, bold=True, after=14)
    rows = [["S.No.", "Assignment", "Page No."]] + [[number, title, ""] for number, title in content.CONTENTS]
    table = r.table(rows, [60, BODY_WIDTH - 130, 70], header=False, size=12, borders=False)
    table.Range.ParagraphFormat.SpaceBefore = 2
    table.Range.ParagraphFormat.SpaceAfter = 2.5
    table.Rows(1).Range.Font.Bold = True
    for index, (number, _title) in enumerate(content.CONTENTS, 2):
        if number.endswith("."):
            table.Rows(index).Range.Font.Bold = True
            table.Rows(index).Range.ParagraphFormat.SpaceBefore = 7
    return table


def fill_page_numbers(r, table):
    for index, (number, _title) in enumerate(content.CONTENTS, 2):
        cell = table.Cell(index, 3).Range
        cell.MoveEnd(1, -1)
        r.doc.Fields.Add(cell, -1, f"PAGEREF {bookmark(number)} \\h", False)
    r.doc.Repaginate()
    r.doc.Fields.Update()


def selection_phase(r):
    r.page()
    r.heading("1.", "Project Selection Phase")
    r.heading("1.1", "Software Bid")
    r.table(content.BID, [110, BODY_WIDTH - 110], header=False, label_column=True, caption="Project bid")
    r.table([["Team member", "Roll number", "Responsibility"], *content.TEAM], [110, 85, BODY_WIDTH - 195],
            caption="Team", keep=True)
    r.table([["Feasibility", "Assessment"], *content.FEASIBILITY], [90, BODY_WIDTH - 90], caption="Feasibility study",
            keep=True)
    r.table([["Risk", "Effect", "Response"], *content.RISKS], [140, 130, BODY_WIDTH - 270], caption="Risk analysis",
            keep=True)
    r.page()
    r.heading("1.2", "Project Overview")
    for paragraph in content.OVERVIEW:
        r.body(paragraph)
    r.table([["Feature", "Summary"], *content.FEATURES], [130, BODY_WIDTH - 130], caption="Main features")


def analysis_phase(r, figures):
    r.page()
    r.heading("2.", "Analysis Phase")
    r.heading("2.1", "Use Cases")
    r.body("Three actors use the system: a visitor, a registered user, and a file owner, who is a registered user "
           "acting on files they uploaded. A recipient is a registered user reading a shared file.")
    r.heading("2.1.1", "Use-Case Diagrams")
    r.diagram(figures, "use_case_system", "Use-case diagram of the whole system", 300)
    r.diagram(figures, "use_case_sharing", "Use-case diagram for sharing and access control", 270)
    r.page()
    r.heading("2.1.2", "Use Case Templates")
    for template in content.USE_CASES:
        r.table(template, [95, BODY_WIDTH - 95], header=False, label_column=True, size=10, keep=True,
                caption=f"{template[0][1]} {template[1][1]}")

    r.page()
    r.heading("2.2", "Activity Diagram and Swimlane Diagrams")
    r.body("The activity diagrams show the decisions made while uploading and signing in. The swimlane diagrams show "
           "which party performs each step of sharing and of a password change.")
    r.diagram(figures, "activity_upload", "Activity diagram: uploading a file", 520)
    r.page()
    r.diagram(figures, "activity_sign_in", "Activity diagram: signing in", 330)
    r.diagram(figures, "swimlane_sharing", "Swimlane diagram: sharing a file", 330)
    r.page()
    r.diagram(figures, "swimlane_password", "Swimlane diagram: changing the password")

    r.page()
    r.heading("2.3", "Data Flow Diagrams (DFDs)")
    r.body("Circles are processes, rectangles are external entities and open rectangles are data stores. Level 0 "
           "treats the system as one process, Level 1 splits it into four, and Level 2 expands file management and "
           "sharing.")
    r.heading("2.3.1", "DFD Level 0")
    r.diagram(figures, "dfd_context", "DFD Level 0 (context diagram)")
    r.page()
    r.heading("2.3.2", "DFD Level 1")
    r.diagram(figures, "dfd_level1", "DFD Level 1")
    r.page()
    r.heading("2.3.3", "DFD Level 2")
    r.diagram(figures, "dfd_level2_files", "DFD Level 2: process 2, manage files", 320)
    r.diagram(figures, "dfd_level2_sharing", "DFD Level 2: process 3, share files", 320)


def requirements(r):
    width = BODY_WIDTH
    r.page()
    r.heading("2.4", "Software Requirement Specification in IEEE Format")

    def section(text):
        r.p(text, bold=True, after=5).ParagraphFormat.KeepWithNext = True

    section("1. Introduction")
    section("1.1 Purpose")
    r.body("This specification states what Vaultline must do and the qualities it must have. It is written for the "
           "development team, the course faculty and anyone evaluating or extending the system.")
    section("1.2 Scope")
    r.body("Vaultline stores files for registered users so that the server cannot read them, and lets owners share, "
           "revoke and delete those files. It does not recover forgotten passwords, edit files, or guarantee "
           "protection against a server that sends altered application code.")
    section("1.3 Definitions")
    r.table([["Term", "Meaning"], *content.SRS_DEFINITIONS], [100, width - 100])
    section("1.4 References")
    r.bullets(content.SRS_REFERENCES)
    section("1.5 Overview")
    r.body("Section 2 describes the product and its users. Section 3 lists interface, functional, performance and "
           "quality requirements.")
    section("2. Overall Description")
    section("2.1 Product perspective")
    r.body("Vaultline is a self-contained web application: a browser client that performs all encryption, an HTTP "
           "API, a relational database and a folder of ciphertext files.")
    section("2.2 Product functions")
    r.bullets(["Create accounts and authenticate users.", "Encrypt, upload, list, download and delete files.",
               "Share files, verify recipient keys, revoke access and re-encrypt.",
               "Change passwords, record activity, lock idle sessions and limit repeated attempts.",
               "Demonstrate the cryptography without a server."])
    section("2.3 User characteristics")
    r.table([["User class", "Description"], *content.USER_CLASSES], [100, width - 100], keep=True)
    section("2.4 Constraints")
    r.bullets(["Cryptography must use the browser's Web Crypto API, available only over HTTPS or on localhost.",
               "Whole files are held in memory, which limits file size to 100 MB.",
               "Rate limit counters are kept in one server process."])
    section("2.5 Assumptions and dependencies")
    r.body("Users keep their passwords safe, their browsers are not compromised, and the server delivers the "
           "application code unmodified.")
    section("3. Specific Requirements")
    section("3.1 External interface requirements")
    r.table([["Interface", "Requirement"], *content.INTERFACES], [100, width - 100])
    section("3.2 Functional requirements")
    r.table([["ID", "Function", "Input", "Processing", "Output"], *content.FUNCTIONAL],
            [42, 82, 80, width - 292, 88], size=9.5)
    section("3.3 Performance requirements")
    r.table([["ID", "Requirement"], *content.PERFORMANCE], [60, width - 60], keep=True)
    section("3.4 Design constraints")
    r.body("The client is a React single-page application. The server is a FastAPI application using SQLAlchemy. "
           "Passwords are never transmitted; AES-256-GCM and RSA-OAEP with a 3072-bit key are required.")
    section("3.5 Software system attributes")
    r.table([["Attribute", "Requirement"], *content.ATTRIBUTES], [100, width - 100])
    section("3.6 Other requirements")
    r.body("Source code, tests and documentation are maintained in one version-controlled repository.")

    r.page()
    r.heading("2.5", "User Stories and Story Cards")
    for card in content.STORIES:
        table = r.table(card, [95, BODY_WIDTH - 95], header=True, label_column=True, size=10.5, keep=True)
        table.Rows(1).Range.Font.Size = 11.5


def design_phase(r, figures):
    r.page()
    r.heading("3.", "Design Phase")
    r.heading("3.1", "Class Diagram")
    r.body("The first diagram shows the stored entities. A user owns files, each file has one share per recipient, "
           "and activity events belong to the user who can see them. The second shows the main browser modules and "
           "their dependencies; modules are shown as classes because the client is written with functions.")
    r.diagram(figures, "class_domain", "Class diagram: domain model", 235)
    r.diagram(figures, "class_client", "Class diagram: browser modules", 290)

    r.page()
    r.heading("3.2", "Sequence Diagram")
    r.diagram(figures, "sequence_register", "Sequence diagram: registration", 290)
    r.diagram(figures, "sequence_sign_in", "Sequence diagram: sign-in with the stored salt", 290)
    r.page()
    r.diagram(figures, "sequence_sharing", "Sequence diagram: sharing and download", 320)
    r.diagram(figures, "sequence_rotation", "Sequence diagram: revoke and re-encrypt", 320)

    r.page()
    r.heading("3.3", "Collaboration Diagram")
    r.body("Collaboration diagrams show the same interactions organized around the objects that take part. Numbers "
           "give the order of the messages and arrows their direction.")
    r.diagram(figures, "collaboration_upload", "Collaboration diagram: uploading a file", 290)
    r.diagram(figures, "collaboration_sharing", "Collaboration diagram: sharing a file", 290)

    r.page()
    r.heading("3.4", "State Chart Diagrams")
    r.diagram(figures, "state_file", "State chart: life of a file", 300)
    r.diagram(figures, "state_session", "State chart: a user's session", 300)


def implementation(r, figures):
    r.page()
    r.heading("4.", "Implementation")
    r.heading("4.1", "Component Diagrams")
    r.body("All plaintext handling is confined to the browser's cryptography layer. On the server, every file route "
           "passes through one module that decides who may read or change a file.")
    r.diagram(figures, "component_system", "Component diagram: the whole system", 270)
    r.diagram(figures, "component_backend", "Component diagram: the server", 290)

    r.page()
    r.heading("4.2", "Deployment Diagrams")
    r.body("The first diagram is the arrangement used for development and demonstration. The second is a recommended "
           "production arrangement; it has not been set up by the team.")
    r.diagram(figures, "deployment_local", "Deployment diagram: development and demonstration", 290)
    r.diagram(figures, "deployment_production", "Deployment diagram: recommended production setup", 290)

    r.page()
    r.heading("4.3", "Screenshots")
    for index, (name, caption) in enumerate(content.SCREENSHOTS):
        if index and index % 2 == 0:
            r.page()
        width = BODY_WIDTH - 20
        r.picture(SCREENSHOTS / f"{name}.jpg", width, width * 552 / 800, caption, border=True)


def testing(r, tests, gates):
    width = BODY_WIDTH
    system = json.loads((ASSETS / "system-tests.json").read_text(encoding="utf-8"))
    system_date = date.fromisoformat(system["date"]).strftime("%d %B %Y")
    today = date.today().strftime("%d %B %Y")

    r.page()
    r.heading("5.", "Testing")
    r.heading("5.1", "Test Plan")
    r.table(content.TEST_PLAN, [100, width - 100], header=False, label_column=True, caption="Test plan")
    r.table([["Defect", "Effect", "Correction"], *content.DEFECTS], [160, 150, width - 310],
            caption="Defects found and fixed in the end-semester review", size=10)

    r.page()
    r.heading("5.2", "Test Cases")
    r.body(f"System test cases were run in a browser, driven step by step by script, on {system_date}. "
           f"{system['environment']}.")
    rows = [["ID", "Test case", "Steps", "Expected result", "Actual result", "Status"]]
    rows += [[c["id"], c["title"], c["steps"], c["expected"], c["actual"], c["status"]] for c in system["cases"]]
    r.table(rows, [38, 66, 108, 94, 106, 39.6], size=8.5, caption="System test cases")

    passed = sum(1 for case in tests if case[3] == "Pass")
    r.body(f"The automated suites and checks below were run while this report was built, on {today}. "
           f"{passed} of {len(tests)} automated tests passed.")
    r.table([["Check", "Command", "Result"], *gates], [150, 200, width - 350], caption="Build and quality checks",
            keep=True)
    counters = {"Unit": 0, "API": 0}
    rows = [["ID", "File", "Behaviour tested", "Status"]]
    for level, name, title, status in tests:
        counters[level] += 1
        prefix = "UT" if level == "Unit" else "AT"
        rows.append([f"{prefix}-{counters[level]:02d}", name, title[0].upper() + title[1:], status])
    r.table(rows, [40, 125, width - 207, 42], size=9, caption="Automated test cases")

    r.page()
    r.heading("5.3", "Test Reports by Peers")
    r.body("To be completed by students outside the team. Each tester follows the scenarios on a running copy of "
           "Vaultline and records what they observe.")
    for number in (1, 2):
        if number == 2:
            r.page()
        r.p(f"Peer test report {number}", bold=True, after=6)
        r.table([["Tester name", ""], ["Roll number", ""], ["Group number", ""], ["Date of testing", ""],
                 ["Browser and device", ""]], [140, width - 140], header=False, label_column=True, keep=True)
        rows = [["ID", "Scenario", "Expected result", "Pass / Fail", "Remarks"]]
        rows += [[*scenario, "", ""] for scenario in content.PEER_SCENARIOS]
        table = r.table(rows, [40, 135, 115, 55, width - 345], size=10, keep=True)
        for row in range(2, len(rows) + 1):
            table.Rows(row).Height = 44
        r.table([["Overall comments", ""], ["Signature", ""]], [140, width - 140], header=False, label_column=True,
                keep=True).Rows(1).Height = 80


def main():
    for folder in (OUT, FIG, PDF.parent):
        folder.mkdir(parents=True, exist_ok=True)
    tests, gates = run_checks()
    figures = report_diagrams.build(FIG)

    word = win32com.client.DispatchEx("Word.Application")
    try:
        word.Visible = False
        word.DisplayAlerts = 0
        r = Report(word)
        cover(r)
        toc = contents(r)
        selection_phase(r)
        analysis_phase(r, figures)
        requirements(r)
        design_phase(r, figures)
        implementation(r, figures)
        testing(r, tests, gates)
        fill_page_numbers(r, toc)
        properties = r.doc.BuiltInDocumentProperties
        properties("Title").Value = "Vaultline: UCS503 End-Semester Project Report"
        properties("Author").Value = "Ishjaap Singh, Vikramaditya, Sukhansh Mittal"
        r.doc.SaveAs2(str(DOCX), 16)
        r.doc.ExportAsFixedFormat(str(PDF), 17)
        pages = r.doc.ComputeStatistics(2)
        r.doc.Close(False)
    finally:
        word.Quit(False)

    failed = [case for case in tests if case[3] != "Pass"] + [gate for gate in gates if gate[2] != "Pass"]
    print(f"{PDF}\n{pages} pages, {len(tests)} automated tests, {len(failed)} failures")


if __name__ == "__main__":
    main()
