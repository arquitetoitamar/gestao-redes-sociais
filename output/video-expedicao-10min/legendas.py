"""Legenda para o YouTube no tempo do vídeo editado (palavras do whisper passadas pela EDL).
uso: python3 legendas.py -> legendas_youtube.srt
"""
import json, os, re
import monta as M
AQUI = os.path.dirname(os.path.abspath(__file__))
e = json.load(open(M.T('edl.json')))
ws = json.load(open(M.T('palavras.json')))
FIX = {'cloud': 'Claude', 'cláudio': 'Claude', 'conect': 'Connect', 'conecte': 'Connect', 'rp': 'ERP', 'rps': 'ERPs',
       'pipagem': 'bipagem', 'list': 'Olist', 'tini': 'Tiny', 'shen': 'Shein', 'pronto': 'pronto', 'icp': 'MCP'}


def dentro(t):
    f = t * M.FPS
    for s in e:
        if s['fa'] <= f < s['fb']:
            return s['v'] <= 1.01
    return False


out = []
for a, b, w in ws:
    if 'Legenda' in w or not dentro((a + b) / 2):
        continue
    if re.fullmatch(r'ó', w) and out and out[-1][2] == 'ó':
        continue
    lw = w.lower().strip('.,?!')
    if lw in FIX:
        w = w.replace(w.strip('.,?!'), FIX[lw])
    if lw == 'se' and out and out[-1][2].lower().startswith('marketplace'):
        continue                                  # "marketplace se conecte" -> "Marketplace Connect"
    out.append([M.src_para_out(e, a), M.src_para_out(e, b), w])

blocos, cur = [], []
for o in out:
    txt = ' '.join(x[2] for x in cur + [o])
    if cur and (len(txt) > 84 or o[0] - cur[-1][1] > 0.7 or o[1] - cur[0][0] > 4.2):
        blocos.append(cur); cur = []
    cur.append(o)
blocos.append(cur)


def ts(t):
    ms = int(round(t * 1000))
    return '%02d:%02d:%02d,%03d' % (ms // 3600000, ms // 60000 % 60, ms // 1000 % 60, ms % 1000)


linhas = []
for i, b in enumerate(blocos, 1):
    txt = ' '.join(x[2] for x in b)
    if len(txt) > 42:                              # duas linhas equilibradas
        meio = len(txt) // 2
        k = min((m.start() for m in re.finditer(' ', txt)), key=lambda p: abs(p - meio))
        txt = txt[:k] + '\n' + txt[k + 1:]
    fim = max(b[-1][1], b[0][0] + 0.8)
    linhas.append('%d\n%s --> %s\n%s\n' % (i, ts(b[0][0]), ts(fim), txt))
open(os.path.join(AQUI, 'legendas_youtube.srt'), 'w').write('\n'.join(linhas))
print(len(blocos), 'legendas')
