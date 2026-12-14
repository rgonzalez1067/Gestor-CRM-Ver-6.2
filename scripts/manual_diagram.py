"""Diagrama de jerarquía de clientes para el manual de Ventas."""
from PIL import Image, ImageDraw, ImageFont

W, H = 1600, 900
im = Image.new('RGB', (W, H), 'white')
d = ImageDraw.Draw(im)
F = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FR = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
fb, fs, ft = ImageFont.truetype(F, 30), ImageFont.truetype(FR, 22), ImageFont.truetype(F, 36)

def box(x, y, w, h, fill, title, sub):
    d.rounded_rectangle([x, y, x + w, y + h], 18, fill=fill)
    d.text((x + w / 2, y + 38), title, font=fb, fill='white', anchor='mm')
    d.text((x + w / 2, y + 78), sub, font=fs, fill='white', anchor='mm')

def line(x1, y1, x2, y2):
    d.line([x1, y1, x1, (y1 + y2) / 2, x2, (y1 + y2) / 2, x2, y2], fill='#94A3B8', width=4)

d.text((W / 2, 40), 'Jerarquía de Clientes: la información fluye de arriba hacia abajo', font=ft, fill='#142A45', anchor='mm')
box(600, 90, 400, 110, '#4F46E5', 'GRUPO ECONÓMICO', 'Ej.: Casiolandia')
for i, (n) in enumerate(['Marca A', 'Marca B']):
    x = 200 + i * 800
    line(800, 200, x + 200, 260)
    box(x, 260, 400, 110, '#0D9488', 'MARCA', f'{n} (nombre de fantasía)')
    for j in range(2):
        rx = x - 150 + j * 360
        line(x + 200, 370, rx + 170, 440)
        box(rx, 440, 340, 110, '#2563EB', 'RIF', 'Razón Social')
        for k in range(2):
            sx = rx + k * 175
            line(rx + 170, 550, sx + 82, 620)
            box(sx, 620, 165, 100, '#F59E0B', 'TIENDA', f'Sucursal {k + 1}')
d.rectangle([60, 770, W - 60, 870], fill='#F1F5F9')
d.text((W / 2, 800), 'Lo definido en un nivel se HEREDA a todos los niveles inferiores, campo por campo,', font=fs, fill='#142A45', anchor='mm')
d.text((W / 2, 838), 'salvo que el nivel inferior defina su propio valor (sobrescritura).', font=fs, fill='#142A45', anchor='mm')
im.save('/app/docs/manual_shots/v_00_diagrama.png')
print('ok')
