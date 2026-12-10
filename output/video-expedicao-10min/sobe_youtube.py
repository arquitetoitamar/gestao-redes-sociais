"""Sobe o vídeo longo da expedição no YouTube (público) e aplica a capa. Grava publicado.json.
uso: python3 sobe_youtube.py
"""
import json, os, sys, urllib.request
AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(AQUI, '../..'))
sys.path.insert(0, os.path.join(REPO, 'scripts/trilha'))
import yt

spec = json.load(open(os.path.join(AQUI, 'youtube_spec.json')))
video = os.path.join(AQUI, 'expedicao_final.mp4')
capa = os.path.join(AQUI, 'capa.jpg')
desc = spec['descricao'].replace('<', '').replace('>', '')
corpo = {'snippet': {'title': spec['titulo'], 'description': desc, 'tags': spec['tags'], 'categoryId': spec['categoryId'],
                     'defaultLanguage': 'pt-BR', 'defaultAudioLanguage': 'pt-BR'},
         'status': {'privacyStatus': 'public', 'selfDeclaredMadeForKids': False, 'containsSyntheticMedia': False}}
assert len(spec['titulo']) <= 100 and len(desc) <= 5000
tok = yt.refresh()
tam = os.path.getsize(video)
req = urllib.request.Request('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status',
                             data=json.dumps(corpo).encode(), method='POST',
                             headers={'Authorization': 'Bearer ' + tok, 'Content-Type': 'application/json; charset=UTF-8',
                                      'X-Upload-Content-Type': 'video/mp4', 'X-Upload-Content-Length': str(tam)})
loc = urllib.request.urlopen(req).headers['Location']
with open(video, 'rb') as f:
    up = urllib.request.Request(loc, data=f.read(), method='PUT',
                                headers={'Authorization': 'Bearer ' + tok, 'Content-Type': 'video/mp4', 'Content-Length': str(tam)})
    v = json.load(urllib.request.urlopen(up, timeout=3600))
vid = v['id']
print('video', vid, v['status'].get('privacyStatus'), flush=True)
try:
    tok = yt.refresh()
    dados = open(capa, 'rb').read()
    r = urllib.request.Request('https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId=' + vid, data=dados, method='POST',
                               headers={'Authorization': 'Bearer ' + tok, 'Content-Type': 'image/jpeg', 'Content-Length': str(len(dados))})
    print('capa', json.load(urllib.request.urlopen(r)).get('items', [{}])[0].get('maxres', {}).get('url', 'ok'))
except Exception as e:
    print('capa falhou:', e)
reg = {'id': vid, 'url': 'https://youtu.be/' + vid, 'privacidade': 'public', 'titulo': spec['titulo']}
json.dump(reg, open(os.path.join(AQUI, 'publicado.json'), 'w'), indent=1, ensure_ascii=False)
print(json.dumps(reg, ensure_ascii=False))
