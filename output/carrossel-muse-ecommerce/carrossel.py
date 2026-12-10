"""Carrossel "5 formas de usar o Muse (nova IA da Meta) no e-commerce e nos marketplaces".
Mesma estrutura do post de referência (capa, 5 usos com "comando para testar", fechamento), nas cores do
Marketplace Connect. Ilustrações geradas no Codex (img/*.png, ver trab/prompt_*.txt).
uso: python3 carrossel.py  -> slide_01.png ... slide_07.png (1080x1350)
"""
import base64
import os

AQUI = os.path.dirname(os.path.abspath(__file__))
N = 7


def img(nome):
    p = os.path.join(AQUI, 'img', nome + '.png')
    return 'data:image/png;base64,' + base64.b64encode(open(p, 'rb').read()).decode()


CSS = """
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700;800&display=block" rel="stylesheet">
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1350px;overflow:hidden;background:#f3f4f6;font-family:'Plus Jakarta Sans',sans-serif;
  -webkit-font-smoothing:antialiased;color:#111827;position:relative}
.w{position:absolute;left:76px;right:76px}
.g{background:linear-gradient(90deg,#0fbf86,#4f6bff);-webkit-background-clip:text;background-clip:text;color:transparent}
.kick{display:flex;align-items:center;gap:18px;font-weight:600;font-size:38px;color:#0f9f72}
.kick:before{content:"";width:5px;height:44px;border-radius:3px;background:#0fbf86}
h1{font-weight:800;letter-spacing:-.035em;line-height:1.02}
.sub{font-weight:500;font-size:34px;line-height:1.4;color:#374151}
.n{display:inline-flex;align-items:center;justify-content:center;width:72px;height:72px;border-radius:18px;
  background:linear-gradient(135deg,#19e6a0,#5a7cff);color:#fff;font-weight:800;font-size:42px}
.cmd{background:#e6f7f0;border-radius:30px;padding:30px 38px}
.cmd b{display:block;font-weight:800;font-size:34px;color:#0f9f72;margin-bottom:10px}
.cmd p{font-weight:500;font-size:31px;line-height:1.38;color:#1f2937}
.foto{border-radius:34px;overflow:hidden;box-shadow:0 20px 50px rgba(17,24,39,.12)}
.foto img{display:block;width:100%;height:100%;object-fit:cover}
.pe{position:absolute;left:76px;right:76px;bottom:56px;display:flex;align-items:center;gap:28px;
  font-weight:600;font-size:32px;color:#0f9f72}
.pe .l{flex:1;height:3px;border-radius:2px;background:linear-gradient(90deg,#19e6a0,#5a7cff)}
.col{position:absolute;left:76px;right:76px;top:120px;bottom:128px;display:flex;flex-direction:column}
.col .foto{flex:1;min-height:0;margin-top:34px}
.marca{position:absolute;right:76px;top:70px;font-weight:700;font-size:24px;color:#9ca3af}
</style>"""


