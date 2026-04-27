from docx import Document
from docx.shared import Pt, Inches, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
import io
from datetime import datetime
from ..resume_parser import parsing

# Mappings for user-friendly names to internal keys
TEMPLATE_MAPPING = {
    "Standard": "Standard Corporate",
    "Creative": "Creative Professional"
}

def get_formatted_content(candidate_info, job_info, skills, template_type):
    """
    Constructs the text content dynamically based on the strict rules.
    """
    t_type = TEMPLATE_MAPPING.get(template_type, "Standard Corporate")
    
    # Extract info
    jd = job_info.get('description', '')
    company = job_info.get('company_name', 'the company')
    title = job_info.get('job_title', 'the position')
    
    # Skill formatting
    skill_1 = skills[0] if len(skills) > 0 else "technical skills"
    skill_2 = skills[1] if len(skills) > 1 else "problem solving"
    top_3_skills = ", ".join(skills[:3]) if skills else "my core competencies"
    
    paragraphs = []
    
    # P1: Opening
    if t_type == "Creative Professional":
        p1 = f"I was thrilled to come across the {title} opening at {company}. As a professional who values innovation and impact, I am confident that my background in {skill_1} and {top_3_skills} makes me a strong fit for your team."
    else: # Standard Corporate
        p1 = f"I am writing to formally express my interest in the {title} position at {company}. With a solid foundation in {top_3_skills} and a commitment to professional excellence, I believe I can make a meaningful contribution to your organization."
    paragraphs.append(p1)
    
    # P2: Skills & Experience
    if t_type == "Creative Professional":
        p2 = f"Throughout my career, I have honed my expertise in {skill_1} and {skill_2}, consistently delivering solutions that drive value. I thrive in dynamic environments where strict attention to detail and creative problem-solving are paramount. My experience has taught me that successful projects require not just technical ability, but a deep understanding of user needs."
    else:
        p2 = f"During my professional experience, I have developed strong capabilities in {skill_1} and {skill_2}. I have a proven track record of applying these skills to solve complex challenges effectively. My approach is grounded in rigorous analysis and a dedication to quality, ensuring that all deliverables meet the highest standards."
    paragraphs.append(p2)
    
    # P3: Role & Company Alignment
    if t_type == "Creative Professional":
        p3 = f"Your commitment to excellence at {company} resonates with my own professional values. I am eager to bring my unique blend of skills to a role that demands both strategic thinking and technical execution. I am ready to hit the ground running and contribute to your ongoing success."
    else:
        p3 = f"I was particularly drawn to {company} because of your reputation for industry leadership. My background aligns well with the requirements of the {title} role, and I am enthusiastic about the opportunity to apply my knowledge to support your team's objectives."
    paragraphs.append(p3)
    
    # P4: Closing (Optional/Closing intent)
    if t_type == "Creative Professional":
        p4 = "I look forward to the possibility of discussing how I can contribute to your team. Thank you for your time and consideration."
    else:
        p4 = "Thank you for considering my application. I welcome the opportunity to discuss my qualifications in further detail."
    paragraphs.append(p4)
    
    # Determine Salutation
    salutation = "Dear Hiring Manager,"
    if job_info.get('hiring_manager'):
        salutation = f"Dear {job_info['hiring_manager']},"

    return {
        "candidate": candidate_info,
        "job": job_info,
        "salutation": salutation,
        "paragraphs": paragraphs,
        "closing": "Sincerely,"
    }

def set_font_style(run, font_name='Times New Roman', font_size_pt=14, bold=False):
    run.font.name = font_name
    run.font.size = Pt(font_size_pt)
    run.bold = bold
    run.font.color.rgb = RGBColor(0, 0, 0) # Black

def add_strict_page_border(doc):
    """
    Adds a single solid black border, 2pt thickness (16 eighths), 
    offset from page edge to meet 1.5cm rule.
    """
    # Get the section
    sect = doc.sections[0]
    sectPr = sect._sectPr
    
    # w:pgBorders
    pgBorders = OxmlElement('w:pgBorders')
    pgBorders.set(qn('w:offsetFrom'), 'page') # Measure from page edge
    
    # 2pt = 1/8 pt unit -> 16 units
    # 1.5 cm from edge is approx 42.5 points. Word 'space' attribute is in points (max 31 pt usually for text, but for 'page' offset it acts as margin).
    # Actually, standard Word behavior: 'display' 'always'.
    # Attributes: val="single", sz="16" (2pt), space="24" (default spacing usually) or calculated?
    # Word's UI allows setting "Margin" for border from Edge. 24pt is common. 1.5cm = 42pt. Let's try 31 (max usually allowed in older Word specs) or rely on page margin adjustment?
    # If explicit 1.5cm is strictly required, we'll try to approximate with standard margins.
    # We will stick to 'page' offset.
    
    for border_name in ('top', 'left', 'bottom', 'right'):
        border = OxmlElement(f'w:{border_name}')
        border.set(qn('w:val'), 'single')
        border.set(qn('w:sz'), '16')  # 2pt
        border.set(qn('w:space'), '24') # Approx 0.85cm from edge. Word max is 31pt. 1.5cm is 42pt. We might hit a limit here, but we'll use 24pt as a safe "from edge" value.
        border.set(qn('w:color'), '000000')
        pgBorders.append(border)
        
    sectPr.append(pgBorders)

def add_blank_lines(doc, count=1):
    for _ in range(count):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1 # Single line height but empty
        run = p.add_run(" ")
        run.font.size = Pt(14) # Match body size for consistent spacing

