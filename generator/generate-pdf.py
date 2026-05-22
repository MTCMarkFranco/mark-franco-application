"""
Generate Resume.pdf from docs/Resume.md.

Color palette is matched to the GitHub-style theme used in docs/index.html
so the PDF and the rendered web/markdown view share the same visual identity.
"""

import re
from pathlib import Path
from fpdf import FPDF

ROOT = Path(__file__).resolve().parent.parent
MD = ROOT / "docs" / "Resume.md"
OUT = ROOT / "docs" / "Mark-Franco.pdf"
FONTS = Path(r"C:\Windows\Fonts")

# ── GitHub-style palette (matches docs/index.html) ──────────────────────
HERO_DARK     = (13, 17, 23)        # --dark   #0d1117
HERO_TEXT     = (240, 246, 252)     # --light  #f0f6fc
HERO_MUTED    = (139, 148, 158)     # --muted  #8b949e
BLUE          = (88, 166, 255)      # --blue   #58a6ff
GREEN         = (63, 185, 80)       # --green  #3fb950
ORANGE        = (247, 129, 102)     # --orange #f78166
PURPLE        = (188, 140, 255)     # --purple #bc8cff
PAGE_BG       = (255, 255, 255)
BODY_BG       = (246, 248, 250)     # --body-bg #f6f8fa
BORDER        = (208, 215, 222)     # #d0d7de
TEXT          = (36, 41, 47)        # --text #24292f
TEXT_SECONDARY = (87, 96, 106)      # --text-secondary #57606a
TABLE_HEAD_BG = (246, 248, 250)
TABLE_ALT_BG  = (250, 251, 252)

NAME = "Mark Franco"
LOC  = "Toronto, Ontario, Canada"
PHONE = "416-557-7418"
EMAIL = "codecentre@hotmail.com"
LINKEDIN_URL = "https://www.linkedin.com/in/codecentre/"
GITHUB_URL = "https://github.com/MTCMarkFranco"
MEDIUM_URL = "https://medium.com/@codecentre76"
REPO_URL = "https://github.com/MTCMarkFranco/mark-franco-application"


def strip_emojis(text: str) -> str:
    return re.sub(r"[\U00010000-\U0010ffff]", "", text)


def strip_md(text: str) -> str:
    text = re.sub(r"\*\*(.+?)\*\*", r"\1", text)
    text = re.sub(r"\*(.+?)\*", r"\1", text)
    text = re.sub(r"\[(.+?)\]\(.+?\)", r"\1", text)
    return strip_emojis(text).strip()


class ResumePDF(FPDF):
    def __init__(self):
        super().__init__(format="letter")
        self.set_auto_page_break(auto=True, margin=18)
        self.add_font("SegoeUI",   "",  str(FONTS / "segoeui.ttf"))
        self.add_font("SegoeUI",   "B", str(FONTS / "segoeuib.ttf"))
        self.add_font("SegoeUI",   "I", str(FONTS / "segoeuii.ttf"))
        self.add_font("SegoeUISB", "",  str(FONTS / "seguisb.ttf"))

    def header(self):
        pass

    def footer(self):
        self.set_y(-13)
        self.set_font("SegoeUI", "", 8)
        self.set_text_color(*TEXT_SECONDARY)
        self.cell(0, 8, f"{NAME}  |  {REPO_URL}  |  Page {self.page_no()}", align="C")

    def section_divider(self):
        self.set_draw_color(*BORDER)
        self.set_line_width(0.3)
        self.line(self.l_margin, self.get_y(), self.w - self.r_margin, self.get_y())
        self.ln(4)

    def ensure_space(self, mm):
        if self.get_y() + mm > self.h - self.b_margin:
            self.add_page()


def parse_markdown(md_text: str):
    lines = md_text.split("\n")
    sections = []
    i = 0
    while i < len(lines):
        s = lines[i].rstrip()
        sl = s.strip()
        if sl.startswith("# ") and not sl.startswith("## "):
            sections.append({"type": "h1", "text": sl[2:].strip()})
            i += 1; continue
        if sl.startswith("## "):
            sections.append({"type": "h2", "text": sl[3:].strip()})
            i += 1; continue
        if sl.startswith("### "):
            sections.append({"type": "h3", "text": sl[4:].strip()})
            i += 1; continue
        if sl.startswith("#### "):
            sections.append({"type": "h4", "text": sl[5:].strip()})
            i += 1; continue
        if sl.startswith("---"):
            sections.append({"type": "hr"})
            i += 1; continue
        if sl.startswith("|"):
            tlines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                tlines.append(lines[i].strip())
                i += 1
            rows = []
            for tl in tlines:
                if re.match(r"^\|[\s\-:|]+\|$", tl):
                    continue
                rows.append([c.strip() for c in tl.split("|")[1:-1]])
            sections.append({"type": "table", "rows": rows})
            continue
        if sl.startswith("- "):
            items = []
            while i < len(lines) and lines[i].strip().startswith("- "):
                items.append(lines[i].strip()[2:].strip())
                i += 1
            sections.append({"type": "bullets", "items": items})
            continue
        if sl:
            plines = [sl]
            i += 1
            while i < len(lines):
                ns = lines[i].strip()
                if not ns or ns.startswith(("#", "|", "- ", "---")):
                    break
                plines.append(ns)
                i += 1
            sections.append({"type": "p", "text": " ".join(plines)})
            continue
        i += 1
    return sections


