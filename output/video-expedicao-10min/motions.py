"""Motions do vídeo da expedição (fundo branco, cores do Marketplace Connect).

Cada peça é HTML + GSAP, renderizada quadro a quadro em PNG com transparência (Chrome headless).
uso: python3 motions.py [nome ...]   (sem nome = todas)  -> trab/mot/<nome>/f_00000.png + pos.json
"""
import json, os, sys
from concurrent.futures import ProcessPoolExecutor
import plano as P

AQUI = os.path.dirname(os.path.abspath(__file__))
SAIDA = os.path.join(AQUI, 'trab', 'mot')
FPS = 30

BASE = """<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700;800&display=block" rel="stylesheet">
<script src="https://cdnjs.cloudflare.com/ajax/libs/gsap/3.12.5/gsap.min.js"></script>
<style>
:root{--verde:#0fbf86;--azul:#4f6bff;--tinta:#0f172a;--cinza:#4b5563;--claro:#eef2f7}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:1920px;height:1080px;background:transparent;overflow:hidden;
  font-family:'Plus Jakarta Sans',-apple-system,sans-serif;-webkit-font-smoothing:antialiased;color:var(--tinta)}
.grad{background:linear-gradient(100deg,var(--verde),var(--azul))}
.gtxt{background:linear-gradient(100deg,var(--verde),var(--azul));-webkit-background-clip:text;color:transparent}
.pill{position:absolute;display:flex;align-items:center;gap:14px;border-radius:999px;font-weight:800;white-space:nowrap}
.card{position:absolute;background:#fff;border-radius:26px;box-shadow:0 18px 50px rgba(15,23,42,.16),0 2px 6px rgba(15,23,42,.06)}
.chip{display:inline-flex;align-items:center;gap:10px;padding:12px 22px;border-radius:999px;background:var(--claro);
  font-size:28px;font-weight:700;color:var(--tinta);margin:0 10px 12px 0}
.logo{width:44px;height:44px;flex:none}
</style></head><body>__CORPO__
<script>
const tl = gsap.timeline({paused:true});
__TL__
window.DUR = tl.duration();
window.seek = t => { tl.seek(t, false); };
</script></body></html>"""

LOGO = """<svg class="logo" viewBox="0 0 64 64">
<path d="M6 44 L6 20 L22 34 L32 25" stroke="#19e6a0" stroke-width="9" fill="none" stroke-linejoin="round" stroke-linecap="round"/>
<path d="M32 25 L42 34 L58 20 L58 44" stroke="#5a7cff" stroke-width="9" fill="none" stroke-linejoin="round" stroke-linecap="round"/></svg>"""

# lado direito livre: no layout "cam" a câmera ocupa x 300..1060
DIR = 'left:1130px;width:700px'


