"""Reel "Como conectar o Muse da Meta no Marketplace Connect" (sem narração: texto, bonequinho e trilha).
Pré-requisito: python3 clipes.py <gravação.MP4>  (gera trab/clip/* e trab/clipes.json)
Uso: python3 reel.py            -> videos/muse_conectar_{ig,yt,tt}.mp4 + trab/folha.jpg
"""
import json, os, shutil, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__)); T = lambda *p: os.path.join(AQUI, 'trab', *p)
REPO = os.path.abspath(os.path.join(AQUI, '../..'))
ASSETS = os.path.join(REPO, 'output/animacao-connect-2min/assets')
SFX = os.path.join(REPO, '.agents/skills/media-use/audio/assets/sfx')
FPS = 30; LARG = 740; MAXH = 1040  # largura do vídeo dentro do celular e altura útil máxima

INFO = json.load(open(T('clipes.json')))
PASSOS = [  # clipe, pílula, título, dica do bonequinho
    ('c1_painel', 'p-verde', 'PASSO 1 · NO PAINEL', 'Agentes IA → Integrar com Muse → <b>Copiar prompt</b>', 'Tá tudo prontinho pra copiar 📋'),
    ('c2_prompt', 'p-azul', 'PASSO 2 · NO MUSE', 'Cole o prompt na conversa com o <i>Muse</i>', 'Aí eu peço a chave numa página segura 🔒'),
    ('c4_chave', 'p-verde', 'PASSO 2 · NO PAINEL', 'Volte ao painel e toque em <b>Copiar chave</b>', 'Chave é senha: nada de print! 🙈'),
    ('c5_segura', 'p-azul', 'PASSO 2 · NO MUSE', 'Cole a chave na página segura e toque em <b>Adicionar</b>', 'Nunca cole a chave na conversa ⚠️'),
    ('c6_permite', 'p-azul', 'PASSO 3 · NO MUSE', 'Permita o acesso ao <b>Marketplace Connect</b>', 'Quase lá! 🚀'),
]
PAN = {'c1_painel': ('topo', 'fundo'), 'c4_chave': ('fundo', 'fundo'), 'c6_permite': ('fundo', 'fundo'), 'c8_acoes': ('topo', 'fundo')}
BARRAS = [('Mercado Livre', 486), ('Shopee', 368), ('TikTok Shop', 287), ('Olist', 239), ('Amazon', 165), ('Magalu', 108)]
CTA = {
    'ig': '<div class="grande">Comente<br><b>CONNECT</b></div><div class="sub" style="text-align:center">que eu te mando o link no direct 📩</div>',
    'yt': '<div class="grande">Saiba mais no<br><b>link da descrição</b></div><div style="text-align:center"><span class="link">marketplaces.tiops.com.br</span></div>',
    'tt': '<div class="grande">Saiba mais no<br><b>link da bio</b></div><div style="text-align:center"><span class="link">marketplaces.tiops.com.br</span></div>',
}


def cronograma():
    t = 6.6; passos = []
    for clip, *_ in PASSOS:
        i = INFO[clip]; h = round(i['h'] * LARG / 820); vis = min(h, MAXH)
        a, b = PAN.get(clip, ('topo', 'topo')); pan = [0 if a == 'topo' else vis - h, 0 if b == 'topo' else vis - h]
        passos.append({'clip': clip, 't': round(t, 3), 'dur': i['dur'], 'n': i['n'], 'cardH': vis + 20, 'pan': pan}); t += i['dur']
    con = {'t': round(t, 3)}; t += 2.8
    i = INFO['c8_acoes']; h = round(i['h'] * LARG / 820); vis = min(h, MAXH)
    ac = {'clip': 'c8_acoes', 't': round(t, 3), 'dur': i['dur'], 'n': i['n'], 'cardH': vis + 20, 'pan': [0, vis - h]}; t += i['dur']
    bar = {'t': round(t, 3)}; t += 4.0
    cta = {'t': round(t, 3)}; t += 4.0
    return {'cenas': [{'t': 0}, {'t': passos[0]['t']}], 'passos': passos, 'conectado': con, 'acoes': ac, 'barras': bar, 'cta': cta,
            'dur': round(t, 3)}


