"""Relê o vídeo final (2 quadros/s, OCR normal e invertido) procurando dado sensível que escapou do desfoque.
uso: python3 auditoria.py -> trab/auditoria.json (lista vazia = ok)
"""
import csv, io, json, os, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np, cv2
AQUI = os.path.dirname(os.path.abspath(__file__))
VID = sys.argv[1] if len(sys.argv) > 1 else os.path.join(AQUI, 'expedicao_final.mp4')
# padrões sensíveis (IDs de conta, CNPJ, nomes de loja/cliente) ficam fora do git, em trab/
SENS = re.compile(open(os.path.join(AQUI, 'trab', 'sens_auditoria.txt')).read().strip(), re.I)


def ocr(img):
    ok, buf = cv2.imencode('.png', img)
    p = subprocess.run(['tesseract', 'stdin', 'stdout', '--psm', '11'], input=buf.tobytes(), capture_output=True)
    return p.stdout.decode('utf-8', 'ignore')


def um(args):
    t, q = args
    g = cv2.cvtColor(q, cv2.COLOR_BGR2GRAY)
    g = cv2.resize(g, None, fx=1.5, fy=1.5, interpolation=cv2.INTER_CUBIC)
    achados = []
    for img in (g, 255 - g):
        for m in SENS.finditer(ocr(img)):
            achados.append(m.group())
    return t, sorted(set(achados))


def quadros():
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', VID, '-vf', 'fps=2', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'],
                         stdout=subprocess.PIPE)
    w, h = (int(v) for v in subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
            'stream=width,height', '-of', 'csv=p=0', VID], capture_output=True, text=True).stdout.strip().split(','))
    i = 0
    while True:
        b = p.stdout.read(w * h * 3)
        if len(b) < w * h * 3:
            break
        yield i / 2, np.frombuffer(b, np.uint8).reshape(h, w, 3)
        i += 1


ruins = []
with ThreadPoolExecutor(4) as ex:
    for t, a in ex.map(um, quadros()):
        if a:
            ruins.append({'t': t, 'achados': a})
            print(t, a, flush=True)
json.dump(ruins, open(os.path.join(AQUI, 'trab', 'auditoria_%s.json' % os.path.basename(VID)), 'w'), ensure_ascii=False)
print('quadros com achado:', len(ruins))