def peca_intro():
    corpo = f"""
<div id="fundo" style="position:absolute;inset:0;background:#fafbfc"></div>
<div id="brilho" class="grad" style="position:absolute;width:900px;height:900px;border-radius:50%;filter:blur(170px);opacity:.16;left:1200px;top:-200px"></div>
<div id="selo" class="pill" style="left:1120px;top:160px;padding:10px 22px 10px 12px;font-size:24px;background:#fff;box-shadow:0 6px 20px rgba(15,23,42,.08);color:var(--cinza)">{LOGO}CLAUDE + MARKETPLACE CONNECT</div>
<div id="t1" style="position:absolute;left:1120px;top:250px;font-weight:800;font-size:78px;line-height:1.04;letter-spacing:-2px;white-space:nowrap">Sistema de<br>expedição com IA<br><span id="t2" class="gtxt">em 10 minutos</span></div>
<div id="sub" style="position:absolute;left:1120px;width:740px;top:520px;color:var(--cinza);font-size:31px;font-weight:600;line-height:1.35">Nota fiscal, etiqueta, impressão automática e bipagem. Sem programar.</div>
<div id="chips" style="position:absolute;left:1120px;width:760px;top:640px">
 <span class="chip">🧾 Nota</span><span class="chip">🏷️ Etiqueta</span><span class="chip">🖨️ Impressão</span><span class="chip">📦 Bipagem</span></div>
"""
    tl = """
tl.from('#fundo',{opacity:0,duration:.35},0)
  .from('#brilho',{opacity:0,scale:.6,duration:1.2,ease:'power2.out'},0)
  .from('#selo',{y:24,opacity:0,duration:.45,ease:'power3.out'},.15)
  .from('#t1',{y:50,opacity:0,duration:.6,ease:'power3.out'},.3)
  .from('#t2',{opacity:0,duration:.5},.6)
  .from('#sub',{y:24,opacity:0,duration:.5},.8)
  .from('#chips .chip',{y:20,opacity:0,stagger:.08,duration:.4,ease:'back.out(2)'},1.0)
  .to('#brilho',{x:-160,y:80,duration:4.4,ease:'sine.inOut'},0)
  .to(['#selo','#t1','#t2','#sub','#chips'],{y:-30,opacity:0,stagger:.04,duration:.4,ease:'power2.in'},4.1)
  .to(['#fundo','#brilho'],{opacity:0,duration:.45},4.35);
"""
    return corpo, tl


def peca_final():
    L = P.LINKS
    linhas = [('🚀', 'Comece agora', L['comece']), ('💬', 'Comunidade no WhatsApp', L['whatsapp']),
              ('📸', 'Instagram', L['instagram']), ('🎵', 'TikTok', L['tiktok'])]
    itens = ''.join(f"""<div class="ln" style="display:flex;align-items:center;gap:20px;margin-bottom:22px">
  <div class="grad" style="width:68px;height:68px;border-radius:20px;display:flex;align-items:center;justify-content:center;font-size:34px;flex:none">{i}</div>
  <div><div style="font-size:24px;font-weight:600;color:var(--cinza)">{a}</div><div style="font-size:36px;font-weight:800;letter-spacing:-.5px">{b}</div></div></div>"""
                    for i, a, b in linhas)
    corpo = f"""
<div id="fundo" style="position:absolute;inset:0;background:#fafbfc"></div>
<div id="brilho" class="grad" style="position:absolute;width:900px;height:900px;border-radius:50%;filter:blur(170px);opacity:.14;left:1250px;top:350px"></div>
<div id="t" style="position:absolute;{DIR};top:150px;font-weight:800;font-size:64px;letter-spacing:-1.5px;line-height:1.05">Monte o seu<br><span class="gtxt">com a gente</span></div>
<div id="lista" style="position:absolute;{DIR};top:345px">{itens}</div>
<div id="ins" class="pill" style="left:1130px;top:830px;padding:14px 28px;font-size:28px;background:#ff2d2d;color:#fff">🔔 Inscreva-se no canal</div>
<div id="ds" style="position:absolute;{DIR};top:910px;color:var(--cinza);font-size:24px;font-weight:600">Todos os links estão na descrição</div>"""
    tl = """
tl.from('#fundo',{opacity:0,duration:.45},0)
  .from('#brilho',{opacity:0,duration:1},0)
  .from('#t',{y:40,opacity:0,duration:.55,ease:'power3.out'},.2)
  .from('#lista .ln',{x:60,opacity:0,stagger:.12,duration:.45,ease:'power3.out'},.45)
  .from('#ins',{scale:.6,opacity:0,duration:.5,ease:'back.out(2)'},1.0)
  .from('#ds',{opacity:0,duration:.4},1.2)
  .to('#ins',{scale:1.05,duration:.5,repeat:5,yoyo:true,ease:'sine.inOut'},1.6)
  .to({}, {duration:.1}, 7.0);
"""
    return corpo, tl