def render_hero(pdf: ResumePDF):
    # Dark hero band
    pdf.set_fill_color(*HERO_DARK)
    pdf.rect(0, 0, pdf.w, 54, "F")
    # Name
    pdf.set_y(11)
    pdf.set_font("SegoeUISB", "", 26)
    pdf.set_text_color(*HERO_TEXT)
    pdf.cell(0, 11, NAME, align="C", new_x="LMARGIN", new_y="NEXT")
    # Subtitle
    pdf.set_font("SegoeUI", "", 11)
    pdf.set_text_color(*HERO_MUTED)
    pdf.cell(0, 6, "Principal Solution Engineer  -  Microsoft Innovation Hub",
             align="C", new_x="LMARGIN", new_y="NEXT")
    # Location + contact
    pdf.set_font("SegoeUI", "", 9)
    pdf.cell(0, 5, LOC, align="C", new_x="LMARGIN", new_y="NEXT")
    # Phone + email row
    pdf.set_font("SegoeUI", "", 9)
    pdf.set_text_color(*BLUE)
    contact = f"{PHONE}     {EMAIL}"
    tw = pdf.get_string_width(contact) + 4
    pdf.set_x((pdf.w - tw) / 2)
    pdf.write(5, PHONE, f"tel:+1{PHONE.replace('-', '')}")
    pdf.set_text_color(*HERO_MUTED)
    pdf.write(5, "     ")
    pdf.set_text_color(*BLUE)
    pdf.write(5, EMAIL, f"mailto:{EMAIL}")
    pdf.ln(5)
    # Links row
    pdf.set_font("SegoeUI", "", 9)
    pdf.set_text_color(*BLUE)
    label = "LinkedIn  -  GitHub  -  Medium"
    tw = pdf.get_string_width(label) + 4
    pdf.set_x((pdf.w - tw) / 2)
    pdf.write(5, "LinkedIn", LINKEDIN_URL)
    pdf.set_text_color(*HERO_MUTED)
    pdf.write(5, "  -  ")
    pdf.set_text_color(*BLUE)
    pdf.write(5, "GitHub", GITHUB_URL)
    pdf.set_text_color(*HERO_MUTED)
    pdf.write(5, "  -  ")
    pdf.set_text_color(*BLUE)
    pdf.write(5, "Medium", MEDIUM_URL)
    pdf.ln(14)


