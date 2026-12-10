"""Corte de aviso "VÍDEO NOVO": cartão 9:16 com a capa do YouTube + corte 1, para Reels e TikTok.
uso: python3 aviso.py
"""
import os, subprocess
from playwright.sync_api import sync_playwright
AQUI = os.path.dirname(os.path.abspath(__file__))
T = os.path.join(AQUI, 'trab', 'aviso')
CARTAO = os.path.join(T, 'cartao.png')
HTML = """<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@600;700;800&display=block" rel="stylesheet">
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1920px;overflow:hidden;background:#fafbfc;font-family:'Plus Jakarta Sans',sans-serif;
 -webkit-font-smoothing:antialiased;color:#0b1d33;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:54px}
.pill{display:flex;align-items:center;gap:18px;background:#ff1f3d;color:#fff;font-weight:800;font-size:44px;letter-spacing:.05em;
 padding:22px 44px;border-radius:999px;box-shadow:0 10px 30px rgba(255,31,61,.28)}
.tri{width:0;height:0;border-left:30px solid #fff;border-top:19px solid transparent;border-bottom:19px solid transparent}
h1{font-weight:800;font-size:82px;line-height:1.06;letter-spacing:-.025em;text-align:center;width:960px}
h1 b{color:#0fbf86}
.capa{width:1000px;border-radius:30px;box-shadow:0 24px 60px rgba(11,29,51,.22);display:block}
.chip{font-weight:700;font-size:40px;color:#4a5568;background:#fff;padding:20px 38px;border-radius:999px;box-shadow:0 6px 22px rgba(11,29,51,.10)}
</style></head><body>
<div class="pill"><div class="tri"></div>VÍDEO NOVO NO CANAL</div>
<h1>Sistema de expedição com IA em <b>10 minutos</b></h1>
<img class="capa" src="file://%s">
<div class="chip">Assista completo no YouTube</div>
</body></html>""" % os.path.join(AQUI, 'capa.jpg')

def cartao():
    os.makedirs(T, exist_ok=True)
    p = os.path.join(T, 'cartao.html'); open(p, 'w').write(HTML)
    with sync_playwright() as pw:
        b = pw.chromium.launch(channel='chrome')
        pg = b.new_page(viewport={'width': 1080, 'height': 1920})
        pg.goto('file://' + p); pg.wait_for_timeout(1500)
        pg.screenshot(path=CARTAO); b.close()

def junta(var):
    src = os.path.join(AQUI, 'shorts', 'programador_%s.mp4' % var)
    out = os.path.join(AQUI, 'shorts', 'aviso-video-novo_%s.mp4' % var)
    fc = ('[0:v]scale=1080:1920,format=yuv420p,setsar=1,fps=30[c];'
          '[1:v]setsar=1,fps=30,format=yuv420p[v];'
          '[c][2:a][v][1:a]concat=n=2:v=1:a=1[ov][oa]')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-loop', '1', '-t', '1.2', '-i', CARTAO, '-i', src,
                    '-f', 'lavfi', '-t', '1.2', '-i', 'anullsrc=r=48000:cl=stereo',
                    '-filter_complex', fc, '-map', '[ov]', '-map', '[oa]', '-c:v', 'libx264', '-crf', '20', '-preset', 'medium',
                    '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-movflags', '+faststart', out], check=True)
    print(out)

if __name__ == '__main__':
    cartao()
    for v in ('ig', 'tt'):
        junta(v)
