"""Cortes verticais (Shorts, Reels, TikTok) do vídeo da expedição, no padrão branco do vídeo longo.

Cada corte junta trechos do bruto (só fala do Itamar, nada do reel do Roque), com as pausas já
encurtadas pelo EDL do vídeo longo, os mesmos borrões de dado sensível, legenda queimada palavra a
palavra e cartão final em duas versões:
  shorts/<id>_ig.mp4  -> Instagram e TikTok ("Comente CONNECT")
  shorts/<id>_yt.mp4  -> YouTube Shorts ("vídeo completo no canal")

uso: python3 shorts.py arte            # PNGs de título, legenda e cartão final (Playwright)
     python3 shorts.py quadro <id> t   # um quadro de teste em trab/sh_<id>_<t>.jpg
     python3 shorts.py render [id...]  # vídeos
"""
import json
import os
import re
import subprocess
import sys
from functools import lru_cache

import cv2
import numpy as np

import monta as M
import plano as P

AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(AQUI, 'shorts')
ARTE = M.T('sh_arte')
W, H, FPS = 1080, 1920, 30
FUNDO = (252, 250, 250)                       # BGR, o mesmo quase branco do vídeo longo
FIM_S = 2.6                                   # duração do cartão final

APP = (585, 215, 1430, 778)                   # painel Operação 360° (topo)
APP2 = (585, 260, 1430, 823)
PERG = (330, 230, 1000, 677)                  # respostas do Claude (ERP, robô, impressora)
PROMPT = (380, 401, 1230, 968)                # caixa do prompt na home do Claude
CHAT = (330, 330, 1190, 903)
PLANO = (330, 300, 1190, 873)

# trechos (bruto) e enquadramento: lista de (t_bruto, 'tela' | 'cam', foco)
CORTES = {
    'programador': dict(
        titulo=('Não precisa ser', '<b>programador</b> pra criar isso'),
        trechos=[(77.45, 90.35), (711.1, 731.0), (750.6, 757.3)],
        layout=[(77.0, 'cam', None), (711.0, 'tela', APP), (750.0, 'cam', None)],
    ),
    'impressao-bipagem': dict(
        titulo=('Impressão automática', 'e <b>bipagem no celular</b>'),
        trechos=[(521.3, 525.3), (551.35, 569.5), (577.35, 603.9)],
        layout=[(521.0, 'cam', None), (551.0, 'tela', PERG), (588.6, 'cam', None)],
    ),
    'claude-copia-sistema': dict(
        titulo=('Pedi pro Claude copiar', 'um <b>sistema de um vídeo</b>'),
        trechos=[(243.7, 255.1), (257.4, 263.9), (271.3, 282.6), (360.6, 376.4), (711.1, 714.6)],
        layout=[(243.0, 'tela', PROMPT), (271.0, 'tela', CHAT), (360.0, 'tela', PLANO), (711.0, 'tela', APP)],
    ),
}

LAY = {
    'tela': dict(card=(30, 400, 1050, 1080), ca=1.0, cam=(260, 1170, 820, 1730)),
    'cam': dict(card=(110, 430, 970, 1003), ca=0.0, cam=(60, 420, 1020, 1380)),
}
LEG_Y = 1125                                   # centro vertical da legenda
TRANS = 0.45

FIX = {'cloud': 'Claude', 'cláudio': 'Claude', 'conect': 'Connect', 'conecte': 'Connect', 'connect': 'Connect',
       'rp': 'ERP', 'pipagem': 'bipagem', 'list': 'Olist', 'ia': 'IA', 'pc': 'PC', 'ip': 'IP', 'ncm': 'NCM',
       'windows': 'Windows', 'android': 'Android', 'cobra': 'cobre', 'marketplace': 'Marketplace',
       'operação': 'Operação', '360': '360°'}
FRASES = [(('marketplace', 'se', 'conecte'), ['Marketplace', 'Connect']), (('market',), []),
          (('frame', 'tu'), ['(frames', '+', 'áudio).']), (('passa',), []), (('ó',), []),
          (('ele', 'vai', 'pega'), ['ele', 'pega']), (('primeiro', 'primeiro'), ['primeiro']),
          (('falta', 'falta'), ['falta']), (('vocês', 'vocês'), ['vocês']), (('vendo', 'tá', 'vendo'), ['vendo']),
          (('um', 'link', 'o', 'aplicativo'), ['um', 'link,', 'o', 'aplicativo'])]