def peca_credito():
    corpo = """
<div id="box" class="pill" style="left:963px;top:852px;padding:12px 26px 12px 14px;font-size:26px;background:#fff;box-shadow:0 10px 30px rgba(15,23,42,.12)">
 <div class="grad" style="width:46px;height:46px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:24px">🎬</div>
 <span style="font-weight:600;color:var(--cinza)">Vídeo original:</span><span>@roque.ecom_</span></div>
<div id="tag" class="pill grad" style="left:963px;top:120px;padding:12px 26px;font-size:30px;color:#fff">Dá para fazer isso com IA?</div>"""
    tl = """
tl.from('#box',{y:40,opacity:0,duration:.5,ease:'back.out(1.6)'},.3)
  .from('#tag',{y:-30,opacity:0,duration:.5,ease:'back.out(1.6)'},.6)
  .to('#tag',{scale:1.04,duration:.6,repeat:9,yoyo:true,ease:'sine.inOut'},1.2)
  .to(['#box','#tag'],{opacity:0,duration:.4},27.8);
"""
    return corpo, tl


def peca_nome():
    corpo = """
<div id="box" class="card" style="left:250px;top:842px;padding:18px 30px 18px 24px;display:flex;align-items:center;gap:18px">
 <div id="barra" class="grad" style="width:9px;height:70px;border-radius:6px"></div>
 <div><div id="n" style="font-size:38px;font-weight:800">Itamar Rocha</div>
 <div id="c" style="font-size:24px;font-weight:600;color:var(--cinza);margin-top:2px">Arquiteto de Soluções · IA para marketplaces</div></div></div>"""
    tl = """
tl.from('#box',{x:-60,opacity:0,duration:.55,ease:'power3.out'},0)
  .from('#barra',{scaleY:0,transformOrigin:'50% 100%',duration:.45,ease:'power3.out'},.2)
  .from(['#n','#c'],{y:14,opacity:0,stagger:.1,duration:.4},.3)
  .to('#box',{x:-60,opacity:0,duration:.4,ease:'power2.in'},5.2);
"""
    return corpo, tl


def peca_capitulo(num, titulo):
    corpo = f"""
<div id="box" class="pill" style="left:56px;top:44px;padding:10px 30px 10px 10px;font-size:30px;background:#fff;box-shadow:0 12px 34px rgba(15,23,42,.18)">
 <div id="num" class="grad" style="width:56px;height:56px;border-radius:50%;color:#fff;display:flex;align-items:center;justify-content:center;font-size:28px">{num}</div>
 <span id="tt">{titulo}</span></div>"""
    tl = """
tl.from('#box',{y:-36,opacity:0,duration:.5,ease:'back.out(1.8)'},0)
  .from('#tt',{x:-16,opacity:0,duration:.35},.2)
  .to('#box',{y:-36,opacity:0,duration:.35,ease:'power2.in'},4.4);
"""
    return corpo, tl


def peca_destaque(titulo, texto, icone):
    corpo = f"""
<div id="box" class="card" style="left:56px;top:896px;width:1190px;padding:20px 30px;display:flex;align-items:center;gap:24px">
 <div id="ic" class="grad" style="width:88px;height:88px;border-radius:24px;display:flex;align-items:center;justify-content:center;font-size:44px;flex:none">{icone}</div>
 <div style="flex:1"><div id="tt" style="font-size:38px;font-weight:800;line-height:1.1">{titulo}</div>
 <div id="tx" style="font-size:28px;color:var(--cinza);margin-top:6px;line-height:1.28;font-weight:600">{texto}</div></div>
 <div id="lin" class="grad" style="position:absolute;left:30px;right:30px;bottom:0;height:5px;border-radius:4px"></div></div>"""
    tl = """
tl.from('#box',{y:90,opacity:0,duration:.55,ease:'power3.out'},0)
  .from('#ic',{scale:0,rotation:-90,duration:.5,ease:'back.out(2)'},.2)
  .from('#tt',{y:12,opacity:0,duration:.35},.3)
  .from('#tx',{y:12,opacity:0,duration:.35},.42)
  .from('#lin',{scaleX:0,transformOrigin:'0 50%',duration:6.2,ease:'none'},.5)
  .to('#box',{y:90,opacity:0,duration:.4,ease:'power2.in'},6.7);
"""
    return corpo, tl


