"""
Generate CI2000 Learning Objectives Word Document
with Course Outcomes vs Learning Objectives mapping
"""

import json
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
import os

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
BLUEPRINT_PATH = os.path.join(SCRIPT_DIR, 'blueprint.json')
OUTPUT_PATH = os.path.join(SCRIPT_DIR, 'CI2000_Learning_Objectives.docx')

# UMA colors
NAVY = RGBColor(0x1D, 0x3D, 0x6E)
BLUE = RGBColor(0x1D, 0x6B, 0xA6)
TEAL = RGBColor(0x00, 0xB4, 0xD8)
DARK_GRAY = RGBColor(0x33, 0x33, 0x33)
LIGHT_GRAY = RGBColor(0xF5, 0xF5, 0xF5)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

def set_cell_shading(cell, color_hex):
    """Set cell background color."""
    shading = cell._tc.get_or_add_tcPr()
    shading_elem = shading.makeelement(qn('w:shd'), {
        qn('w:val'): 'clear',
        qn('w:color'): 'auto',
        qn('w:fill'): color_hex
    })
    shading.append(shading_elem)

def add_formatted_paragraph(doc, text, style_name='Normal', bold=False, color=None, size=None, alignment=None, space_after=None, space_before=None):
    """Add a formatted paragraph."""
    p = doc.add_paragraph()
    if alignment:
        p.alignment = alignment
    run = p.add_run(text)
    run.bold = bold
    if color:
        run.font.color.rgb = color
    if size:
        run.font.size = Pt(size)
    if space_after is not None:
        p.paragraph_format.space_after = Pt(space_after)
    if space_before is not None:
        p.paragraph_format.space_before = Pt(space_before)
    return p

