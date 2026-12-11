"""Sobe o Shorts (videos/muse_conectar_yt.mp4) público, com título/descrição/tags de youtube_shorts.md. Grava publicado_yt.json."""
import json, os, re, sys, urllib.request
AQUI = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(AQUI, '../..'))
sys.path.insert(0, os.path.join(REPO, 'scripts/trilha')); import yt
md = open(os.path.join(AQUI, 'youtube_shorts.md'), encoding='utf-8').read()
titulo = re.search(r'^Título: (.+)$', md, re.M).group(1).strip()
desc = md.split('Descrição:\n', 1)[1].split('\nTags:', 1)[0].strip()
tags = [t.strip() for t in re.search(r'^Tags: (.+)$', md, re.M).group(1).split(',')]
assert len(titulo) <= 100 and len(desc) <= 5000 and sum(len(t) + (2 if ' ' in t else 0) + 1 for t in tags) <= 480
corpo = {'snippet': {'title': titulo, 'description': desc, 'tags': tags, 'categoryId': '28', 'defaultLanguage': 'pt-BR',
                     'defaultAudioLanguage': 'pt-BR'},
         'status': {'privacyStatus': 'public', 'selfDeclaredMadeForKids': False, 'containsSyntheticMedia': False}}
video = os.path.join(AQUI, 'videos', 'muse_conectar_yt.mp4'); tok = yt.refresh(); tam = os.path.getsize(video)
req = urllib.request.Request('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status',
                             data=json.dumps(corpo).encode(), method='POST',
                             headers={'Authorization': 'Bearer ' + tok, 'Content-Type': 'application/json; charset=UTF-8',
                                      'X-Upload-Content-Type': 'video/mp4', 'X-Upload-Content-Length': str(tam)})
loc = urllib.request.urlopen(req).headers['Location']
with open(video, 'rb') as f:
    v = json.load(urllib.request.urlopen(urllib.request.Request(loc, data=f.read(), method='PUT', headers={
        'Authorization': 'Bearer ' + tok, 'Content-Type': 'video/mp4', 'Content-Length': str(tam)}), timeout=900))
reg = {'id': v['id'], 'url': 'https://youtube.com/shorts/' + v['id'], 'privacidade': v['status'].get('privacyStatus'), 'titulo': titulo}
json.dump(reg, open(os.path.join(AQUI, 'publicado_yt.json'), 'w'), indent=1, ensure_ascii=False); print(json.dumps(reg, ensure_ascii=False))