def peca_cta():
    corpo = """
<div id="box" class="pill" style="left:50%;top:940px;transform:translateX(-50%);padding:12px 32px 12px 14px;font-size:29px;background:var(--tinta);color:#fff;box-shadow:0 16px 40px rgba(15,23,42,.3)">
 <div id="ic" class="grad" style="width:56px;height:56px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:28px">🚀</div>
 <span><b style="color:#5ff0c0">Saiba mais</b> sobre o Marketplace Connect · link na descrição</span></div>"""
    tl = """
tl.from('#box',{y:70,opacity:0,duration:.55,ease:'back.out(1.6)'},0)
  .fromTo('#ic',{rotation:-15},{rotation:15,duration:.25,repeat:5,yoyo:true,ease:'sine.inOut'},.5)
  .to('#box',{y:70,opacity:0,duration:.4,ease:'power2.in'},6.0);
"""
    return corpo, tl


def peca_acel():
    corpo = """
<div id="box" class="pill" style="left:1652px;top:40px;padding:10px 24px;font-size:26px;background:rgba(15,23,42,.82);color:#fff">⏩ acelerado</div>"""
    return corpo, "tl.to({}, {duration:.04}, 0);"


def catalogo():
    pecas = {'intro': peca_intro(), 'final': peca_final(), 'credito': peca_credito(), 'nome': peca_nome(),
             'cta': peca_cta(), 'acel': peca_acel()}
    for c in P.CAPITULOS:
        pecas['cap%d' % c['num']] = peca_capitulo(c['num'], c['titulo'])
    for d in P.DESTAQUES:
        pecas['dest_' + d['id']] = peca_destaque(d['titulo'], d['texto'], d['icone'])
    return pecas


RECORTE = {'nome': (220, 800, 1100, 1060), 'cta': (300, 900, 1620, 1070), 'credito': (940, 90, 1700, 960),
           'acel': (1630, 20, 1910, 120)}


def recorte(nome):
    if nome.startswith('cap'):
        return (30, 20, 1300, 140)
    if nome.startswith('dest_'):
        return (30, 860, 1270, 1080)
    return RECORTE.get(nome)


def render(args):
    nome, corpo, tl = args
    from playwright.sync_api import sync_playwright
    pasta = os.path.join(SAIDA, nome)
    os.makedirs(pasta, exist_ok=True)
    for f in os.listdir(pasta):
        os.remove(os.path.join(pasta, f))
    with sync_playwright() as p:
        b = p.chromium.launch(channel='chrome', headless=True)
        pg = b.new_page(viewport={'width': 1920, 'height': 1080})
        pg.set_content(BASE.replace('__CORPO__', corpo).replace('__TL__', tl), wait_until='networkidle')
        pg.evaluate('document.fonts.ready')
        pg.wait_for_timeout(400)
        dur = pg.evaluate('window.DUR')
        n = max(1, int(round(dur * FPS)))
        c = recorte(nome)
        kw = {'clip': {'x': c[0], 'y': c[1], 'width': c[2] - c[0], 'height': c[3] - c[1]}} if c else {}
        for i in range(n):
            pg.evaluate(f'window.seek({i / FPS})')
            pg.screenshot(path=os.path.join(pasta, 'f_%05d.png' % i), omit_background=True, **kw)
        json.dump({'x': (c or (0, 0))[0], 'y': (c or (0, 0))[1]}, open(os.path.join(pasta, 'pos.json'), 'w'))
        b.close()
    return nome, n


if __name__ == '__main__':
    pecas = catalogo()
    nomes = sys.argv[1:] or list(pecas)
    with ProcessPoolExecutor(3) as ex:
        for nome, n in ex.map(render, [(k, *pecas[k]) for k in nomes]):
            print(nome, n, 'quadros', flush=True)