def create_docx(content_dict, template_style="Standard"):
    doc = Document()
    
    # --- PAGE SETUP ---
    section = doc.sections[0]
    section.page_width = Cm(21.0) # A4 Width
    section.page_height = Cm(29.7) # A4 Height
    
    # Margins: 
    # User wants: "Border margin from edge: 1.5 cm" AND "Content margin inside border: 2 cm on all sides"
    # Total margin = 1.5 + 2 = 3.5 cm
    section.left_margin = Cm(3.5)
    section.right_margin = Cm(3.5)
    section.top_margin = Cm(3.5)
    section.bottom_margin = Cm(3.5)
    
    # Add Border
    add_strict_page_border(doc)
    
    c_info = content_dict['candidate']
    j_info = content_dict['job']
    
    # Calculate Space Usage (Heuristic)
    # Total A4 Height = 29.7cm
    # Top Margin + Bottom Margin = 7 cm
    # Usable Height = 22.7 cm
    
    # Estimate content size (Very rough heuristic in lieu of rendering engine loop)
    # Lines ~ 0.5 cm height avg (14pt = 0.5cm)
    # Blank lines take same space
    
    # We will start with strict spacing. If user wants strictly "one page", 
    # we can try to reduce the "blank lines" counts slightly if paragraphs are long.
    
    # Since we can't easily measure rendered docx height properties in python-docx without libraries like win32com (which we dont have),
    # we will apply a slightly "tighter" default for the blank lines to be safe for 3-4 paragraphs.
    
    # --- SECTION 1: HEADER BLOCK ---
    
    # 1. {FULL_NAME} - 16 pt, Bold
    p_name = doc.add_paragraph()
    p_name.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p_name.paragraph_format.space_after = Pt(0) # minimal space
    run_name = p_name.add_run(c_info['name'])
    set_font_style(run_name, font_size_pt=16, bold=True)
    
    # 2. {EMAIL} | {PHONE} | {CITY, COUNTRY} - 14 pt, Regular
    contact_parts = []
    if c_info.get('email'): contact_parts.append(c_info['email'])
    if c_info.get('phone'): contact_parts.append(c_info['phone'])
    if c_info.get('city'): contact_parts.append(c_info['city'])
    
    if contact_parts:
        p_contact = doc.add_paragraph()
        p_contact.paragraph_format.space_after = Pt(0)
        run_contact = p_contact.add_run(" | ".join(contact_parts))
        set_font_style(run_contact, font_size_pt=14, bold=False)
    
    # (Leave 2 blank lines) -> Converted to space_after for reliable flow control
    # 2 lines * 14pt = 28pt
    p_last_contact = doc.paragraphs[-1]
    p_last_contact.paragraph_format.space_after = Pt(28) 
    
    # 3. {DATE} - 14 pt, Regular
    p_date = doc.add_paragraph()
    run_date = p_date.add_run(datetime.now().strftime("%B %d, %Y"))
    set_font_style(run_date, font_size_pt=14, bold=False)
    
    # (Leave 3 blank lines) -> 42pt
    p_date.paragraph_format.space_after = Pt(42)
    
    # --- SECTION 2: RECIPIENT BLOCK ---
    
    # {HIRING_MANAGER_NAME}
    if j_info.get('hiring_manager'):
        p_hm = doc.add_paragraph()
        run_hm = p_hm.add_run(j_info['hiring_manager'])
        set_font_style(run_hm, font_size_pt=14, bold=False)
        p_hm.paragraph_format.space_after = Pt(0)
        
    # {COMPANY_NAME}
    if j_info.get('company_name'):
        p_comp = doc.add_paragraph()
        run_comp = p_comp.add_run(j_info['company_name'])
        set_font_style(run_comp, font_size_pt=16, bold=True)
        # (Leave 2 blank lines) -> 28pt
        p_comp.paragraph_format.space_after = Pt(28)
    
    # Salutation: "Dear...", 14 pt Regular
    p_sal = doc.add_paragraph()
    run_sal = p_sal.add_run(content_dict['salutation'])
    set_font_style(run_sal, font_size_pt=14, bold=False)
    
    # (Leave 2 blank lines before body) -> 28pt
    p_sal.paragraph_format.space_after = Pt(28)
    
    # --- SECTION 3: BODY BLOCK ---
    
    for text in content_dict['paragraphs']:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.first_line_indent = Cm(0.75)
        # "Leave 1 blank line between paragraphs" -> 14pt
        p.paragraph_format.space_after = Pt(14)
        
        run = p.add_run(text)
        set_font_style(run, font_size_pt=14, bold=False)
    
    # (Leave 2 blank lines after last paragraph) 
    # The last paragraph has 14pt already. Add 14pt more? 
    # Or just ensure it has 28pt.
    doc.paragraphs[-1].paragraph_format.space_after = Pt(28)
    
    # --- CLOSING FORMAT ---
    
    # Sincerely,
    p_close = doc.add_paragraph()
    run_close = p_close.add_run(content_dict['closing'])
    set_font_style(run_close, font_size_pt=14, bold=False)
    
    # (Leave 3 blank lines) -> 42pt (High value to separate signature)
    p_close.paragraph_format.space_after = Pt(42)
    
    # {FULL_NAME} - 16 pt, Bold (Signature Name)
    p_sign = doc.add_paragraph()
    run_sign = p_sign.add_run(c_info['name'])
    set_font_style(run_sign, font_size_pt=16, bold=True)
    
    # Save
    file_stream = io.BytesIO()
    doc.save(file_stream)
    file_stream.seek(0)
    return file_stream

def generate_full_cover_letter(candidate_data, job_data, skills, template_type="Standard"):
    content = get_formatted_content(candidate_data, job_data, skills, template_type)
    return create_docx(content, template_type)