def pagina(i, corpo, pe):
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8">{CSS}</head><body>
<div class="marca">@tiopstecnologia</div>{corpo}<div class="pe">{pe}</div></body></html>"""


USOS = [
    ('compare preços', 'em segundos', 'dica1',
     'Antes de mexer no seu preço, veja quanto o mesmo produto custa nos outros canais, já com o frete.',
     'Muse, pesquise o preço do [produto] no Mercado Livre, na Shopee e na Amazon e me mostre os 5 menores, já com o frete.'),
    ('descubra o que', 'está em alta', 'dica2',
     'Ache os produtos e as buscas que estão crescendo na sua categoria antes do concorrente.',
     'Muse, liste 10 produtos em alta na categoria [casa e cozinha] nos marketplaces e explique por que estão crescendo.'),
    ('monitore seus', 'concorrentes', 'dica3',
     'Veja como anunciam as lojas que mais vendem: fotos, título, preço e frete.',
     'Muse, analise os 5 anúncios mais vendidos de [produto] no Mercado Livre e me diga o que eles fazem que o meu não faz.'),
    ('crie um app para', 'a sua operação', 'dica4',
     'O Muse monta aplicativos simples sem você programar: estoque, conferência, controle de pedidos.',
     'Muse, crie um app simples de controle de estoque com entrada, saída e alerta quando um produto ficar abaixo do mínimo.'),
    ('organize seu', 'calendário comercial', 'dica5',
     'Planeje campanhas e estoque para as próximas datas sem deixar nenhuma passar.',
     'Muse, monte meu calendário de datas comerciais de dezembro a março, com uma ação de vendas para cada data.'),
]

POS = {'dica3': '12%', 'dica5': '12%', 'dica4': '30%'}
S = []
S.append(pagina(1, f"""
<div class="col" style="top:140px">
 <div class="kick">nova IA da Meta</div>
 <h1 style="font-size:92px;margin-top:28px">5 formas de usar o Muse no <span class="g">e&#8209;commerce e nos marketplaces</span></h1>
 <div class="sub" style="margin-top:26px">ideias práticas para sellers usarem IA no dia a dia</div>
 <div class="foto"><img src="{img('capa')}"></div>
</div>""",
    '<span class="l"></span><span>arraste →</span>'))
for k, (a, b, im, desc, cmd) in enumerate(USOS, 1):
    S.append(pagina(k + 1, f"""
<div class="col">
 <div><span class="n">{k}</span></div>
 <h1 style="font-size:84px;margin-top:24px">{a}<br><span class="g">{b}</span></h1>
 <div class="sub" style="margin-top:20px;font-size:31px">{desc}</div>
 <div class="cmd" style="margin-top:26px"><b>comando para testar</b><p>“{cmd}”</p></div>
 <div class="foto"><img src="{img(im)}" style="object-position:center {POS.get(im, '50%')}"></div>
</div>""",
        '<span class="l"></span><span>%d de %d →</span>' % (k + 1, N)))
S.append(pagina(N, f"""
<div class="col" style="bottom:150px">
 <div class="kick">o que muda</div>
 <h1 style="font-size:92px;margin-top:24px">IA não é só resposta.<br><span class="g">É execução.</span></h1>
 <div class="sub" style="margin-top:22px">Enquanto você embala, atende e anuncia, a IA pode executar parte do operacional.</div>
 <div class="foto" style="margin-top:28px"><img src="{img('fecho')}" style="object-position:center 25%"></div>
 <div style="margin-top:26px;background:#fff;border-radius:30px;padding:30px 38px;box-shadow:0 14px 40px rgba(17,24,39,.10)">
 <div style="font-weight:800;font-size:36px;line-height:1.25">Quer a IA executando <span class="g">dentro das suas lojas</span>?</div>
 <div style="font-weight:500;font-size:29px;line-height:1.38;color:#374151;margin-top:8px">Pedidos, notas e anúncios com o Claude ou o ChatGPT.
 Comente <b style="color:#0f9f72">CONNECT</b> que eu te mando o link.</div>
</div></div>""", '<span style="font-size:30px">🔖 <b>salve este carrossel</b> para testar os comandos e envie para um seller.</span>'))


def main():
    from playwright.sync_api import sync_playwright
    os.makedirs(os.path.join(AQUI, 'trab'), exist_ok=True)
    with sync_playwright() as pw:
        br = pw.chromium.launch(channel='chrome')
        pg = br.new_page(viewport={'width': 1080, 'height': 1350})
        for i, html in enumerate(S, 1):
            arq = os.path.join(AQUI, 'trab', 'slide_%02d.html' % i)
            open(arq, 'w').write(html)
            pg.goto('file://' + arq)
            pg.wait_for_timeout(900)
            pg.screenshot(path=os.path.join(AQUI, 'slide_%02d.png' % i))
            print('slide', i, flush=True)
        br.close()


if __name__ == '__main__':
    main()
