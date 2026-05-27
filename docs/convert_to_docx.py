"""Markdown to DOCX converter for telecom-analysis documents."""

import re
from pathlib import Path
from docx import Document
from docx.shared import Pt, Cm, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn


def set_cell_shading(cell, color_hex):
    """Set cell background color."""
    shading = cell._element.get_or_add_tcPr()
    shading_elem = shading.makeelement(qn('w:shd'), {
        qn('w:val'): 'clear',
        qn('w:color'): 'auto',
        qn('w:fill'): color_hex
    })
    shading.append(shading_elem)


def create_doc():
    """Create a document with default Chinese-friendly styles."""
    doc = Document()
    style = doc.styles['Normal']
    style.font.name = '宋体'
    style.font.size = Pt(11)
    style.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
    style.paragraph_format.space_after = Pt(4)
    style.paragraph_format.line_spacing = 1.25

    for level in range(1, 4):
        h_style = doc.styles[f'Heading {level}']
        h_style.font.name = '黑体'
        h_style.element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')
        h_style.font.color.rgb = RGBColor(0, 0, 0)
        h_style.font.bold = True
        if level == 1:
            h_style.font.size = Pt(18)
        elif level == 2:
            h_style.font.size = Pt(15)
        else:
            h_style.font.size = Pt(13)

    for section in doc.sections:
        section.top_margin = Cm(2.5)
        section.bottom_margin = Cm(2.5)
        section.left_margin = Cm(2.8)
        section.right_margin = Cm(2.8)

    return doc


def parse_table(lines):
    """Parse markdown table lines into rows of cells."""
    rows = []
    for line in lines:
        line = line.strip().strip('|')
        cells = [c.strip() for c in line.split('|')]
        if all(re.match(r'^[-:]+$', c) for c in cells):
            continue
        rows.append(cells)
    return rows


def add_table(doc, rows):
    """Add a formatted table to the document."""
    if not rows or not rows[0]:
        return
    num_cols = len(rows[0])
    table = doc.add_table(rows=len(rows), cols=num_cols, style='Table Grid')
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    for i, row_data in enumerate(rows):
        for j, cell_text in enumerate(row_data):
            if j >= num_cols:
                break
            cell = table.rows[i].cells[j]
            cell.text = ''
            p = cell.paragraphs[0]
            run = p.add_run(cell_text)
            run.font.size = Pt(9.5)
            run.font.name = '宋体'
            run.element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            if i == 0:
                run.bold = True
                set_cell_shading(cell, 'D9E2F3')


def add_code_block(doc, code_lines):
    """Add a code block to the document."""
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.left_indent = Cm(0.5)
    for i, line in enumerate(code_lines):
        run = p.add_run(line)
        run.font.name = 'Consolas'
        run.font.size = Pt(9)
        run.font.color.rgb = RGBColor(30, 30, 30)
        if i < len(code_lines) - 1:
            p.add_run('\n')


def convert_md_to_docx(md_path, docx_path):
    """Convert a markdown file to docx."""
    text = Path(md_path).read_text(encoding='utf-8')
    lines = text.split('\n')

    doc = create_doc()

    # Add title from first heading
    i = 0
    while i < len(lines):
        line = lines[i]

        # Skip empty lines
        if not line.strip():
            i += 1
            continue

        # Horizontal rule
        if re.match(r'^-{3,}$', line.strip()) or re.match(r'^\*{3,}$', line.strip()):
            i += 1
            continue

        # Headings
        m = re.match(r'^(#{1,3})\s+(.*)', line)
        if m:
            level = len(m.group(1))
            heading_text = m.group(2).strip()
            # Clean markdown formatting from heading
            heading_text = re.sub(r'\*\*(.*?)\*\*', r'\1', heading_text)
            doc.add_heading(heading_text, level=level)
            i += 1
            continue

        # Table block
        if '|' in line and i + 1 < len(lines) and '|' in lines[i + 1]:
            table_lines = []
            while i < len(lines) and '|' in lines[i]:
                table_lines.append(lines[i])
                i += 1
            rows = parse_table(table_lines)
            if rows:
                add_table(doc, rows)
            continue

        # Code block
        if line.strip().startswith('```'):
            code_lines = []
            lang = line.strip().lstrip('`').strip()
            i += 1
            while i < len(lines) and not lines[i].strip().startswith('```'):
                code_lines.append(lines[i])
                i += 1
            if code_lines:
                add_code_block(doc, code_lines)
            i += 1  # skip closing ```
            continue

        # Bullet list
        m = re.match(r'^(\s*)[-*]\s+(.*)', line)
        if m:
            indent = len(m.group(1))
            text_content = m.group(2).strip()
            # Clean inline formatting
            text_content = re.sub(r'\*\*(.*?)\*\*', r'\1', text_content)
            text_content = re.sub(r'`(.*?)`', r'\1', text_content)
            p = doc.add_paragraph(style='List Bullet')
            p.text = text_content
            p.paragraph_format.left_indent = Cm(1.0 + indent * 0.3)
            p.paragraph_format.space_after = Pt(2)
            i += 1
            continue

        # Numbered list
        m = re.match(r'^(\s*)\d+\.\s+(.*)', line)
        if m:
            text_content = m.group(2).strip()
            text_content = re.sub(r'\*\*(.*?)\*\*', r'\1', text_content)
            text_content = re.sub(r'`(.*?)`', r'\1', text_content)
            p = doc.add_paragraph(style='List Number')
            p.text = text_content
            p.paragraph_format.space_after = Pt(2)
            i += 1
            continue

        # Normal paragraph
        text_content = line.strip()
        # Clean inline formatting
        text_content = re.sub(r'\*\*(.*?)\*\*', r'\1', text_content)
        text_content = re.sub(r'`(.*?)`', r'\1', text_content)
        text_content = re.sub(r'\[(.*?)\]\(.*?\)', r'\1', text_content)

        if text_content:
            p = doc.add_paragraph(text_content)
            p.paragraph_format.first_line_indent = Cm(0.74)
            p.paragraph_format.space_after = Pt(4)

        i += 1

    Path(docx_path).parent.mkdir(parents=True, exist_ok=True)
    doc.save(docx_path)
    print(f"OK: {docx_path}")


if __name__ == '__main__':
    base = Path(__file__).parent
    convert_md_to_docx(base / '需求规格说明书.md', base / '需求规格说明书.docx')
    convert_md_to_docx(base / '系统设计说明书.md', base / '系统设计说明书.docx')
    print("Done.")
