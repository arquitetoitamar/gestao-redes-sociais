"""Renderiza a demo do GestorPro quadro a quadro e junta com ffmpeg (+ trilha se existir).

  python3 trab/render.py [cenas.json]                 # vídeo inteiro (rodar em output/demo-gestorpro-visao-geral)
  python3 trab/render.py [cenas.json] quadros 2,8,15  # só quadros de teste em trab/q-*.jpg
cfg: formato '16x9' (1920x1080) ou '9x16' (1080x1920); saida = nome do mp4 em videos/; audio = wav em trab/ (opcional).
"""
import json, pathlib, subprocess, sys, shutil
from playwright.sync_api import sync_playwright

AQUI = pathlib.Path(__file__).resolve().parent.parent
args = sys.argv[1:]
arq = args.pop(0) if args and args[0].endswith('.json') else 'cenas.json'
TESTE = args[1] if len(args) > 1 and args[0] == 'quadros' else None
cfg = json.loads((AQUI / 'trab' / arq).read_text())
VW, VH = (1080, 1920) if cfg.get('formato') == '9x16' else (1920, 1080)
FPS = 30
DUR = max(c['fim'] for c in cfg['cenas'])
QUADROS = AQUI / 'trab/quadros'
if not TESTE:
    shutil.rmtree(QUADROS, ignore_errors=True)
    QUADROS.mkdir(parents=True)

with sync_playwright() as p:
    b = p.chromium.launch(channel='chrome')
    pg = b.new_page(viewport={'width': VW, 'height': VH}, device_scale_factor=1)
    pg.goto((AQUI / 'trab/video.html').as_uri())
    pg.wait_for_load_state('networkidle')
    pg.evaluate('c => window.monta(c)', cfg)
    pg.wait_for_timeout(1500)
    if TESTE:
        for t in [float(x) for x in TESTE.split(',')]:
            pg.evaluate('t => window.quadro(t)', t)
            pg.screenshot(path=str(AQUI / f'trab/q-{t:05.1f}.jpg'), type='jpeg', quality=85)
        b.close(); print('quadros ok'); sys.exit(0)
    n = int(DUR * FPS)
    for i in range(n):
        pg.evaluate('t => window.quadro(t)', i / FPS)
        pg.screenshot(path=str(QUADROS / f'{i:05d}.jpg'), type='jpeg', quality=94)
        if i % 300 == 0:
            print(f'{i}/{n}', flush=True)
    b.close()

saida = AQUI / 'videos' / cfg.get('saida', 'demo-gestorpro.mp4')
cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', str(QUADROS / '%05d.jpg')]
aud = cfg.get('audio') and AQUI / 'trab' / cfg['audio']
if aud and aud.exists():
    cmd += ['-i', str(aud), '-c:a', 'aac', '-b:a', '192k', '-shortest']
cmd += ['-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'slow', '-movflags', '+faststart', str(saida)]
subprocess.run(cmd, check=True)
shutil.rmtree(QUADROS, ignore_errors=True)
print('ok', saida)