def main():
    with open(BLUEPRINT_PATH, 'r', encoding='utf-8') as f:
        blueprint = json.load(f)

    doc = Document()

    # Page margins
    for section in doc.sections:
        section.top_margin = Cm(2)
        section.bottom_margin = Cm(2)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(2.5)

    # Default font
    style = doc.styles['Normal']
    font = style.font
    font.name = 'Calibri'
    font.size = Pt(11)
    font.color.rgb = DARK_GRAY

    # ============================================================
    # TITLE PAGE
    # ============================================================
    for _ in range(4):
        doc.add_paragraph()

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('CI2000 - Computer Fundamentals')
    run.bold = True
    run.font.size = Pt(28)
    run.font.color.rgb = NAVY

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('Learning Objectives & Course Outcomes Alignment')
    run.font.size = Pt(16)
    run.font.color.rgb = BLUE

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(24)
    run = p.add_run('Desktop Computing & Microsoft Office for Healthcare Professionals')
    run.font.size = Pt(12)
    run.font.color.rgb = DARK_GRAY

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(36)
    run = p.add_run('Ultimate Medical Academy')
    run.bold = True
    run.font.size = Pt(14)
    run.font.color.rgb = NAVY

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run('5 Weeks | 15 Lessons | 20 Learning Objectives | 1000 Total Points')
    run.font.size = Pt(11)
    run.font.color.rgb = DARK_GRAY

    doc.add_page_break()

    # ============================================================
    # SECTION 1: COURSE-LEVEL OUTCOMES
    # ============================================================
    add_formatted_paragraph(doc, 'Course-Level Outcomes (COs)', bold=True, color=NAVY, size=18, space_after=12)

    add_formatted_paragraph(doc, 'Upon successful completion of CI2000, students will be able to:', size=11, space_after=8)

    outcomes = blueprint['courseStructure']['learningOutcomes']
    for outcome in outcomes:
        p = doc.add_paragraph(style='List Bullet')
        # Split CO tag from text
        if ':' in outcome:
            tag, text = outcome.split(':', 1)
            run = p.add_run(tag + ':')
            run.bold = True
            run.font.color.rgb = BLUE
            run2 = p.add_run(text)
            run2.font.color.rgb = DARK_GRAY
        else:
            p.add_run(outcome)

    doc.add_paragraph()

    # ============================================================
    # SECTION 2: COURSE OUTCOMES vs LEARNING OBJECTIVES MATRIX
    # ============================================================
    add_formatted_paragraph(doc, 'Course Outcomes vs. Learning Objectives Alignment Matrix', bold=True, color=NAVY, size=18, space_after=12)

    add_formatted_paragraph(doc, 'This matrix maps each Course Outcome (CO) to the specific lesson-level learning objectives where it is addressed.', size=11, space_after=12)

    alignment = blueprint.get('objectiveAlignmentMatrix', {})
    modules = blueprint['courseStructure']['modules']

    # Build a lookup for lesson objectives
    lesson_lookup = {}
    for module in modules:
        for lesson in module.get('lessons', []):
            lesson_lookup[lesson['id']] = {
                'title': lesson['title'],
                'weekNumber': module['weekNumber'],
                'objectives': lesson.get('learningObjectives', [])
            }

    for co_key in ['CO-1', 'CO-2', 'CO-3', 'CO-4', 'CO-5', 'CO-6', 'CO-7']:
        co_data = alignment.get(co_key, {})
        co_text = co_data.get('text', '')
        co_lessons = co_data.get('lessons', [])
        co_coverage = co_data.get('coverage', '')

        # CO Header
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(16)
        p.paragraph_format.space_after = Pt(4)
        run = p.add_run(f'{co_key}: {co_text}')
        run.bold = True
        run.font.size = Pt(13)
        run.font.color.rgb = NAVY

        # Coverage note
        if co_coverage:
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(8)
            run = p.add_run('Coverage: ')
            run.bold = True
            run.font.size = Pt(10)
            run.font.color.rgb = BLUE
            run2 = p.add_run(co_coverage)
            run2.font.size = Pt(10)
            run2.font.color.rgb = DARK_GRAY
            run2.italic = True

        # Table of lessons and objectives for this CO
        table = doc.add_table(rows=1, cols=3)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.style = 'Table Grid'

        # Header row
        hdr_cells = table.rows[0].cells
        headers = ['Week', 'Lesson', 'Learning Objectives']
        widths = [Cm(1.5), Cm(4.5), Cm(10)]
        for i, (hdr_text, width) in enumerate(zip(headers, widths)):
            hdr_cells[i].width = width
            set_cell_shading(hdr_cells[i], '1D3D6E')
            p = hdr_cells[i].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(hdr_text)
            run.bold = True
            run.font.size = Pt(10)
            run.font.color.rgb = WHITE

        for lesson_id in co_lessons:
            info = lesson_lookup.get(lesson_id, {})
            if not info:
                continue

            # Filter objectives that reference this CO
            matching_objs = []
            for obj in info.get('objectives', []):
                if co_key in obj:
                    matching_objs.append(obj)

            if not matching_objs:
                # Include all objectives if none explicitly tagged
                matching_objs = info.get('objectives', [])

            row_cells = table.add_row().cells
            row_cells[0].width = Cm(1.5)
            row_cells[1].width = Cm(4.5)
            row_cells[2].width = Cm(10)

            # Week number
            p = row_cells[0].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            run = p.add_run(str(info.get('weekNumber', '')))
            run.font.size = Pt(10)
            run.bold = True

            # Lesson title
            p = row_cells[1].paragraphs[0]
            run = p.add_run(info.get('title', lesson_id))
            run.font.size = Pt(10)
            run.bold = True

            # Objectives
            for j, obj in enumerate(matching_objs):
                if j == 0:
                    p = row_cells[2].paragraphs[0]
                else:
                    p = row_cells[2].add_paragraph()
                p.paragraph_format.space_after = Pt(2)
                run = p.add_run(f'• {obj}')
                run.font.size = Pt(9)

        doc.add_paragraph()

    doc.add_page_break()

    # ============================================================
    # SECTION 3: WEEKLY LEARNING OBJECTIVES BREAKDOWN
    # ============================================================
    add_formatted_paragraph(doc, 'Weekly Learning Objectives Breakdown', bold=True, color=NAVY, size=18, space_after=12)

    for module in modules:
        week_num = module['weekNumber']
        unit_title = module['title']
        unit_subtitle = module.get('subtitle', '')

        # Week header
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(20)
        p.paragraph_format.space_after = Pt(4)
        run = p.add_run(f'Week {week_num}: {unit_title}')
        run.bold = True
        run.font.size = Pt(16)
        run.font.color.rgb = NAVY

        if unit_subtitle:
            p = doc.add_paragraph()
            p.paragraph_format.space_after = Pt(8)
            run = p.add_run(unit_subtitle)
            run.italic = True
            run.font.size = Pt(11)
            run.font.color.rgb = BLUE

        # Unit-level objectives
        unit_objs = module.get('learningObjectives', [])
        if unit_objs:
            add_formatted_paragraph(doc, 'Unit Learning Objectives:', bold=True, color=DARK_GRAY, size=12, space_after=4)
            for obj in unit_objs:
                p = doc.add_paragraph(style='List Bullet')
                if ':' in obj:
                    tag, text = obj.split(':', 1)
                    run = p.add_run(tag + ':')
                    run.bold = True
                    run.font.color.rgb = BLUE
                    run.font.size = Pt(10)
                    run2 = p.add_run(text)
                    run2.font.size = Pt(10)
                else:
                    run = p.add_run(obj)
                    run.font.size = Pt(10)

        doc.add_paragraph()

        # Lesson-level objectives
        for lesson in module.get('lessons', []):
            lesson_title = lesson['title']
            lesson_subtitle = lesson.get('subtitle', '')

            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(2)
            run = p.add_run(f'{lesson["id"].upper()}: {lesson_title}')
            run.bold = True
            run.font.size = Pt(12)
            run.font.color.rgb = BLUE

            if lesson_subtitle:
                p = doc.add_paragraph()
                p.paragraph_format.space_after = Pt(6)
                run = p.add_run(lesson_subtitle)
                run.italic = True
                run.font.size = Pt(10)
                run.font.color.rgb = DARK_GRAY

            for obj in lesson.get('learningObjectives', []):
                p = doc.add_paragraph(style='List Bullet')
                p.paragraph_format.space_after = Pt(2)
                run = p.add_run(obj)
                run.font.size = Pt(10)

        # Weekly assessment summary
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(12)
        run = p.add_run(f'Week {week_num} Assessments:')
        run.bold = True
        run.font.size = Pt(11)
        run.font.color.rgb = NAVY

        # Lesson assessments
        for lesson in module.get('lessons', []):
            assessment = lesson.get('assessment', {})
            if assessment:
                p = doc.add_paragraph(style='List Bullet')
                run = p.add_run(f'{assessment.get("title", "")} ({assessment.get("points", 0)} pts)')
                run.font.size = Pt(10)

        # Discussion
        disc = module.get('weeklyDiscussion', {})
        if disc:
            p = doc.add_paragraph(style='List Bullet')
            run = p.add_run(f'{disc.get("title", "")} ({disc.get("points", 0)} pts)')
            run.font.size = Pt(10)

        # Assignment
        assign = module.get('weeklyAssignment', {})
        if assign:
            p = doc.add_paragraph(style='List Bullet')
            run = p.add_run(f'{assign.get("title", "")} ({assign.get("points", 0)} pts)')
            run.font.size = Pt(10)

        # Page break between weeks (except last)
        if week_num < 5:
            doc.add_page_break()

    # ============================================================
    # SECTION 4: SUMMARY TABLE - CO Coverage by Week
    # ============================================================
    doc.add_page_break()
    add_formatted_paragraph(doc, 'Course Outcome Coverage Summary', bold=True, color=NAVY, size=18, space_after=12)

    add_formatted_paragraph(doc, 'The following table shows which Course Outcomes are addressed each week:', size=11, space_after=12)

    # Create the summary table
    co_keys = ['CO-1', 'CO-2', 'CO-3', 'CO-4', 'CO-5', 'CO-6', 'CO-7']
    table = doc.add_table(rows=1 + len(co_keys), cols=7)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = 'Table Grid'

    # Header row
    headers = ['Course Outcome', 'Description', 'Wk 1', 'Wk 2', 'Wk 3', 'Wk 4', 'Wk 5']
    hdr_cells = table.rows[0].cells
    for i, h in enumerate(headers):
        set_cell_shading(hdr_cells[i], '1D3D6E')
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(h)
        run.bold = True
        run.font.size = Pt(9)
        run.font.color.rgb = WHITE

    # Build week mapping from lesson IDs
    lesson_to_week = {}
    for module in modules:
        for lesson in module.get('lessons', []):
            lesson_to_week[lesson['id']] = module['weekNumber']

    for row_idx, co_key in enumerate(co_keys):
        co_data = alignment.get(co_key, {})
        co_text = co_data.get('text', '')
        co_lessons = co_data.get('lessons', [])

        # Which weeks are covered
        weeks_covered = set()
        for lid in co_lessons:
            wk = lesson_to_week.get(lid)
            if wk:
                weeks_covered.add(wk)

        row_cells = table.rows[row_idx + 1].cells

        # CO key
        p = row_cells[0].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(co_key)
        run.bold = True
        run.font.size = Pt(9)
        run.font.color.rgb = NAVY

        # Description
        p = row_cells[1].paragraphs[0]
        run = p.add_run(co_text)
        run.font.size = Pt(9)

        # Week columns
        for wk in range(1, 6):
            p = row_cells[wk + 1].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            if wk in weeks_covered:
                run = p.add_run('\u2713')  # checkmark
                run.bold = True
                run.font.size = Pt(12)
                run.font.color.rgb = RGBColor(0x00, 0x80, 0x00)
                set_cell_shading(row_cells[wk + 1], 'E8F5E9')
            else:
                run = p.add_run('\u2014')  # em dash
                run.font.size = Pt(10)
                run.font.color.rgb = RGBColor(0xCC, 0xCC, 0xCC)

    doc.save(OUTPUT_PATH)
    print(f'Generated: {OUTPUT_PATH}')

if __name__ == '__main__':
    main()