def logo(id_, x, y, w, h, conteudo, ok=False):
    return ('<div class="abs logo" id="%s" style="left:%dpx;top:%dpx;width:%dpx;height:%dpx">%s%s</div>'
            % (id_, x, y, w, h, conteudo, '<div class="ok">✓</div>' if ok else ''))


IMG = lambda n: '<img src="assets/%s">' % n
MAG = '<span class="chip" style="color:#0086ff">Magalu</span>'
OLI = '<span class="chip" style="color:#1f2b8f">Olist</span>'


def corpo(C, var):
    h = []
    # 0 gancho
    h.append('<div class="abs tit" id="t0"><span class="pill p-azul">NOVO · IA DA META</span>'
             '<h1>O <i>Muse</i> da Meta agora conversa com as suas <b>lojas</b></h1></div>')
    h.append('<img class="abs mas" id="m0" src="../img/muse_fala.png" style="left:250px;top:1150px;width:600px">')
    h.append(logo('lg1', 50, 1180, 190, 190, IMG('ml.png')) + logo('lg2', 850, 1150, 180, 190, IMG('shopee.png'))
             + logo('lg3', 60, 1430, 170, 170, IMG('tiktokshop.svg')) + logo('lg4', 850, 1420, 180, 140, IMG('amazon.png'))
             + logo('lg5', 70, 1660, 200, 100, MAG))
    quem_m = '<div class="who"><img src="../img/muse_fala.png">MUSE</div>'
    h.append('<div class="abs bal b-muse" id="b1" style="left:60px;top:560px">%sOi, Mercado Livre! Tem pedido sem nota?</div>' % quem_m)
    h.append('<div class="abs bal b-ml" id="b2" style="right:70px;top:820px"><div class="who">MERCADO LIVRE</div>Tem sim! Já emito ✅</div>')
    h.append('<div class="abs bal b-muse" id="b3" style="left:60px;top:560px">%sShopee, chegou pergunta de cliente?</div>' % quem_m)
    h.append('<div class="abs bal b-sh" id="b4" style="right:70px;top:820px"><div class="who">SHOPEE</div>Duas! Já respondo 💬</div>')
    h.append('<div class="abs" id="c0" style="left:0;width:1080px;top:1030px;text-align:center;opacity:0"><span class="pill p-laranja" '
             'style="font-size:34px;padding:16px 34px">Veja como ligar em 3 passos 👇</span></div>')
    # passos (celular + títulos + dicas)
    imgs = ''.join('<img id="img_%s">' % p['clip'] for p in C['passos'] + [C['acoes']])
    h.append('<div class="abs card" id="card" style="top:430px">%s</div>' % imgs)
    h.append('<img class="abs mas" id="mp" src="../img/muse_fala.png" style="left:0;top:1440px;width:340px">')
    for i, (clip, cor, pill, tit, dica) in enumerate(PASSOS):
        h.append('<div class="abs tit" id="tp%d" style="top:120px"><span class="pill %s">%s</span><h1>%s</h1></div>' % (i, cor, pill, tit))
        h.append('<div class="abs bal b-dica" id="dp%d" style="left:300px;top:1530px">%s</div>' % (i, dica))
    # conectado
    h.append('<div class="abs tit" id="tk" style="top:230px;text-align:center"><h1 style="font-size:96px">Pronto:<br><b>conectado!</b></h1></div>')
    h.append('<img class="abs mas" id="mk" src="../img/muse_festa.png" style="left:230px;top:820px;width:620px">')
    h.append(logo('k1', 60, 620, 180, 170, IMG('ml.png'), 1) + logo('k2', 840, 620, 180, 170, IMG('shopee.png'), 1)
             + logo('k3', 40, 960, 170, 170, IMG('tiktokshop.svg'), 1) + logo('k4', 860, 960, 180, 140, IMG('amazon.png'), 1)
             + logo('k5', 60, 1320, 200, 110, MAG, 1) + logo('k6', 830, 1320, 200, 110, OLI, 1))
    # ações (gravação)
    h.append('<div class="abs tit" id="ta" style="top:120px"><span class="pill p-verde">AGORA É SÓ PEDIR</span>'
             '<h1>Pergunte o que dá pra fazer nas suas <b>lojas</b></h1></div>')
    h.append('<div class="abs bal b-dica" id="da" style="left:300px;top:1530px">Mais de 1.900 ações 💪</div>')
    # barras
    mx = max(v for _, v in BARRAS)
    barras = ''.join('<div class="barra" data-v="%d" data-w="%d"><div class="nm">%s</div><div class="tr"></div><div class="n">0</div></div>'
                     % (v, round(480 * v / mx), n) for n, v in BARRAS)
    h.append('<div class="abs tit" id="tr" style="top:150px"><h1>Mais de <b>1.900 ações</b> nas suas lojas</h1></div>')
    h.append('<div class="abs" style="left:30px;top:470px">%s</div>' % barras)
    h.append('<div class="abs sub" id="sr" style="left:60px;top:1000px;width:960px;opacity:0">Anúncio, preço, estoque, pedido, pergunta e nota fiscal: '
             'tudo pela conversa.</div>')
    h.append('<img class="abs mas" id="mr" src="../img/muse_notebook.png" style="left:310px;top:1220px;width:480px">')
    # CTA
    h.append('<div class="abs cta" id="cf" style="left:0;width:1080px;top:300px">%s</div>' % CTA[var])
    h.append('<img class="abs mas" id="mf" src="../img/muse_aceno.png" style="left:250px;top:1020px;width:580px">')
    return '\n'.join(h)


