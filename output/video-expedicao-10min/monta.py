"""Edição do vídeo "sistema de expedição em 10 minutos" (gravação do Google Vids, 1920x1080, tela + câmera).

Plano editorial em plano.py. No tempo do BRUTO:
  1. cortes (CORTES), pausas curtas encurtadas e silêncios longos ACELERADOS (vídeo rápido, sem som)
  2. desfoque onde há dado de conta (OCR em trab/ocr_hits.json + BORROES)
  3. layouts com transição suave: reel / cam (câmera grande) / split / full (tela cheia com zoom)
  4. câmera recortada no rosto (trab/rosto.json), com aproximação lenta quando você fala
  5. motions (trab/mot/<peça>, renderizados por motions.py)
Áudio original, sem tratamento (só emendas com fade de 8 ms).

uso: python3 monta.py edl            -> trab/edl.json
     python3 monta.py quadro <t_out> -> trab/q_<t>.jpg   (confere um quadro do vídeo final)
     python3 monta.py parte <i> <n>  -> trab/parte_<i>.mp4
     python3 monta.py audio          -> trab/audio_final.wav
     python3 monta.py junta <n>      -> expedicao_final.mp4
"""
import bisect, glob, json, math, os, re, subprocess, sys, wave
from functools import lru_cache
import cv2
import numpy as np
import plano as P

AQUI = os.path.dirname(os.path.abspath(__file__))
T = lambda *p: os.path.join(AQUI, 'trab', *p)
BRUTO = T('bruto.mp4')
W, H, FPS = 1920, 1080, 30
CAM = (1434, 245, 1908, 719)          # câmera do Vids no bruto (474 x 474, cantos arredondados)
FUNDO = np.full((H, W, 3), 250, np.uint8)
FUNDO[..., 0] = 252                   # quase branco, levemente frio (BGR)
COR_A = np.float32([160, 230, 25])    # verde Marketplace Connect (BGR de #19e6a0)
COR_B = np.float32([255, 124, 90])    # azul (BGR de #5a7cff)

# layouts: destino da tela, raio, destino da câmera, raio relativo, aproximação no rosto
PRESETS = {
    'full':  dict(scr=(0, 0, 1920, 1080), sr=0, cam=(1586, 750, 1886, 1050), cr=0.5, k=0.58),
    'split': dict(scr=(40, 191, 1108, 889), sr=26, cam=(1160, 215, 1810, 865), cr=0.10, k=0.86),
    'cam':   dict(scr=(1140, 300, 1860, 770), sr=18, cam=(300, 150, 1060, 910), cr=0.10, k=0.95),
    'reel':  dict(scr=(338, 52, 903, 1028), sr=22, cam=(963, 200, 1583, 820), cr=0.10, k=0.95),
}


# ---------------------------------------------------------------- linha do tempo
def silencios():
    t = open(T('silencios.txt')).read()
    ini = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', t)]
    fim = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', t)]
    return list(zip(ini, fim))


def _subtrai(segs, a, b):
    out = []
    for s, e, v in segs:
        if b <= s or a >= e:
            out.append((s, e, v)); continue
        if s < a:
            out.append((s, a, v))
        if b < e:
            out.append((b, e, v))
    return out


def _marca(segs, a, b, vel):
    out = []
    for s, e, v in segs:
        if b <= s or a >= e or v != 1:
            out.append((s, e, v)); continue
        if s < a:
            out.append((s, a, v))
        out.append((max(s, a), min(e, b), vel))
        if b < e:
            out.append((b, e, v))
    return out


def edl():
    segs = [(P.INICIO, P.FIM, 1.0)]
    for a, b in P.CORTES:
        segs = _subtrai(segs, a, b)
    for a, b in silencios():
        d = b - a
        if d <= P.PAUSA_MIN or any(x <= a < y for x, y in P.SEM_ACELERAR):
            continue
        if d < P.ACELERA_MIN:
            m = P.PAUSA_FICA / 2
            segs = _subtrai(segs, a + m, b - m)
        else:
            a2, b2 = a + 0.12, b - 0.12
            dur = min(max(P.ACELERA_DUR[0], (b2 - a2) / 6), P.ACELERA_DUR[1])
            segs = _marca(segs, a2, b2, (b2 - a2) / dur)
    out, oa = [], 0
    for s, e, v in sorted(segs):
        fa, fb = round(s * FPS), round(e * FPS)
        n = round((fb - fa) / v)
        if n < 4:
            continue
        out.append({'fa': fa, 'fb': fb, 'v': round(v, 4), 'oa': oa, 'n': n})
        oa += n
    return out


