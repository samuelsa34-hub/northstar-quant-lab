"""Build PDF study guides and a PPTX/PDF deck from repository Markdown sources."""
from pathlib import Path
import re
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor

root = Path(__file__).resolve().parents[1]
out = root / 'outputs' / 'docs'
out.mkdir(parents=True, exist_ok=True)
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name='NorthTitle', fontName='Helvetica-Bold', fontSize=26, leading=31, textColor=colors.HexColor('#10263c'), spaceAfter=15))
styles.add(ParagraphStyle(name='NorthBody', fontName='Helvetica', fontSize=12, leading=18, textColor=colors.HexColor('#24364a'), spaceAfter=12))
def footer(c, d):
    c.setFont('Helvetica', 9)
    c.setFillColor(colors.HexColor('#087c84'))
    c.drawString(40, 25, 'NORTHSTAR QUANT LAB / RESEARCH ONLY')
    c.drawRightString(d.pagesize[0]-40, 25, str(d.page))
def parse(path):
    raw=path.read_text(encoding='utf-8')
    parts=re.split(r'^## ',raw,flags=re.M)
    return parts[0].strip(), [(p.splitlines()[0],p.split('\n',1)[1].strip()) for p in parts[1:]]
def para(s, style='NorthBody'):
    return Paragraph(escape(s.replace('**','')),styles[style])
def make_pdf(path, page_size=A4):
    intro, chapters=parse(path)
    story=[Spacer(1,35),para(intro.splitlines()[0].lstrip('# '),'NorthTitle'),para('Prototype de recherche. Aucun ordre réel.')]
    for title, body in chapters:
        story += [PageBreak(),para(title,'NorthTitle')]
        for line in body.splitlines():
            if line.strip():
                story.append(para(line))
    SimpleDocTemplate(str(out/(path.stem+'.pdf')),pagesize=page_size).build(story,onFirstPage=footer,onLaterPages=footer)
for name in ['01-architecture','02-research','03-agents-live','05-multiasset-options','06-research-agents-risk','07-paper-production-runbook','08-multiagent-master-guide']:
    make_pdf(root/'docs'/f'{name}.md')
deck=root/'docs'/'04-presentation.md'
_, chapters=parse(deck)
prs=Presentation()
prs.slide_width=Inches(13.333)
prs.slide_height=Inches(7.5)
for title,body in chapters:
    slide=prs.slides.add_slide(prs.slide_layouts[6])
    for text,x,y,w,h,size,color in [
        ('NORTHSTAR / QUANT LAB',.6,.4,12,.5,15,'087C84'),
        (title,.6,1.3,12,1.2,34,'10263C'),
        (body,.6,3,12,2.6,25,'24364A'),
        ('Prototype de recherche / Aucun ordre réel',.6,6.6,12,.4,12,'087C84')]:
        box=slide.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h))
        box.text_frame.word_wrap=True
        p=box.text_frame.paragraphs[0]
        p.text=text
        p.font.size=Pt(size)
        p.font.color.rgb=RGBColor.from_string(color)
prs.save(out/'04-presentation.pptx')
make_pdf(deck,landscape(A4))
print('Generated:', ', '.join(p.name for p in sorted(out.iterdir())))