def html(C, var):
    s = open(os.path.join(AQUI, 'template.html'), encoding='utf-8').read()
    s = s.replace('__GSAP__', 'assets/gsap.min.js').replace('__CORPO__', corpo(C, var)).replace('__CFG__', json.dumps(C))
    p = T('reel_%s.html' % var); open(p, 'w', encoding='utf-8').write(s); return p


def faixa(args):
    pagina, tempos, nomes = args
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel='chrome', headless=True, args=['--allow-file-access-from-files'])
        pg = b.new_page(viewport={'width': 1080, 'height': 1920})
        pg.goto('file://' + pagina, wait_until='networkidle'); pg.evaluate('document.fonts.ready'); pg.wait_for_timeout(500)
        for tt, n in zip(tempos, nomes):
            pg.evaluate('t=>window.seek(t)', tt); pg.screenshot(path=n, type='jpeg', quality=92)
        b.close()
    return len(tempos)


def render(pagina, i0, i1, pasta, k=2):
    os.makedirs(pasta, exist_ok=True)
    idx = list(range(i0, i1)); partes = [idx[j::k] for j in range(k)]
    jobs = [(pagina, [i / FPS for i in pt], [os.path.join(pasta, 'q_%05d.jpg' % i) for i in pt]) for pt in partes]
    with ProcessPoolExecutor(k) as ex:
        return sum(ex.map(faixa, jobs))