def src_para_out(e, t):
    f = t * FPS
    for s in e:
        if f < s['fa']:
            return s['oa'] / FPS
        if f < s['fb']:
            return (s['oa'] + (f - s['fa']) / s['v']) / FPS
    return (e[-1]['oa'] + e[-1]['n']) / FPS


# ---------------------------------------------------------------- layout
def ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def lerp(a, b, k):
    if isinstance(a, tuple):
        return tuple(x + (y - x) * k for x, y in zip(a, b))
    return a + (b - a) * k


def estado(nome, foco):
    p = PRESETS[nome]
    return {'scr': p['scr'], 'sr': p['sr'], 'cam': p['cam'], 'cr': p['cr'], 'k': p['k'], 'foco': tuple(foco)}


def chaves(e):
    return [(src_para_out(e, t), estado(n, f), n) for t, n, f in P.LAYOUT]


def estado_em(ch, t):
    """estado interpolado; transição centrada na chave (TRANS segundos)."""
    i = bisect.bisect_right([c[0] for c in ch], t + P.TRANS / 2) - 1
    i = max(0, i)
    a, st, nome = ch[i]
    st = dict(st)
    if i > 0 and t < a + P.TRANS / 2:
        k = ease((t - (a - P.TRANS / 2)) / P.TRANS)
        ant = ch[i - 1][1]
        st = {x: lerp(ant[x], st[x], k) for x in st}
    # aproximação lenta da câmera enquanto fala (layout cam)
    if nome == 'cam':
        fim = ch[i + 1][0] if i + 1 < len(ch) else a + 30
        st['k'] = st['k'] * (1 - 0.14 * ease((t - a) / max(4.0, fim - a)))
    return st


def ajusta_foco(S, D):
    """S com a proporção de D, dentro da TELA."""
    x0, y0, x1, y1 = S
    dw, dh = D[2] - D[0], D[3] - D[1]
    asp = dw / dh
    cx, cy, w, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    if w / h < asp:
        w = h * asp
    else:
        h = w / asp
    tw, th = P.TELA[2] - P.TELA[0], P.TELA[3] - P.TELA[1]
    if w > tw:
        w, h = tw, tw / asp
    if h > th:
        h, w = th, th * asp
    cx = min(max(cx, P.TELA[0] + w / 2), P.TELA[2] - w / 2)
    cy = min(max(cy, P.TELA[1] + h / 2), P.TELA[3] - h / 2)
    return cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2


