"""Generate the desktop curriculum and a research presentation from source."""
from pathlib import Path
from xml.sax.saxutils import escape
import json
import re
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from quantlab.courses import COURSES, OPTION_COURSES, lesson
from quantlab.hull_lessons import LESSONS, advanced_lesson

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'outputs'/'docs'
OUT.mkdir(parents=True,exist_ok=True)
font='Helvetica'; bold='Helvetica-Bold'
fonts=Path('/usr/share/fonts/truetype/dejavu')
if (fonts/'DejaVuSans.ttf').is_file():
    pdfmetrics.registerFont(TTFont('NorthstarRegular',str(fonts/'DejaVuSans.ttf')))
    pdfmetrics.registerFont(TTFont('NorthstarBold',str(fonts/'DejaVuSans-Bold.ttf')))
    font='NorthstarRegular'; bold='NorthstarBold'
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='CoverN',fontName=bold,fontSize=28,leading=34,textColor=colors.HexColor('#11273d'),spaceAfter=24))
styles.add(ParagraphStyle(name='TitleN',fontName=bold,fontSize=20,leading=26,textColor=colors.HexColor('#087c84'),spaceAfter=16))
styles.add(ParagraphStyle(name='BodyN',fontName=font,fontSize=11,leading=16,textColor=colors.HexColor('#24364a'),spaceAfter=8))
def p(s,style='BodyN'):
    return Paragraph(escape(s).replace('\n','<br/>'),styles[style])
def footer(c,d):
    c.setFont(font,8); c.setFillColor(colors.HexColor('#087c84'))
    c.drawString(40,25,'NORTHSTAR QUANT LAB / SAMUEL SAINT-AIME / RESEARCH ONLY')
    c.drawRightString(d.pagesize[0]-40,25,str(d.page))
def book(stem,title,items,reference):
    (OUT/(stem+'.md')).write_text('# '+title+'\n\n'+reference+'\n\n'+'\n\n'.join('## '+name+'\n\n'+body for name,body in items)+'\n',encoding='utf-8')
    story=[Spacer(1,80),p('NORTHSTAR QUANT LAB','CoverN'),p(title,'TitleN'),p('Samuel Saint-Aimé | Independent research portfolio'),p(reference),p('Données et prix synthétiques. Aucun ordre réel.')]
    for name,body in items:
        story.extend([PageBreak(),p(name,'TitleN')])
        story.extend(p(line) for line in body.splitlines() if line.strip())
    SimpleDocTemplate(str(OUT/(stem+'.pdf')),pagesize=A4,leftMargin=48,rightMargin=48,topMargin=50,bottomMargin=50).build(story,onFirstPage=footer,onLaterPages=footer)
book('Northstar_Strategy_Course','Trading strategies / 49 lessons',[(x,lesson(x)) for x in [*COURSES,*OPTION_COURSES]],'Reference: Kakushadze and Serur, 151 Trading Strategies, SSRN 3247865. Original educational summaries.')
book('Northstar_Derivatives_Course','Advanced derivatives / 13 lessons',[(x,advanced_lesson(x)) for x in LESSONS],'Reference: John C. Hull, Options, Futures, and Other Derivatives. Original educational summaries.')
raw=(ROOT/'docs'/'ADVANCED_MATH.md').read_text(encoding='utf-8')
chapters=re.split(r'^## ',raw,flags=re.M)[1:]
items=[(x.splitlines()[0],'\n'.join(x.splitlines()[1:]).strip()) for x in chapters]
book('Northstar_Mathematical_Research','Mathematical finance / research notes',items,'Eight numerical research experiments. Academic references accompany each chapter.')
prs=Presentation(); prs.slide_width=Inches(13.333); prs.slide_height=Inches(7.5)
sections=[
('Northstar Quant Lab','Samuel Saint-Aimé | Independent research portfolio\nQuantitative finance, derivatives, Python'),
('Architecture','Three Python packages: northstar, quantlab, research_math.\nData → signals → backtests → risk → research reports.'),
('Systematic trading','24 signals and allocations, including 18 price-only experiments.\nMomentum, pairs, statistical arbitrage, KNN and carry.'),
('Pricing and structures','Black-Scholes-Merton, CRR, Monte Carlo, Greeks and 25 option structures.'),
('Advanced derivatives','13 calculators: Black-76, Bachelier, exotic options, rates, credit and dynamic hedging.'),
('Robust pricing','Martingale optimal transport: model-dependent exotic pricing uncertainty and finite-grid price bounds.'),
('Market microstructure','Hawkes event clustering, Almgren-Chriss-style execution and inventory-aware market making.'),
('Advanced mathematics','Fractional Gaussian roughness, path signatures, spectral correlation cleaning and variance replication.'),
('Validation','Chronological splits, delayed fills, transaction costs, invariant tests, synthetic data and reproducibility.'),
('Learning materials','62 lessons, mathematical research notes, Python desktop interface and generated documentation.'),
('Research roadmap','Point-in-time data, arbitrage-free calibration, event replay, independent review and paper trading. Live orders disabled.')
]
for i,(title,body) in enumerate(sections,1):
    slide=prs.slides.add_slide(prs.slide_layouts[6])
    fill=slide.background.fill; fill.solid(); fill.fore_color.rgb=RGBColor.from_string('10263C')
    for txt,x,y,w,h,size,col in [
        ('NORTHSTAR / QUANT LAB',.7,.45,11.8,.5,16,'7BD5CB'),
        (title,.7,1.3,11.8,1.3,37,'FFFFFF'),
        (body,.7,3.0,11.8,2.4,25,'E1EAF1'),
        (f'RESEARCH ONLY   /   {i:02d}',.7,6.7,11.8,.35,12,'7BD5CB')]:
        box=slide.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h)); tf=box.text_frame; tf.word_wrap=True
        for j,line in enumerate(txt.splitlines()):
            q=tf.paragraphs[0] if j==0 else tf.add_paragraph()
            q.text=line; q.font.name='Aptos'; q.font.size=Pt(size); q.font.color.rgb=RGBColor.from_string(col)
prs.save(OUT/'Northstar_Project_Presentation.pptx')
print('Generated desktop research documentation in',OUT)