def audio(C):
    SR = 48000; N = int(C['dur'] * SR); rng = np.random.default_rng(3)
    from scipy.signal import butter, sosfilt
    lp = lambda x, f: sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
    hp = lambda x, f: sosfilt(butter(2, f, 'high', fs=SR, output='sos'), x)
    def ler(p):
        raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
        return np.frombuffer(raw, np.float32).astype(np.float64)
    def add(buf, x, t0, g=1.0):
        i = int(t0 * SR); x = x[:max(0, len(buf) - i)]; buf[i:i + len(x)] += g * x
    bpm = 118; beat = 60 / bpm; m = np.zeros(N)
    def kick():
        tt = np.arange(int(.3 * SR)) / SR; f = 50 + 95 * np.exp(-tt * 30); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9)
    def hat():
        tt = np.arange(int(.05 * SR)) / SR; return hp(rng.standard_normal(len(tt)), 7500) * np.exp(-tt * 75)
    def pluck(f, d=.32):
        tt = np.arange(int(d * SR)) / SR; return (np.sin(2 * np.pi * f * tt) + .3 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 9)
    def pad(fs, d):
        tt = np.arange(int(d * SR)) / SR
        x = sum(np.sin(2 * np.pi * f * mm * tt + rng.uniform(0, 6)) for f in fs for mm in (1, 1.004))
        return lp(x, 1800) * np.minimum(1, tt / .3) * np.minimum(1, (d - tt) / .4)
    prog = [(261.6, 329.6, 392.0), (220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (196.0, 246.9, 293.7)]  # Dó Lá- Fá Sol
    mel = [523.3, 659.3, 784.0, 659.3, 587.3, 523.3, 440.0, 523.3]
    b = 0; tb = 0.0
    while tb < C['dur']:
        c = int(b // 8) % 4
        if b % 8 == 0: add(m, pad(prog[c], 8 * beat), tb, .045)
        add(m, kick(), tb, .5 if b % 2 == 0 else .25)
        add(m, hat(), tb + beat / 2, .12)
        add(m, pluck(prog[c][0] / 2, .4), tb, .12)
        if b % 2 == 1: add(m, pluck(mel[(b // 2) % 8], .3), tb, .05)
        b += 1; tb += beat
    m = m / (np.max(np.abs(m)) + 1e-9) * .32
    fade = np.ones(N); nf = int(1.2 * SR); fade[-nf:] = np.linspace(1, 0, nf); m *= fade
    fx = np.zeros(N); s = lambda n: ler(os.path.join(SFX, n))
    pop, wh, ch, ping, sp = s('pop.mp3'), s('whoosh-short.mp3'), s('chime.mp3'), s('ping.mp3'), s('sparkle.mp3')
    for t in (.95, 2.05, 3.2, 4.3): add(fx, pop, t, .5)
    for t in [p['t'] for p in C['passos']] + [C['conectado']['t'], C['acoes']['t'], C['barras']['t'], C['cta']['t']]: add(fx, wh, t - .1, .35)
    for p in C['passos']: add(fx, pop, p['t'] + .55, .3)
    add(fx, ch, C['conectado']['t'] + .1, .45); add(fx, sp, C['conectado']['t'] + .9, .3)
    add(fx, ping, C['cta']['t'] + .25, .4)
    mix = m + fx; mix = mix / max(1.0, np.max(np.abs(mix)) / .9)
    from scipy.io import wavfile
    wavfile.write(T('audio.wav'), SR, np.stack([mix, mix], 1).astype(np.float32))


def encode(pasta, saida):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', os.path.join(pasta, 'q_%05d.jpg'), '-i', T('audio.wav'),
                    '-map', '0:v', '-map', '1:a', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p',
                    '-af', 'loudnorm=I=-14:TP=-1.5:LRA=7', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k', '-shortest',
                    '-movflags', '+faststart', saida], check=True)


def main():
    C = cronograma(); json.dump(C, open(T('cronograma.json'), 'w'), indent=1)
    os.makedirs(T('assets'), exist_ok=True)
    for n in ('gsap.min.js', 'ml.png', 'shopee.png', 'amazon.png', 'tiktokshop.svg'):
        shutil.copy(os.path.join(ASSETS, n), T('assets', n))
    n = int(round(C['dur'] * FPS)); ncta = int(round(C['cta']['t'] * FPS))
    so = sys.argv[1:]  # opcional: lista de tempos para prévia
    if so:
        p = html(C, 'ig'); idx = [int(float(x) * FPS) for x in so]
        faixa((p, [i / FPS for i in idx], [T('previa_%s.jpg' % x) for x in so])); return
    pags = {v: html(C, v) for v in ('ig', 'yt', 'tt')}
    feitos = len([f for f in os.listdir(T('q_base'))]) if os.path.isdir(T('q_base')) else 0
    if feitos < ncta:
        print('principal', render(pags['ig'], 0, ncta, T('q_base')))
    audio(C); os.makedirs(os.path.join(AQUI, 'videos'), exist_ok=True)
    for v in ('ig', 'yt', 'tt'):
        d = T('q_' + v); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
        for i in range(ncta): os.link(T('q_base', 'q_%05d.jpg' % i), os.path.join(d, 'q_%05d.jpg' % i))
        print(v, render(pags[v], ncta, n, d))
        encode(d, os.path.join(AQUI, 'videos', 'muse_conectar_%s.mp4' % v))
    from PIL import Image
    ts = [1.2, 4.6, C['passos'][0]['t'] + 3.5, C['passos'][1]['t'] + 3.5, C['passos'][3]['t'] + 3.0, C['conectado']['t'] + 1.8,
          C['acoes']['t'] + 2.5, C['barras']['t'] + 2.5, C['cta']['t'] + 2.0]
    ims = [Image.open(T('q_ig', 'q_%05d.jpg' % min(n - 1, int(x * FPS)))).resize((270, 480)) for x in ts]
    f = Image.new('RGB', (270 * len(ims), 480)); [f.paste(im, (i * 270, 0)) for i, im in enumerate(ims)]
    f.save(T('folha.jpg'), quality=86); print('ok', C['dur'], 's')


if __name__ == '__main__':
    main()