# ---------------------------------------------------------------- desenho
@lru_cache(maxsize=96)
def mascara(w, h, r):
    m = np.zeros((h, w), np.uint8)
    r = int(min(r, w // 2, h // 2))
    if r <= 0:
        return np.ones((h, w), np.float32)
    cv2.rectangle(m, (r, 0), (w - 1 - r, h - 1), 255, -1)
    cv2.rectangle(m, (0, r), (w - 1, h - 1 - r), 255, -1)
    for cx, cy in ((r, r), (w - 1 - r, r), (r, h - 1 - r), (w - 1 - r, h - 1 - r)):
        cv2.circle(m, (cx, cy), r, 255, -1, cv2.LINE_AA)
    return m.astype(np.float32) / 255


@lru_cache(maxsize=96)
def sombra(w, h, r):
    pad = 40
    m = np.zeros((h + 2 * pad, w + 2 * pad), np.float32)
    m[pad:pad + h, pad:pad + w] = mascara(w, h, r)
    return cv2.GaussianBlur(m, (0, 0), 16), pad


def cola(dst, patch, x0, y0, m, sombra_on=True, anel=0):
    h, w = patch.shape[:2]
    if sombra_on:
        s, pad = sombra(w, h, int(round(min(w, h) * 0 + cache_r[0])))
        sx0, sy0 = x0 - pad, y0 - pad + 12
        ax0, ay0 = max(0, sx0), max(0, sy0)
        ax1, ay1 = min(W, sx0 + s.shape[1]), min(H, sy0 + s.shape[0])
        if ax1 > ax0 and ay1 > ay0:
            ss = s[ay0 - sy0:ay1 - sy0, ax0 - sx0:ax1 - sx0][..., None] * 0.22
            reg = dst[ay0:ay1, ax0:ax1].astype(np.float32)
            dst[ay0:ay1, ax0:ax1] = (reg * (1 - ss)).astype(np.uint8)
    if anel:
        R = int(cache_r[0])
        wr, hr = w + 2 * anel, h + 2 * anel
        ma = mascara(wr, hr, R + anel)
        gx = np.linspace(0, 1, wr, dtype=np.float32)[None, :, None]
        cor = (1 - gx) * COR_A + gx * COR_B
        rx0, ry0 = x0 - anel, y0 - anel
        reg = dst[ry0:ry0 + hr, rx0:rx0 + wr].astype(np.float32)
        a = ma[..., None]
        dst[ry0:ry0 + hr, rx0:rx0 + wr] = (cor * a + reg * (1 - a)).astype(np.uint8)
    reg = dst[y0:y0 + h, x0:x0 + w].astype(np.float32)
    a = m[..., None]
    dst[y0:y0 + h, x0:x0 + w] = (patch * a + reg * (1 - a)).astype(np.uint8)


cache_r = [0]


def limpa(src):
    """tira a câmera do Vids de cima da tela e os cantos arredondados da moldura."""
    src[241:724, 1430:1655] = src[241:724, 1427:1428]
    x0, y0, x1, y1 = P.TELA
    for cx, cy, dx, dy in ((x0, y0, 1, 1), (x1 - 1, y0, -1, 1), (x0, y1 - 1, 1, -1), (x1 - 1, y1 - 1, -1, -1)):
        for j in range(30):
            y = cy + dy * j
            ref = src[y, cx + dx * 32]
            for i in range(30):
                x = cx + dx * i
                if (i - 29) ** 2 + (j - 29) ** 2 > 29 ** 2 and src[y, x].mean() > 150:
                    src[y, x] = ref
    return src


def tela(dst, src, st):
    D = tuple(int(round(v)) for v in st['scr'])
    S = ajusta_foco(st['foco'], D)
    dw, dh = D[2] - D[0], D[3] - D[1]
    s = dw / (S[2] - S[0])
    M = np.float32([[s, 0, -S[0] * s], [0, s, -S[1] * s]])
    patch = cv2.warpAffine(src, M, (dw, dh), flags=cv2.INTER_LANCZOS4 if s > 1.05 else cv2.INTER_AREA,
                           borderMode=cv2.BORDER_REPLICATE)
    if s > 1.3:
        bl = cv2.GaussianBlur(patch, (0, 0), 1.1)
        patch = cv2.addWeighted(patch, 1.3, bl, -0.3, 0)
    r = int(round(st['sr']))
    if dw >= W - 2 and dh >= H - 2:
        dst[:] = patch
        return dst
    cache_r[0] = r
    cola(dst, patch, D[0], D[1], mascara(dw, dh, r))
    return dst


# rosto suavizado
_rosto = None


def rosto(ts):
    global _rosto
    if _rosto is None:
        r = np.array(json.load(open(T('rosto.json'))), np.float32)
        k = np.ones(7, np.float32) / 7           # média de 3,5 s (2 por segundo)
        pad = lambda v: np.convolve(np.pad(v, 3, mode='edge'), k, 'valid')
        _rosto = (r[:, 0], pad(r[:, 1]), pad(r[:, 2]), pad(r[:, 3]))
    t, x, y, l = _rosto
    return float(np.interp(ts, t, x)), float(np.interp(ts, t, y)), float(np.interp(ts, t, l))


def camera(dst, src, st, ts):
    D = tuple(int(round(v)) for v in st['cam'])
    d = D[2] - D[0]
    L = (CAM[2] - CAM[0] - 8) * st['k']
    fx, fy, fl = rosto(ts)
    cx, cy = fx, fy + 0.22 * fl                          # rosto um pouco acima do centro
    cx = min(max(cx, CAM[0] + 4 + L / 2), CAM[2] - 4 - L / 2)
    cy = min(max(cy, CAM[1] + 4 + L / 2), CAM[3] - 4 - L / 2)
    s = d / L
    M = np.float32([[s, 0, -(cx - L / 2) * s], [0, s, -(cy - L / 2) * s]])
    patch = cv2.warpAffine(src, M, (d, d), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    if s > 1.25:
        bl = cv2.GaussianBlur(patch, (0, 0), 1.0)
        patch = cv2.addWeighted(patch, 1.25, bl, -0.25, 0)
    r = int(round(d * st['cr']))
    cache_r[0] = r
    cola(dst, patch, D[0], D[1], mascara(d, d, r), anel=5)
    return dst


# ---------------------------------------------------------------- desfoque
def caixas_sensiveis():
    spans = []
    if os.path.exists(T('ocr_hits.json')):
        for h in json.load(open(T('ocr_hits.json'))):
            if h.get('ignora'):
                continue
            c = h['caixa']
            spans.append([h['t'] - 0.6, h['t'] + 0.6, [c[0] - 6, c[1] - 4, c[2] + 6, c[3] + 4]])
    for a, b, c in P.BORROES:
        spans.append([a, b, list(c)])
    if os.path.exists(T('borroes_extra.json')):
        for a, b, c in json.load(open(T('borroes_extra.json'))):
            spans.append([a, b, list(c)])
    return spans


# nome da loja (KEIMPORTS) no texto do Claude: procurado quadro a quadro por modelo
MODELOS = [('kei_serif.png', (290.0, 720.0)), ('kei_sans.png', (290.0, 720.0))]
_mod = None


def caixas_modelo(src, ts):
    global _mod
    if _mod is None:
        _mod = [(cv2.imread(T(n), cv2.IMREAD_GRAYSCALE), j) for n, j in MODELOS]
    cx, g = [], None
    for tpl, (a, b) in _mod:
        if not (a <= ts < b):
            continue
        if g is None:
            x0, y0, x1, y1 = P.TELA
            g = cv2.cvtColor(src[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY)
        res = cv2.matchTemplate(g, tpl, cv2.TM_CCOEFF_NORMED)
        ys, xs = (res > 0.72).nonzero()
        for y, x in zip(ys, xs):
            cx.append([P.TELA[0] + x - 8, P.TELA[1] + y - 5, P.TELA[0] + x + tpl.shape[1] + 8, P.TELA[1] + y + tpl.shape[0] + 5])
    return cx


def desfoca(q, caixas):
    for x0, y0, x1, y1 in caixas:
        x0, y0, x1, y1 = max(0, int(x0)), max(0, int(y0)), min(W, int(x1)), min(H, int(y1))
        roi = q[y0:y1, x0:x1]
        if roi.size == 0:
            continue
        h, w = roi.shape[:2]
        pe = cv2.resize(roi, (max(1, w // 12), max(1, h // 12)), interpolation=cv2.INTER_AREA)
        bl = cv2.GaussianBlur(cv2.resize(pe, (w, h), interpolation=cv2.INTER_LINEAR), (0, 0), 5)
        m = np.zeros((h, w), np.float32)
        cv2.rectangle(m, (2, 2), (w - 3, h - 3), 1.0, -1)
        m = cv2.GaussianBlur(m, (0, 0), 2)[..., None]
        q[y0:y1, x0:x1] = (bl * m + roi * (1 - m)).astype(np.uint8)
    return q


# ---------------------------------------------------------------- motions
class Motion:
    def __init__(self, nome, t0, cheia=False, segura=False):
        self.pasta = T('mot', nome)
        self.n = len(glob.glob(os.path.join(self.pasta, 'f_*.png')))
        arq = os.path.join(self.pasta, 'pos.json')
        pos = json.load(open(arq)) if os.path.exists(arq) else {'x': 0, 'y': 0}
        if not os.path.exists(arq):
            self.n = 0
        self.x, self.y = pos['x'], pos['y']
        self.t0, self.cheia, self.segura = t0, cheia, segura
        self._i, self._im = -1, None

    def ativo(self, t):
        return self.n and self.t0 <= t < self.t0 + (10 ** 6 if self.segura else self.n / FPS)

    def aplica(self, dst, t):
        i = min(self.n - 1, int((t - self.t0) * FPS))
        if i != self._i:
            im = cv2.imread(os.path.join(self.pasta, 'f_%05d.png' % i), cv2.IMREAD_UNCHANGED)
            if im.shape[2] == 3:
                im = np.dstack([im, np.full(im.shape[:2], 255, np.uint8)])
            self._i, self._im = i, im
        im = self._im
        h, w = im.shape[:2]
        reg = dst[self.y:self.y + h, self.x:self.x + w].astype(np.float32)
        a = im[..., 3:4].astype(np.float32) / 255
        dst[self.y:self.y + h, self.x:self.x + w] = (im[..., :3] * a + reg * (1 - a)).astype(np.uint8)
        return dst


def motions(e):
    o = lambda t: src_para_out(e, t)
    lista = [Motion('intro', o(P.INTRO), cheia=True), Motion('final', o(P.FINAL), cheia=True, segura=True),
             Motion('credito', o(P.CREDITO)), Motion('nome', o(P.NOME))]
    for c in P.CAPITULOS:
        lista.append(Motion('cap%d' % c['num'], o(c['src'])))
    for d in P.DESTAQUES:
        lista.append(Motion('dest_' + d['id'], o(d['src'])))
    for t in P.CTA:
        lista.append(Motion('cta', o(t)))
    return lista


# ---------------------------------------------------------------- render
def compoe(src, ts, to, st, cx, mots, acel):
    cam_src = src
    src = limpa(src.copy())
    cx = cx + caixas_modelo(src, ts)
    if cx:
        src = desfoca(src, cx)
    q = FUNDO.copy()
    q = tela(q, src, st)
    ativos = [m for m in mots if m.ativo(to)]
    for m in ativos:
        if m.cheia:
            q = m.aplica(q, to)
    q = camera(q, cam_src, st, ts)
    for m in ativos:
        if not m.cheia:
            q = m.aplica(q, to)
    if acel is not None:
        q = acel.aplica(q, 0)
    return q


class Selo:
    """selo estático "acelerado" (primeiro quadro da peça)."""
    def __init__(self):
        self.m = Motion('acel', 0)

    def aplica(self, q, _):
        return self.m.aplica(q, 0.0)


def parte(i, n):
    e = json.load(open(T('edl.json')))
    tot = e[-1]['oa'] + e[-1]['n']
    o0, o1 = tot * i // n, tot * (i + 1) // n
    segs = [s for s in e if s['oa'] + s['n'] > o0 and s['oa'] < o1]
    spans = caixas_sensiveis()
    ch = chaves(e)
    mots = motions(e)
    selo = Selo()
    s0 = segs[0]
    f_ini = s0['fa'] + int(max(0, o0 - s0['oa']) * s0['v'])
    dec = subprocess.Popen(['ffmpeg', '-v', 'error', '-ss', '%.4f' % (f_ini / FPS), '-i', BRUTO, '-f', 'rawvideo',
                            '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
    saida = T('parte_%d.mp4' % i)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}',
                            '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18',
                            '-pix_fmt', 'yuv420p', '-g', '60', saida], stdin=subprocess.PIPE)
    tam = W * H * 3
    f = f_ini
    buf = None
    feitos = 0
    for s in segs:
        k0 = max(0, o0 - s['oa'])
        k1 = min(s['n'], o1 - s['oa'])
        acel = selo if s['v'] > 1.01 and s['n'] >= 45 else None
        for k in range(k0, k1):
            alvo = s['fa'] + int(k * s['v'])
            while f <= alvo:
                buf = dec.stdout.read(tam)
                f += 1
            if buf is None or len(buf) < tam:
                break
            src = np.frombuffer(buf, np.uint8).reshape(H, W, 3).copy()
            ts = alvo / FPS
            to = (s['oa'] + k) / FPS
            cx = [c for a_, b_, c in spans if a_ <= ts < b_]
            q = compoe(src, ts, to, estado_em(ch, to), cx, mots, acel)
            enc.stdin.write(q.tobytes())
            feitos += 1
            if feitos % 1500 == 0:
                print('parte', i, feitos, flush=True)
    dec.kill()
    enc.stdin.close()
    enc.wait()
    print('parte', i, 'quadros', feitos, 'esperado', o1 - o0)


def quadro(to):
    """renderiza um quadro do vídeo final (tempo de saída) para conferir."""
    e = json.load(open(T('edl.json')))
    f_out = int(to * FPS)
    s = next(x for x in e if x['oa'] <= f_out < x['oa'] + x['n'])
    alvo = s['fa'] + int((f_out - s['oa']) * s['v'])
    out = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '%.4f' % (alvo / FPS), '-i', BRUTO, '-frames:v', '1',
                          '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    src = np.frombuffer(out, np.uint8).reshape(H, W, 3).copy()
    ts = alvo / FPS
    cx = [c for a_, b_, c in caixas_sensiveis() if a_ <= ts < b_]
    acel = Selo() if s['v'] > 1.01 and s['n'] >= 45 else None
    q = compoe(src, ts, to, estado_em(chaves(e), to), cx, motions(e), acel)
    nome = T('q_%07.2f.jpg' % to)
    cv2.imwrite(nome, q, [cv2.IMWRITE_JPEG_QUALITY, 88])
    print(nome, 'bruto %.2f' % ts)


def audio():
    e = json.load(open(T('edl.json')))
    with wave.open(T('audio48.wav')) as w:
        sr = w.getframerate()
        x = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32)
    fade = int(0.008 * sr)
    rampa = np.linspace(0, 1, fade, dtype=np.float32)
    pedacos = []
    for s in e:
        n = s['n'] * sr // FPS
        if s['v'] > 1.01:
            pedacos.append(np.zeros(n, np.float32))
            continue
        a = s['fa'] * sr // FPS
        p = x[a:a + n].copy()
        if len(p) < n:
            p = np.pad(p, (0, n - len(p)))
        p[:fade] *= rampa
        p[-fade:] *= rampa[::-1]
        pedacos.append(p)
    y = np.concatenate(pedacos)
    with wave.open(T('audio_final.wav'), 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(np.clip(y, -32768, 32767).astype(np.int16).tobytes())
    print('áudio', round(len(y) / sr, 2), 's')


def junta(n):
    lst = T('partes.txt')
    open(lst, 'w').write(''.join("file '%s'\n" % T('parte_%d.mp4' % i) for i in range(n)))
    saida = os.path.join(AQUI, 'expedicao_final.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-i', T('audio_final.wav'),
                    '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest',
                    '-movflags', '+faststart', saida], check=True)
    print(saida)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'edl':
        e = edl()
        json.dump(e, open(T('edl.json'), 'w'))
        tot = (e[-1]['oa'] + e[-1]['n']) / FPS
        ac = [s for s in e if s['v'] > 1.01]
        print('segmentos', len(e), '| acelerados', len(ac), '| duração final %.1f s (%d:%02d)' % (tot, tot // 60, tot % 60))
        for s in ac:
            print('  acelera %.1f-%.1f  %.1fx -> %.1f s' % (s['fa'] / FPS, s['fb'] / FPS, s['v'], s['n'] / FPS))
    elif cmd == 'quadro':
        for t in sys.argv[2:]:
            quadro(float(t))
    elif cmd == 'parte':
        parte(int(sys.argv[2]), int(sys.argv[3]))
    elif cmd == 'audio':
        audio()
    elif cmd == 'junta':
        junta(int(sys.argv[2]))