def render(sections, pdf: ResumePDF):
    skip_first_h1 = True
    for sec in sections:
        t = sec["type"]

        if t == "h1":
            if skip_first_h1:
                skip_first_h1 = False
                continue
            text = strip_md(sec["text"])
            if NAME.upper() in text.upper():
                continue  # already in hero
            pdf.ensure_space(16)
            pdf.ln(2)
            pdf.set_font("SegoeUISB", "", 18)
            pdf.set_text_color(*TEXT)
            pdf.cell(0, 10, text, new_x="LMARGIN", new_y="NEXT")
            pdf.ln(1)
            continue

        if t == "h2":
            text = strip_md(sec["text"])
            pdf.ensure_space(18)
            pdf.ln(2)
            pdf.set_font("SegoeUISB", "", 14)
            pdf.set_text_color(*TEXT)
            pdf.cell(0, 8, text, new_x="LMARGIN", new_y="NEXT")
            # Blue accent line
            pdf.set_draw_color(*BLUE)
            pdf.set_line_width(0.6)
            y = pdf.get_y()
            pdf.line(pdf.l_margin, y, pdf.l_margin + 30, y)
            pdf.set_draw_color(*BORDER)
            pdf.set_line_width(0.2)
            pdf.line(pdf.l_margin + 30, y, pdf.w - pdf.r_margin, y)
            pdf.ln(4)
            continue

        if t == "h3":
            text = strip_md(sec["text"])
            pdf.ensure_space(12)
            pdf.ln(1)
            pdf.set_font("SegoeUISB", "", 11.5)
            pdf.set_text_color(*TEXT)
            pdf.cell(0, 7, text, new_x="LMARGIN", new_y="NEXT")
            pdf.ln(0.5)
            continue

        if t == "h4":
            text = strip_md(sec["text"])
            pdf.ensure_space(10)
            pdf.set_font("SegoeUISB", "", 10.5)
            pdf.set_text_color(*TEXT_SECONDARY)
            pdf.cell(0, 6, text, new_x="LMARGIN", new_y="NEXT")
            continue

        if t == "hr":
            pdf.ln(2)
            pdf.section_divider()
            continue

        if t == "p":
            txt = strip_md(sec["text"])
            if not txt:
                continue
            # Skip contact-info paragraphs (already in hero)
            low = txt.lower()
            if ("linkedin.com/in/codecentre" in low
                    or "codecentre@hotmail.com" in low
                    or "416-557-7418" in low):
                continue
            pdf.ensure_space(8)
            pdf.set_font("SegoeUI", "", 9.8)
            pdf.set_text_color(*TEXT_SECONDARY)
            pdf.multi_cell(0, 5, txt)
            pdf.ln(1.5)
            continue

        if t == "bullets":
            for item in sec["items"]:
                pdf.ensure_space(7)
                pdf.set_x(pdf.l_margin + 2)
                pdf.set_font("SegoeUI", "", 10)
                pdf.set_text_color(*BLUE)
                pdf.cell(5, 5, "\u2022", align="C")
                pdf.set_text_color(*TEXT)
                pdf.set_font("SegoeUI", "", 9.8)
                x = pdf.l_margin + 7
                pdf.set_x(x)
                pdf.multi_cell(pdf.w - pdf.r_margin - x, 5, strip_md(item))
                pdf.ln(0.5)
            pdf.ln(1.5)
            continue

        if t == "table":
            rows = sec["rows"]
            if not rows:
                continue
            pdf.ensure_space(14)
            n = len(rows[0])
            tw = pdf.w - pdf.l_margin - pdf.r_margin
            if n == 2:
                cw = [tw * 0.33, tw * 0.67]
            elif n == 3:
                cw = [tw * 0.24, tw * 0.46, tw * 0.30]
            else:
                cw = [tw / n] * n

            # Header
            pdf.set_fill_color(*TABLE_HEAD_BG)
            pdf.set_text_color(*TEXT_SECONDARY)
            pdf.set_font("SegoeUISB", "", 8.5)
            x0 = pdf.l_margin
            y0 = pdf.get_y()
            # Header background
            pdf.rect(x0, y0, tw, 7, "F")
            for j, cell in enumerate(rows[0]):
                w = cw[j]
                pdf.set_xy(x0, y0)
                pdf.cell(w, 7, " " + strip_md(cell).upper())
                x0 += w
            # Top + bottom border for header
            pdf.set_draw_color(*BORDER)
            pdf.set_line_width(0.2)
            pdf.line(pdf.l_margin, y0, pdf.l_margin + tw, y0)
            pdf.line(pdf.l_margin, y0 + 7, pdf.l_margin + tw, y0 + 7)
            pdf.set_xy(pdf.l_margin, y0 + 7)

            # Rows
            for ri, row in enumerate(rows[1:]):
                pdf.set_font("SegoeUI", "", 9)
                # Estimate row height (multi-line aware)
                row_h = 6
                for j, cell in enumerate(row):
                    w = cw[j] if j < len(cw) else cw[-1]
                    txt = strip_md(cell)
                    # rough wrap calc
                    lines_needed = max(1, len(pdf.multi_cell(w - 2, 5, txt, split_only=True)))
                    row_h = max(row_h, lines_needed * 5 + 2)
                if pdf.get_y() + row_h > pdf.h - pdf.b_margin:
                    pdf.add_page()
                yr = pdf.get_y()
                # Alternate row background
                if ri % 2 == 1:
                    pdf.set_fill_color(*TABLE_ALT_BG)
                    pdf.rect(pdf.l_margin, yr, tw, row_h, "F")
                x = pdf.l_margin
                for j, cell in enumerate(row):
                    w = cw[j] if j < len(cw) else cw[-1]
                    txt = strip_md(cell)
                    bold = "**" in cell or (j == 0 and n == 2)
                    pdf.set_font("SegoeUISB" if bold else "SegoeUI", "", 9)
                    pdf.set_text_color(*TEXT if bold else TEXT_SECONDARY)
                    pdf.set_xy(x + 1, yr + 1)
                    pdf.multi_cell(w - 2, 5, txt)
                    x += w
                # Row bottom border
                pdf.set_draw_color(*BORDER)
                pdf.set_line_width(0.15)
                pdf.line(pdf.l_margin, yr + row_h, pdf.l_margin + tw, yr + row_h)
                pdf.set_xy(pdf.l_margin, yr + row_h)
            pdf.ln(3)
            continue


def main():
    md_text = MD.read_text(encoding="utf-8")
    sections = parse_markdown(md_text)
    pdf = ResumePDF()
    pdf.add_page()
    render_hero(pdf)
    render(sections, pdf)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    pdf.output(str(OUT))
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    main()