# ---------------------------------------------------------------- linha do tempo
def pedacos(c):
    """Faixas de quadros do bruto que entram no corte (pausas já cortadas pelo EDL)."""
    e = json.load(open(M.T('edl.json')))
    out = []
    for a, b in c['trechos']:
        fa, fb = int(round(a * FPS)), int(round(b * FPS))
        for s in e:
            if s['v'] > 1.01:
                continue
            x, y = max(fa, s['fa']), min(fb, s['fb'])
            if y - x >= 3:
                out.append((x, y))
    return out


def mapa(c):
    """lista (quadro_bruto) por quadro de saída"""
    q = []
    for x, y in pedacos(c):
        q.extend(range(x, y))
    return q


def legenda(c):
    import bisect
    q = mapa(c)
    ws = json.load(open(M.T('palavras.json')))
    sel = []
    for a, b, w in ws:
        if not any(x - 0.05 <= a < y for x, y in c['trechos']):
            continue
        f = int(round(a * FPS))
        k = bisect.bisect_left(q, f)            # palavra que cai numa pausa cortada vai pro quadro seguinte
        if k < len(q) and q[k] - f < 0.7 * FPS:
            sel.append([k / FPS, w])
    # palavras com o mesmo início (o whisper agrupa): espalha até a próxima
    i = 0
    while i < len(sel):
        j = i
        while j + 1 < len(sel) and abs(sel[j + 1][0] - sel[i][0]) < 0.02:
            j += 1
        if j > i:
            prox = sel[j + 1][0] if j + 1 < len(sel) else sel[i][0] + 0.25 * (j - i + 1)
            passo = min(0.28, (prox - sel[i][0]) / (j - i + 1))
            for k in range(i, j + 1):
                sel[k][0] = sel[i][0] + passo * (k - i)
        i = j + 1
    # frases e grafia
    txt = [w.lower().strip('.,?!') for _, w in sel]
    out, i = [], 0
    while i < len(sel):
        for chave, rep in FRASES:
            n = len(chave)
            if tuple(txt[i:i + n]) == chave:
                for k, r in enumerate(rep):
                    out.append([sel[min(i + k, i + n - 1)][0], r])
                i += n
                break
        else:
            w = sel[i][1]
            lw = txt[i]
            if lw in FIX:
                w = w.replace(w.strip('.,?!'), FIX[lw])
            out.append([sel[i][0], w])
            i += 1
    # blocos curtos (até 4 palavras / 24 letras)
    blocos, cur = [], []
    for k, (t, w) in enumerate(out):
        txtc = ' '.join(x[1] for x in cur + [[t, w]])
        quebra = cur and (len(txtc) > 24 or len(cur) >= 4 or t - cur[-1][0] > 0.9
                          or cur[-1][1][-1] in '.?!,')
        if quebra:
            blocos.append(cur)
            cur = []
        cur.append([t, w])
    if cur:
        blocos.append(cur)
    dur = len(q) / FPS
    res = []
    for k, b in enumerate(blocos):
        ini = b[0][0]
        fim = blocos[k + 1][0][0] if k + 1 < len(blocos) else dur
        fim = min(fim, b[-1][0] + 1.2)
        res.append(dict(ini=ini, fim=fim, palavras=[w for _, w in b], tempos=[t for t, _ in b]))
    return res


def layout_em(c, q, i):
    """estado do layout no quadro de saída i"""
    keys = []
    for t, nome, foco in c['layout']:
        f = int(round(t * FPS))
        oi = next((k for k, x in enumerate(q) if x >= f), len(q))
        keys.append((oi / FPS, nome, foco))
    t = i / FPS
    atual = max((k for k in keys if k[0] <= t + 1e-6), key=lambda k: k[0], default=keys[0])
    idx = keys.index(atual)
    st = estado(atual[1], atual[2])
    if idx > 0 and t - atual[0] < TRANS:
        ant = keys[idx - 1]
        foco_ant = ant[2] or atual[2]
        k = M.ease((t - atual[0]) / TRANS)
        st = mistura(estado(ant[1], foco_ant), estado(atual[1], atual[2] or foco_ant), k)
    return st


def estado(nome, foco):
    L = LAY[nome]
    return dict(card=L['card'], ca=L['ca'], cam=L['cam'], foco=foco or (330, 230, 1270, 857))


def mistura(a, b, k):
    lr = lambda x, y: tuple(M.lerp(u, v, k) for u, v in zip(x, y))
    return dict(card=lr(a['card'], b['card']), ca=M.lerp(a['ca'], b['ca'], k), cam=lr(a['cam'], b['cam']),
                foco=lr(a['foco'], b['foco']))


