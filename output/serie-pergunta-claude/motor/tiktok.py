#!/usr/bin/env python3
"""Prepara o episódio para o TikTok (o upload e o agendamento são feitos no TikTok Studio pelo Chrome).

  python3 motor/tiktok.py episodios/NN-slug.json

- videos/ep-NN-tiktok.mp4: o mesmo vídeo cortado antes do "Comenta CONNECT que eu te mando o link no direct"
  (no TikTok não há ManyChat), com fade curto no fim. Usa os tempos de trab/voz.words.json.
- legenda_tiktok.txt: a legenda do Instagram com a linha do "Comenta CONNECT" trocada pelo link da bio.
Imprime JSON com caminhos, duração e o horário do episódio.
"""
import json, os, re, subprocess, sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINK = 'Saiba mais no link da bio: marketplaces.tiops.com.br'

ep = json.load(open(sys.argv[1]))
pasta = os.path.join(RAIZ, 'ep-%02d-%s' % (ep['num'], ep['slug']))
video = os.path.join(pasta, 'videos', 'ep-%02d.mp4' % ep['num'])
saida = os.path.join(pasta, 'videos', 'ep-%02d-tiktok.mp4' % ep['num'])
assert os.path.exists(video), 'falta o vídeo: rode gera.py antes (%s)' % video

pal = json.load(open(os.path.join(pasta, 'trab', 'voz.words.json')))
pal = pal.get('words', pal) if isinstance(pal, dict) else pal
idx = [i for i, w in enumerate(pal) if w['text'].strip('.,!?:;"').lower() == 'comenta']
assert idx, 'não achei "Comenta" na narração'
i = idx[-1]
fim_antes = pal[i - 1]['end'] if i > 0 else 0
corte = round(min(pal[i]['start'] - 0.1, fim_antes + 0.25), 2)
assert corte > 15, 'corte cedo demais (%.2f s)' % corte

subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-t', str(corte),
                '-af', 'afade=t=out:st=%.2f:d=0.4' % (corte - 0.4),
                '-vf', 'fade=t=out:st=%.2f:d=0.3' % (corte - 0.3),
                '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k',
                '-movflags', '+faststart', saida], check=True)

texto = ep['legenda_ig'] if isinstance(ep.get('legenda_ig'), str) else open(os.path.join(pasta, 'legenda_ig.md')).read()
linhas = [l for l in texto.splitlines() if not l.startswith('# ')]
linhas = [LINK if re.search(r'comenta\s+\w+.*direct', l, re.I) else l for l in linhas]
legenda = '\n'.join(linhas).strip()
assert LINK in legenda, 'não achei a linha do "Comenta ... direct" na legenda'
open(os.path.join(pasta, 'legenda_tiktok.txt'), 'w').write(legenda + '\n')

print(json.dumps({'video': saida, 'duracao_s': corte, 'legenda': os.path.join(pasta, 'legenda_tiktok.txt'),
                  'data': ep['data'], 'hora': ep['hora']}, ensure_ascii=False))
