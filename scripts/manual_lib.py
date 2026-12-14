"""Utilidades para manuales Word con capturas."""
import os
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from generate_tech_docs import Doc, GREY

SHOTS = '/app/docs/manual_shots'


class M(Doc):
    def __init__(self, title, subtitle):
        super().__init__(title, subtitle)
        sec = self.d.sections[0]
        sec.left_margin = sec.right_margin = Inches(0.9)
        fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = fp.add_run(f'{title} · Mega Soft'); r.font.size = Pt(8); r.font.color.rgb = GREY
        self._fig = 0

    def img(self, name, caption, width=6.0):
        path = os.path.join(SHOTS, f'{name}.png')
        if not os.path.exists(path):
            return
        self._fig += 1
        p = self.d.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(path, width=Inches(width))
        c = self.d.add_paragraph(); c.alignment = WD_ALIGN_PARAGRAPH.CENTER
        rc = c.add_run(f'Figura {self._fig}. {caption}'); rc.italic = True; rc.font.size = Pt(9); rc.font.color.rgb = RGBColor(0x4B, 0x55, 0x63)