# ---------------------------------------------------------------- composição
@lru_cache(maxsize=64)
def mascara(w, h, r):
    return M.mascara(w, h, r)


@lru_cache(maxsize=64)
def sombra(w, h, r, pad=40):
    m = np.zeros((h + 2 * pad, w + 2 * pad), np.float32)
    m[pad:pad + h, pad:pad + w] = mascara(w, h, r)
    return cv2.GaussianBlur(m, (0, 0), 18)


def cola(dst, patch, x0, y0, r, alpha=1.0, anel=0):
    h, w = patch.shape[:2]
    pad = 40
    s = sombra(w, h, r) * 0.20 * alpha
    sx0, sy0 = x0 - pad, y0 - pad + 14
    ax0, ay0, ax1, ay1 = max(0, sx0), max(0, sy0), min(W, sx0 + s.shape[1]), min(H, sy0 + s.shape[0])
    ss = s[ay0 - sy0:ay1 - sy0, ax0 - sx0:ax1 - sx0][..., None]
    dst[ay0:ay1, ax0:ax1] = (dst[ay0:ay1, ax0:ax1] * (1 - ss)).astype(np.uint8)
    if anel:
        wr, hr = w + 2 * anel, h + 2 * anel
        ma = mascara(wr, hr, r + anel)[..., None] * alpha
        gx = np.linspace(0, 1, wr, dtype=np.float32)[None, :, None]
        cor = (1 - gx) * M.COR_A + gx * M.COR_B
        reg = dst[y0 - anel:y0 - anel + hr, x0 - anel:x0 - anel + wr].astype(np.float32)
        dst[y0 - anel:y0 - anel + hr, x0 - anel:x0 - anel + wr] = (cor * ma + reg * (1 - ma)).astype(np.uint8)
    a = mascara(w, h, r)[..., None] * alpha
    reg = dst[y0:y0 + h, x0:x0 + w].astype(np.float32)
    dst[y0:y0 + h, x0:x0 + w] = (patch * a + reg * (1 - a)).astype(np.uint8)


def ajusta(foco, asp):
    x0, y0, x1, y1 = foco
    cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    if w / h < asp:
        w = h * asp
    else:
        h = w / asp
    B = P.CHEIA
    if w > B[2] - B[0]:
        w = B[2] - B[0]; h = w / asp
    if h > B[3] - B[1]:
        h = B[3] - B[1]; w = h * asp
    cx = min(max(cx, B[0] + w / 2), B[2] - w / 2)
    cy = min(max(cy, B[1] + h / 2), B[3] - h / 2)
    return cx - w / 2, cy - h / 2, w, h


def tela_card(dst, src, st):
    if st['ca'] < 0.02:
        return
    x0, y0, x1, y1 = (int(round(v)) for v in st['card'])
    dw, dh = x1 - x0, y1 - y0
    sx, sy, sw, sh = ajusta(st['foco'], dw / dh)
    s = dw / sw
    Mx = np.float32([[s, 0, -sx * s], [0, s, -sy * s]])
    patch = cv2.warpAffine(src, Mx, (dw, dh), flags=cv2.INTER_LANCZOS4 if s > 1.05 else cv2.INTER_AREA,
                           borderMode=cv2.BORDER_REPLICATE)
    if s > 1.25:
        bl = cv2.GaussianBlur(patch, (0, 0), 1.0)
        patch = cv2.addWeighted(patch, 1.3, bl, -0.3, 0)
    cola(dst, patch, x0, y0, 26, st['ca'])


