"""Carrossel do Instagram (1080x1350, 8 slides) do vídeo da expedição, fundo branco, telas reais com borrão.
uso: python3 carrossel.py   -> carrossel/slide_01.png ... slide_08.png
As telas vêm de carrossel/img/ (tiradas do bruto já com os borrões do vídeo longo).
"""
import base64
import os

AQUI = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(AQUI, 'carrossel')
N = 8


def uri(caminho):
    ext = caminho.rsplit('.', 1)[-1]
    return 'data:image/%s;base64,%s' % ('jpeg' if ext == 'jpg' else ext,
                                        base64.b64encode(open(caminho, 'rb').read()).decode())


IMG = {k: uri(os.path.join(DIR, 'img', k + '.png')) for k in ('prompt', 'plano', 'perguntas', 'app', 'bipagem')}
FOTO = uri(os.path.join(AQUI, 'trab', 'capa', 'foto_itamar.png'))

CSS = """
<link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700;800&display=block" rel="stylesheet">
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1350px;overflow:hidden;background:#fafbfc;font-family:'Plus Jakarta Sans',sans-serif;
  -webkit-font-smoothing:antialiased;color:#0b1d33;position:relative}
.blob{position:absolute;border-radius:50%;filter:blur(90px);opacity:.22}
.g{background:linear-gradient(90deg,#0fbf86,#4f6bff);-webkit-background-clip:text;background-clip:text;color:transparent}
.top{position:absolute;left:72px;right:72px;top:64px;display:flex;justify-content:space-between;align-items:center}
.pill{display:inline-flex;align-items:center;gap:12px;padding:12px 24px;border-radius:999px;background:#fff;
  box-shadow:0 6px 22px rgba(11,29,51,.08);font-weight:800;font-size:22px;letter-spacing:.06em}
.dot{width:13px;height:13px;border-radius:50%;background:linear-gradient(90deg,#19e6a0,#5a7cff)}
.num{font-weight:700;font-size:24px;color:#8a93a3}
.kick{font-weight:800;font-size:28px;letter-spacing:.08em;text-transform:uppercase;margin-bottom:18px}
h1{font-weight:800;font-size:76px;line-height:1.06;letter-spacing:-.025em}
.sub{font-weight:600;font-size:34px;line-height:1.35;color:#4a5568;margin-top:26px}
.card{border-radius:28px;overflow:hidden;box-shadow:0 26px 60px rgba(11,29,51,.22);background:#111}
.card img{display:block;width:100%}
.rodape{position:absolute;left:72px;right:72px;bottom:58px;display:flex;justify-content:space-between;
  font-weight:700;font-size:24px;color:#8a93a3}
.chips{display:flex;flex-wrap:wrap;gap:14px;margin-top:30px}
.chip{padding:14px 24px;border-radius:999px;background:#fff;box-shadow:0 4px 16px rgba(11,29,51,.08);font-weight:700;font-size:26px}
.passo{display:flex;gap:28px;align-items:flex-start;background:#fff;border-radius:30px;padding:34px 38px;
  box-shadow:0 10px 34px rgba(11,29,51,.09);margin-top:26px}
.n{flex:none;width:76px;height:76px;border-radius:22px;background:linear-gradient(135deg,#19e6a0,#5a7cff);color:#fff;
  display:flex;align-items:center;justify-content:center;font-weight:800;font-size:40px}
.pt{font-weight:800;font-size:38px;line-height:1.15}
.pd{font-weight:600;font-size:28px;line-height:1.35;color:#4a5568;margin-top:8px}
.quote{margin-top:34px;background:#fff;border-left:10px solid #19e6a0;border-radius:22px;padding:30px 36px;
  font-weight:700;font-size:34px;line-height:1.35;box-shadow:0 8px 28px rgba(11,29,51,.08)}
.foto{border-radius:50%;padding:7px;background:linear-gradient(135deg,#19e6a0,#5a7cff);box-shadow:0 18px 44px rgba(11,29,51,.22)}
.foto img{display:block;border-radius:50%;width:100%}
</style>"""


def moldura(i, corpo, arraste=True):
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8">{CSS}</head><body>
<div class="blob" style="width:520px;height:520px;right:-160px;top:-160px;background:#19e6a0"></div>
<div class="blob" style="width:520px;height:520px;left:-200px;bottom:-200px;background:#5a7cff"></div>
<div class="top"><div class="pill"><span class="dot"></span>CLAUDE + MARKETPLACE CONNECT</div><div class="num">{i}/{N}</div></div>
{corpo}
<div class="rodape"><span>@tiopstecnologia</span><span>{'arraste →' if arraste else ''}</span></div>
</body></html>"""


S = []
# 1 capa
S.append(f"""
<div style="position:absolute;left:72px;right:72px;top:170px">
 <h1 style="font-size:92px">Criei um <span class="g">sistema de expedição</span> com IA em 10&nbsp;minutos</h1>
 <div class="sub">Nota fiscal, etiqueta, impressão automática e bipagem. <b style="color:#0b1d33">Sem programar.</b></div>
