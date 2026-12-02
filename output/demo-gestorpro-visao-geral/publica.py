"""Publica a demo agora: Reel no @tiopstecnologia (agendador da AWS, daqui a 3 min) + Short no YouTube (público).
uso: python3 publica.py   (rodar em output/demo-gestorpro-visao-geral; grava publicado.json)"""
import datetime, json, os, subprocess, sys, urllib.request
AQUI = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(AQUI, '../..'))
sys.path.insert(0, os.path.join(REPO, 'scripts/trilha')); import yt
video = os.path.join(AQUI, 'videos', 'demo-gestorpro-9x16.mp4'); leg = os.path.join(AQUI, 'legenda_ig.md')
assert os.path.exists(video)
agora = datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-3))) + datetime.timedelta(minutes=3)
quando = agora.strftime('%Y-%m-%d %H:%M'); pid = 'demo-gestorpro-' + agora.strftime('%Y%m%d%H%M')
r = subprocess.run([sys.executable, os.path.join(REPO, 'scripts/ig-agendado/agenda.py'), 'agenda', pid, 'reel', video, leg, quando, '1200'],
                   capture_output=True, text=True)
print(r.stdout[-400:], r.stderr[-300:] if r.returncode else '')
if r.returncode != 0 or 'agendado:' not in r.stdout:
    sys.exit('falhou o agendamento do Instagram')
desc = ('Precisa de um escritório de agentes trabalhando pra você? O GestorPro é isso.\n\n'
        'Cada agente cuida de uma área da sua loja:\n'
        '• Pós-venda: o Atendente responde no prazo, pela sua regra. O que ele não pode decidir chega pra você, com as opções.\n'
        '• Vendas: cada pedido com taxa, imposto e frete já descontados.\n'
        '• Financeiro: receita e repasse de cada loja, num lugar só.\n'
        '• E quando quiser saber alguma coisa, é só perguntar pro Gestor, em português.\n\n'
        'Saiba mais: https://gestorpro.tiops.com.br\n\n(dados da loja borrados no vídeo)\n\n#gestorpro #mercadolivre #marketplace')
corpo = {'snippet': {'title': 'Um escritório de agentes de IA para a sua loja #shorts', 'description': desc,
                     'tags': ['gestorpro', 'mercado livre', 'marketplace', 'agentes de ia', 'ecommerce'],
                     'categoryId': '28', 'defaultLanguage': 'pt-BR', 'defaultAudioLanguage': 'pt-BR'},
         'status': {'privacyStatus': 'public', 'selfDeclaredMadeForKids': False, 'containsSyntheticMedia': False}}
tok = yt.refresh(); tam = os.path.getsize(video)
req = urllib.request.Request('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status',
                             data=json.dumps(corpo).encode(), method='POST',
                             headers={'Authorization': 'Bearer ' + tok, 'Content-Type': 'application/json; charset=UTF-8',
                                      'X-Upload-Content-Type': 'video/mp4', 'X-Upload-Content-Length': str(tam)})
loc = urllib.request.urlopen(req).headers['Location']
with open(video, 'rb') as f:
    up = urllib.request.Request(loc, data=f.read(), method='PUT',
                                headers={'Authorization': 'Bearer ' + tok, 'Content-Type': 'video/mp4', 'Content-Length': str(tam)})
    v = json.load(urllib.request.urlopen(up, timeout=1800))
print('short', v['id'], v['status'].get('privacyStatus'))
reg = {'ig_agendamento': 'ig-' + pid, 'ig_quando': quando + ' BRT', 'short': 'https://youtube.com/shorts/' + v['id'],
       'estado_ig': 's3://tiops-public-assets-1785392019/agendados-estado/%s.json' % pid}
json.dump(reg, open(os.path.join(AQUI, 'publicado.json'), 'w'), indent=1, ensure_ascii=False)
print(json.dumps(reg, ensure_ascii=False, indent=1))