def camera(dst, src, st, ts):
    x0, y0, x1, y1 = (int(round(v)) for v in st['cam'])
    d = x1 - x0
    C = M.CAM
    L = (C[2] - C[0] - 8) * (0.92 if d > 700 else 0.97)
    fx, fy, fl = M.rosto(ts)
    cx, cy = fx, fy + 0.22 * fl
    cx = min(max(cx, C[0] + 4 + L / 2), C[2] - 4 - L / 2)
    cy = min(max(cy, C[1] + 4 + L / 2), C[3] - 4 - L / 2)
    s = d / L
    Mx = np.float32([[s, 0, -(cx - L / 2) * s], [0, s, -(cy - L / 2) * s]])
    patch = cv2.warpAffine(src, Mx, (d, d), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    bl = cv2.GaussianBlur(patch, (0, 0), 1.2)
    patch = cv2.addWeighted(patch, 1.35, bl, -0.35, 0)
    cola(dst, patch, x0, y0, int(d * 0.09), 1.0, anel=6)


def sobrepoe(dst, im, x, y):
    h, w = im.shape[:2]
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    p = im[y0 - y:y1 - y, x0 - x:x1 - x]
    a = p[..., 3:4].astype(np.float32) / 255
    reg = dst[y0:y1, x0:x1].astype(np.float32)
    dst[y0:y1, x0:x1] = (p[..., :3] * a + reg * (1 - a)).astype(np.uint8)


class Corte:
    def __init__(self, cid):
        self.id, self.c = cid, CORTES[cid]
        self.q = mapa(self.c)
        self.leg = legenda(self.c)
        self.spans = M.caixas_sensiveis()
        base = np.full((H, W, 3), FUNDO, np.uint8)
        tit = cv2.imread(os.path.join(ARTE, 'titulo_%s.png' % cid), cv2.IMREAD_UNCHANGED)
        sobrepoe(base, tit, 0, 0)
        self.base = base
        self._leg = {}

    def img_leg(self, k, j):
        chave = (k, j)
        if chave not in self._leg:
            self._leg[chave] = cv2.imread(os.path.join(ARTE, 'leg_%s_%03d_%d.png' % (self.id, k, j)),
                                          cv2.IMREAD_UNCHANGED)
        return self._leg[chave]

    def compoe(self, src, i):
        f = self.q[i]
        ts = f / FPS
        t = i / FPS
        cx = [c for a, b, c in self.spans if a <= ts <= b]
        cx += M.caixas_modelo(src, ts)
        if cx:
            src = M.desfoca(src.copy(), cx)
        st = layout_em(self.c, self.q, i)
        dst = self.base.copy()
        tela_card(dst, src, st)
        camera(dst, src, st, ts)
        for k, b in enumerate(self.leg):
            if b['ini'] <= t < b['fim']:
                j = max(n for n, tt in enumerate(b['tempos']) if tt <= t + 1e-6)
                im = self.img_leg(k, j)
                if im is not None:
                    a = min(1.0, (t - b['ini']) / 0.12) if j == 0 else 1.0
                    y = LEG_Y - im.shape[0] // 2 + int(10 * (1 - a))
                    sobrepoe(dst, im, (W - im.shape[1]) // 2, y)
                break
        return dst

    def quadros(self):
        """gera (i, quadro composto) decodificando o bruto por trecho"""
        i = 0
        for a, b in self.c['trechos']:
            fa, fb = int(round(a * FPS)), int(round(b * FPS))
            p = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', '%.3f' % (fa / FPS), '-i', M.BRUTO,
                                  '-frames:v', str(fb - fa), '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'],
                                 stdout=subprocess.PIPE)
            f = fa
            while True:
                buf = p.stdout.read(1920 * 1080 * 3)
                if len(buf) < 1920 * 1080 * 3:
                    break
                if i < len(self.q) and self.q[i] == f:
                    src = np.frombuffer(buf, np.uint8).reshape(1080, 1920, 3)
                    yield i, self.compoe(src, i)
                    i += 1
                f += 1
            p.wait()


# ---------------------------------------------------------------- arte (Playwright)
CSS = """
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700;800&display=block" rel="stylesheet">
<style>
 *{margin:0;padding:0;box-sizing:border-box}
 body{background:transparent;font-family:'Plus Jakarta Sans',sans-serif;-webkit-font-smoothing:antialiased;color:#0b1d33}
 .grad{background:linear-gradient(90deg,#0fbf86,#4f6bff);-webkit-background-clip:text;background-clip:text;color:transparent}
 .pill{display:inline-flex;align-items:center;gap:12px;padding:12px 26px;border-radius:999px;background:#fff;
   box-shadow:0 6px 24px rgba(11,29,51,.08);font-weight:800;font-size:26px;letter-spacing:.06em;color:#0b1d33}
 .dot{width:14px;height:14px;border-radius:50%;background:linear-gradient(90deg,#19e6a0,#5a7cff)}
</style>"""