</div>
<div class="card" style="position:absolute;right:60px;top:660px;width:720px;transform:rotate(-3deg)"><img src="{IMG['app']}"></div>
<div class="foto" style="position:absolute;left:66px;top:800px;width:330px"><img src="{FOTO}"></div>
""")
# 2 problema
S.append(f"""
<div style="position:absolute;left:72px;right:72px;top:180px">
 <div class="kick g">O problema</div>
 <h1>Uma pessoa passava o dia <span class="g">emitindo nota e imprimindo etiqueta</span></h1>
 <div class="chips" style="margin-top:44px">
  <div class="chip">📥 Puxar os pedidos a enviar</div><div class="chip">🧾 Emitir a nota</div>
  <div class="chip">📤 Mandar a nota ao canal</div><div class="chip">🏷️ Gerar e imprimir a etiqueta</div>
  <div class="chip">📦 Conferir o que saiu</div></div>
 <div class="quote" style="margin-top:60px;font-size:32px">Vi um seller que automatizou tudo isso na operação dele (@roque.ecom_) e pensei: dá para montar igual com IA?</div>
</div>""")
# 3 passo 1
S.append(f"""
<div style="position:absolute;left:72px;right:72px;top:180px">
 <div class="kick g">Passo 1</div>
 <h1>Mandei o vídeo para o <span class="g">Claude</span></h1>
 <div class="card" style="margin-top:44px"><img src="{IMG['prompt']}"></div>
 <div class="quote">“Use o Marketplace Connect para implementar esta solução do vídeo. Apenas planeje primeiro e veja se é possível.”</div>
 <div class="sub" style="font-size:30px">O Marketplace Connect liga o Claude às suas lojas: Mercado Livre, Shopee, TikTok Shop, Magalu e ERP.</div>
</div>""")
# 4 passo 2
S.append(f"""
<div style="position:absolute;left:72px;right:72px;top:180px">
 <div class="kick g">Passo 2</div>
 <h1>O Claude <span class="g">montou o plano</span></h1>
 <div class="card" style="margin-top:40px"><img src="{IMG['plano']}"></div>
 <div class="sub" style="margin-top:34px">Resposta: <b style="color:#0b1d33">dá para fazer</b>, e o Marketplace Connect já cobre a maior parte: pedidos, nota, envio da nota ao canal, etiqueta e prazos.</div>
</div>""")
# 5 passo 3
S.append(f"""
<div style="position:absolute;left:72px;right:72px;top:180px">
 <div class="kick g">Passo 3</div>
 <h1>Só faltavam <span class="g">3 peças</span></h1>
 <div class="passo" style="margin-top:44px"><div class="n">1</div><div><div class="pt">Agendador</div>
  <div class="pd">A cada 30 minutos busca os pedidos prontos, emite a nota e gera a etiqueta.</div></div></div>
 <div class="passo"><div class="n">2</div><div><div class="pt">Robô de impressão</div>
  <div class="pd">No PC da expedição, manda a etiqueta direto para a impressora térmica.</div></div></div>
 <div class="passo"><div class="n">3</div><div><div class="pt">Bipagem no celular</div>
  <div class="pd">Um app simples para o operador bipar o pacote. Roda até num Android velho.</div></div></div>
</div>""")
# 6 passo 4
S.append(f"""
<div style="position:absolute;left:72px;right:72px;top:180px">
 <div class="kick g">Passo 4</div>
 <h1>Respondi <span class="g">4 perguntas</span></h1>
 <div class="card" style="margin-top:44px"><img src="{IMG['perguntas']}"></div>
 <div class="chips" style="margin-top:40px">
  <div class="chip">Qual ERP emite a nota</div><div class="chip">Fila para aprovar ou 100% automático</div>
  <div class="chip">Quais lojas entram</div><div class="chip">Onde fica a impressora</div></div>
</div>""")
# 7 resultado
S.append(f"""
<div style="position:absolute;left:72px;right:72px;top:180px">
 <div class="kick g">Resultado</div>
 <h1><span class="g">Operação 360°</span> no ar</h1>
 <div class="card" style="margin-top:44px"><img src="{IMG['app']}"></div>
 <div class="chips" style="margin-top:38px">
  <div class="chip">Vendas hoje</div><div class="chip">Notas emitidas</div><div class="chip">A imprimir</div>
  <div class="chip">A separar</div><div class="chip">Bipagem ao vivo</div></div>
</div>""")
# 8 CTA
S.append(f"""
<div style="position:absolute;left:72px;right:72px;top:190px">
 <h1 style="font-size:84px">Precisa ser programador? <span class="g">Não.</span></h1>
 <div class="sub">Você vira <b style="color:#0b1d33">citizen developer</b>: a pessoa de negócio que cria as próprias ferramentas com IA.</div>
</div>
<div class="foto" style="position:absolute;left:72px;top:640px;width:250px"><img src="{FOTO}"></div>
<div style="position:absolute;left:360px;right:72px;top:650px;background:#fff;border-radius:34px;padding:44px 46px;
  box-shadow:0 22px 60px rgba(11,29,51,.15)">
 <div style="font-weight:800;font-size:52px;line-height:1.1">Comente <span class="g">CONNECT</span></div>
 <div class="pd" style="font-size:30px;margin-top:14px">que eu te mando o link do Marketplace Connect no direct.</div>
</div>
<div style="position:absolute;left:72px;right:72px;top:1010px;text-align:center" class="sub">
 ▶ Vídeo completo com o passo a passo no meu canal do YouTube</div>
""")


def main():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        br = pw.chromium.launch(channel='chrome')
        pg = br.new_page(viewport={'width': 1080, 'height': 1350}, device_scale_factor=1)
        for i, corpo in enumerate(S, 1):
            html = os.path.join(AQUI, 'trab', 'slide_%02d.html' % i)
            open(html, 'w').write(moldura(i, corpo, arraste=i < N))
            pg.goto('file://' + html)
            pg.wait_for_timeout(900)
            pg.screenshot(path=os.path.join(DIR, 'slide_%02d.png' % i))
            print('slide', i)
        br.close()


if __name__ == '__main__':
    main()
