"""Recorta os trechos da gravação do celular (Muse + painel) em sequências de JPEG 820 px de largura, já aceleradas,
e borra o campo da chave de API (busca de padrão quadro a quadro). Uso: python3 clipes.py <gravacao.MP4>"""
import os, subprocess, sys, glob, json
import cv2, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__)); T = lambda *p: os.path.join(AQUI, 'trab', *p)
SRC = sys.argv[1]; W = 820; FPS = 30; K = W / 1320
# nome, início, fim (s na gravação), duração na tela (s), recorte vertical y0..y1 (px na gravação 1320x2868)
CLIPES = [
    ('c1_painel',   8.5,  16.4, 4.6, 330, 2760),
    ('c2_prompt',  22.3,  33.0, 5.0,  80, 1760),
    ('c4_chave',   35.65, 37.85, 2.3, 330, 2760),
    ('c5_segura',  39.6,  44.0, 3.6, 160, 1750),
    ('c6_permite', 57.6,  60.0, 2.4, 900, 2800),
    ('c8_acoes',  164.2, 171.5, 5.0, 180, 2440),
]

def extrai(nome, a, b, dur, y0, y1):
    d = T('clip', nome); os.makedirs(d, exist_ok=True)
    for f in glob.glob(os.path.join(d, '*.jpg')): os.remove(f)
    k = (b - a) / dur
    vf = 'crop=1320:%d:0:%d,scale=%d:-2,setpts=(PTS-STARTPTS)/%.4f,fps=%d' % (y1 - y0, y0, W, k, FPS)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a), '-to', str(b), '-i', SRC, '-vf', vf, '-q:v', '2',
                    os.path.join(d, 'f_%04d.jpg')], check=True)
    return sorted(glob.glob(os.path.join(d, 'f_*.jpg')))

def tpl_chave():
    # o "mc_liv•••bbce" do campo da chave, tirado de um quadro do próprio clipe c4 (mesma escala 820 px)
    fr = cv2.imread(T('clip', 'c4_chave', 'f_0030.jpg'))
    x0, y0, x1, y1 = 110, 570, 390, 626
    return cv2.cvtColor(fr[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY), (x0, y0, x1, y1)

def borra(frames, y0src, tpl):
    t, (tx0, ty0, tx1, ty1) = tpl; n = 0
    for f in frames:
        im = cv2.imread(f); g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
        r = cv2.matchTemplate(g, t, cv2.TM_CCOEFF_NORMED); _, mx, _, (mx_x, mx_y) = cv2.minMaxLoc(r)
        if mx > 0.6:
            # campo inteiro da chave: um pouco mais largo que o padrão
            xa, ya = max(0, mx_x - 20), max(0, mx_y - 18); xb, yb = min(W, mx_x + (tx1 - tx0) + 40), min(im.shape[0], mx_y + (ty1 - ty0) + 18)
            im[ya:yb, xa:xb] = cv2.GaussianBlur(im[ya:yb, xa:xb], (0, 0), 14); cv2.imwrite(f, im, [cv2.IMWRITE_JPEG_QUALITY, 94]); n += 1
    return n

if __name__ == '__main__':
    info = {}; frames = {}
    for nome, a, b, dur, y0, y1 in CLIPES:
        frames[nome] = extrai(nome, a, b, dur, y0, y1)
    tpl = tpl_chave()
    for nome, a, b, dur, y0, y1 in CLIPES:
        fr = frames[nome]
        n = borra(fr, y0, tpl) if nome in ('c1_painel', 'c4_chave') else 0
        h = cv2.imread(fr[0]).shape[0]
        info[nome] = {'n': len(fr), 'h': h, 'dur': dur}
        print(nome, len(fr), 'quadros', h, 'px de altura', 'borrados:', n)
    json.dump(info, open(T('clipes.json'), 'w'), indent=1)