def arte():
    from playwright.sync_api import sync_playwright
    os.makedirs(ARTE, exist_ok=True)
    with sync_playwright() as pw:
        br = pw.chromium.launch(channel='chrome')
        pg = br.new_page(viewport={'width': W, 'height': H})
        for cid, c in CORTES.items():
            l1, l2 = c['titulo']
            l2 = re.sub(r'<b>(.*?)</b>', r'<span class="grad">\1</span>', l2)
            pg.set_content(CSS + f"""<div id="t" style="position:absolute;left:0;top:0;width:{W}px;height:390px;
              display:flex;flex-direction:column;align-items:center;justify-content:flex-end;padding-bottom:28px;gap:22px">
              <div class="pill"><span class="dot"></span>CLAUDE + MARKETPLACE CONNECT</div>
              <div style="text-align:center;font-weight:800;font-size:66px;line-height:1.08;letter-spacing:-.02em">
              {l1}<br>{l2}</div></div>""")
            pg.wait_for_timeout(600)
            pg.screenshot(path=os.path.join(ARTE, 'titulo_%s.png' % cid), omit_background=True,
                          clip=dict(x=0, y=0, width=W, height=420))
            for k, b in enumerate(legenda(c)):
                for j in range(len(b['palavras'])):
                    spans = ''.join(
                        '<span style="%s">%s</span> ' % (
                            'color:#fff;background:linear-gradient(90deg,#0fbf86,#4f6bff);border-radius:12px;'
                            'padding:0 10px;margin:0 -4px' if n == j else '', w)
                        for n, w in enumerate(b['palavras']))
                    pg.set_content(CSS + f"""<div id="l" style="display:inline-block;position:absolute;left:0;top:0;
                      padding:18px 30px;border-radius:26px;background:#fff;box-shadow:0 10px 30px rgba(11,29,51,.13);
                      font-weight:800;font-size:56px;line-height:1.15;max-width:1000px;text-align:center">{spans.strip()}</div>""")
                    if k == 0 and j == 0:
                        pg.wait_for_timeout(500)
                    pg.locator('#l').screenshot(path=os.path.join(ARTE, 'leg_%s_%03d_%d.png' % (cid, k, j)),
                                                omit_background=True)
            print(cid, 'arte ok', flush=True)
        fins = {
            'ig': ('Comente <span class="grad">CONNECT</span>', 'que eu te mando o link no direct'),
            'yt': ('Vídeo completo <span class="grad">no canal</span>', 'Sistema de expedição com IA em 10 minutos'),
            'tt': ('Saiba mais no <span class="grad">link da bio</span>', 'marketplaces.tiops.com.br'),
        }
        for v, (a, b) in fins.items():
            pg.set_content(CSS + f"""<div style="position:absolute;inset:0;display:flex;align-items:center;justify-content:center">
              <div style="width:920px;padding:70px 60px;border-radius:44px;background:#fff;text-align:center;
                box-shadow:0 24px 70px rgba(11,29,51,.16)">
                <div class="pill" style="margin-bottom:40px"><span class="dot"></span>MARKETPLACE CONNECT</div>
                <div style="font-weight:800;font-size:84px;line-height:1.05;letter-spacing:-.02em">{a}</div>
                <div style="margin-top:28px;font-weight:600;font-size:40px;color:#5b6475;line-height:1.3">{b}</div>
                <div style="margin:46px auto 0;width:220px;height:10px;border-radius:6px;
                  background:linear-gradient(90deg,#19e6a0,#5a7cff)"></div></div></div>""")
            pg.wait_for_timeout(500)
            pg.screenshot(path=os.path.join(ARTE, 'fim_%s.png' % v), omit_background=True)
        br.close()


# ---------------------------------------------------------------- render
def audio(c, dst):
    """áudio original dos mesmos pedaços, com 8 ms de fade em cada emenda"""
    import wave
    w = wave.open(M.T('audio48.wav'))
    sr, ch = w.getframerate(), w.getnchannels()
    raw = np.frombuffer(w.readframes(w.getnframes()), np.int16).reshape(-1, ch).astype(np.float32)
    partes = []
    fd = int(0.008 * sr)
    for x, y in pedacos(c):
        a, b = int(x / FPS * sr), int(y / FPS * sr)
        p = raw[a:b].copy()
        r = np.linspace(0, 1, fd)[:, None]
        p[:fd] *= r
        p[-fd:] *= r[::-1]
        partes.append(p)
    partes.append(np.zeros((int(FIM_S * sr), ch), np.float32))
    out = np.concatenate(partes).clip(-32768, 32767).astype(np.int16)
    o = wave.open(dst, 'wb')
    o.setnchannels(ch); o.setsampwidth(2); o.setframerate(sr)
    o.writeframes(out.tobytes())
    o.close()


def cartao_final(ultimo, fim):
    """quadros do cartão final: último quadro desfocado com véu branco e o cartão entrando"""
    fundo = cv2.GaussianBlur(ultimo, (0, 0), 22)
    fundo = (fundo * 0.25 + np.float32(FUNDO) * 0.75).astype(np.uint8)
    n = int(FIM_S * FPS)
    for i in range(n):
        k = M.ease(min(1.0, i / 12))
        q = fundo.copy()
        if k < 1:
            q = cv2.addWeighted(ultimo, 1 - k, q, k, 0)
        s = 0.92 + 0.08 * k
        im = cv2.resize(fim, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        a = im[..., 3].astype(np.float32) * k
        im = np.dstack([im[..., :3], a.astype(np.uint8)])
        sobrepoe(q, im, (W - im.shape[1]) // 2, (H - im.shape[0]) // 2)
        yield q


def render(cid):
    os.makedirs(OUT, exist_ok=True)
    c = Corte(cid)
    wav = M.T('sh_%s.wav' % cid)
    audio(c.c, wav)
    corpo = M.T('sh_%s_corpo.mp4' % cid)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '%dx%d' % (W, H),
                            '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                            '-pix_fmt', 'yuv420p', corpo], stdin=subprocess.PIPE)
    ultimo = None
    for i, q in c.quadros():
        enc.stdin.write(q.tobytes())
        ultimo = q
        if i % 300 == 0:
            print(cid, i, '/', len(c.q), flush=True)
    enc.stdin.close()
    enc.wait()
    finais(cid, ultimo, corpo, wav)


VARIANTES = ('ig', 'yt', 'tt')


def finais(cid, ultimo=None, corpo=None, wav=None, variantes=VARIANTES):
    corpo = corpo or M.T('sh_%s_corpo.mp4' % cid)
    wav = wav or M.T('sh_%s.wav' % cid)
    if ultimo is None:
        out = subprocess.run(['ffmpeg', '-v', 'error', '-sseof', '-0.2', '-i', corpo, '-frames:v', '1', '-f', 'rawvideo',
                              '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
        ultimo = np.frombuffer(out[:W * H * 3], np.uint8).reshape(H, W, 3)
    for v in variantes:
        fim = cv2.imread(os.path.join(ARTE, 'fim_%s.png' % v), cv2.IMREAD_UNCHANGED)
        cf = M.T('sh_%s_fim_%s.mp4' % (cid, v))
        enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24',
                                '-s', '%dx%d' % (W, H), '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium',
                                '-crf', '18', '-pix_fmt', 'yuv420p', cf], stdin=subprocess.PIPE)
        for q in cartao_final(ultimo, fim):
            enc.stdin.write(q.tobytes())
        enc.stdin.close()
        enc.wait()
        lst = M.T('sh_%s_%s.txt' % (cid, v))
        open(lst, 'w').write("file '%s'\nfile '%s'\n" % (corpo, cf))
        saida = os.path.join(OUT, '%s_%s.mp4' % (cid, v))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-i', wav,
                        '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest',
                        '-movflags', '+faststart', saida], check=True)
        print('ok', saida, flush=True)


def quadro(cid, t):
    c = Corte(cid)
    alvo = int(round(float(t) * FPS))
    f = c.q[min(alvo, len(c.q) - 1)]
    out = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '%.3f' % (f / FPS), '-i', M.BRUTO, '-frames:v', '1',
                          '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    src = np.frombuffer(out, np.uint8).reshape(1080, 1920, 3)
    q = c.compoe(src, min(alvo, len(c.q) - 1))
    arq = M.T('sh_%s_%s.jpg' % (cid, t))
    cv2.imwrite(arq, q)
    print(arq, 'bruto %.2f' % (f / FPS), 'duração %.1f s' % (len(c.q) / FPS))


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'arte':
        arte()
    elif cmd == 'quadro':
        for t in sys.argv[3:]:
            quadro(sys.argv[2], t)
    elif cmd == 'render':
        for cid in (sys.argv[2:] or list(CORTES)):
            render(cid)
    elif cmd == 'finais':                     # só os cartões finais, sobre o corpo já renderizado
        for cid in (sys.argv[2:] or list(CORTES)):
            finais(cid)
    elif cmd == 'arte-fim':
        arte()
    elif cmd == 'legenda':
        for b in legenda(CORTES[sys.argv[2]]):
            print('%5.2f-%5.2f  %s' % (b['ini'], b['fim'], ' '.join(b['palavras'])))
