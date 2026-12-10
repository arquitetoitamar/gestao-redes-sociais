# Sistema de expedição com IA: calendário e textos

Todas as peças saem do vídeo "como criar sistema de expedição em 10 minutos" (gravado em 10/12/2026).
Uma peça diferente por dia, sempre às 17h, entre os horários da série "Pergunta pro Claude" (16h, 18h, 20h).
Reel, Shorts e TikTok da mesma peça saem juntos.

| Dia | Hora | Peça | Onde | Arquivo |
|---|---|---|---|---|
| qui 10/12 | 13h50 ✅ | Vídeo longo (11:23), publicado: https://youtu.be/q0FYiWQuZE4 | YouTube | `expedicao_final.mp4` + `capa.jpg` + `youtube_spec.json` |
| qui 10/12 | 13h59 ✅ | Aviso "vídeo novo": cartão com a capa + corte 1 (39 s). Reel https://www.instagram.com/reel/Dgxo1VhBcIY/ e TikTok | Reels, TikTok | `shorts/aviso-video-novo_ig.mp4`, `_tt` (`aviso.py`) |
| sex 11/12 | 17h | Corte 1 só no Shorts (Reels e TikTok já saíram no aviso); no lugar, puxar o corte 3 | Shorts |
| (antigo) | 17h | Corte 1: "Não precisa ser programador" (38 s) | Reels, Shorts, TikTok | `shorts/programador_ig.mp4` (Reels), `_yt` (Shorts), `_tt` (TikTok) |
| sáb 12/12 | 17h | Carrossel "5 formas de usar o Muse" (7 slides) | Instagram | `../carrossel-muse-ecommerce/slide_01..07.png` |
| dom 13/12 | 17h | Corte 3: "Pedi pro Claude copiar um sistema" (44 s) | Reels, Shorts, TikTok | `shorts/claude-copia-sistema_*.mp4` |
| seg 14/12 | 17h | Carrossel da expedição (8 slides) | Instagram | `carrossel/slide_01..08.png` |
| ter 15/12 | 17h | Corte 2: "Impressão automática e bipagem" (47 s) | Reels, Shorts, TikTok | `shorts/impressao-bipagem_*.mp4` |

Regras aplicadas:
- **TikTok** (@itamarfrombrazil), agendado no TikTok Studio pelo Chrome. Usa o arquivo `_tt`, cujo cartão final diz "Saiba mais no link da bio", e a legenda sem "Comente CONNECT", porque o TikTok não tem ManyChat. A linha de chamada é "Saiba mais no link da bio: marketplaces.tiops.com.br". O rótulo "gerado por IA" fica desligado, porque é gravação real e não avatar.
- **Instagram**: CTA "Comente CONNECT" (ManyChat), no máximo 5 hashtags. Crédito ao @roque.ecom_ no carrossel e no corte 3, que citam o vídeo dele.
- **Shorts**: usa o arquivo `_yt`, com o cartão "Vídeo completo no canal". No Studio, ligar "vídeo relacionado" ao vídeo longo.
- **Dados sensíveis**: os IDs de conta, os CNPJs, o nome da loja e os nomes de clientes estão borrados. O vídeo final foi conferido por OCR quadro a quadro.

---

## Corte 1: Não precisa ser programador

**Instagram (Reel)**
```
Precisa ser programador pra criar um sistema de expedição? Não.

Peguei um vídeo de um seller que automatizou nota, etiqueta, impressão e bipagem, mandei pro Claude com o Marketplace Connect e saiu o painel Operação 360° funcionando.

Você vira citizen developer: a pessoa de negócio que cria as próprias ferramentas com IA.

💬 Comente CONNECT que eu te mando o link no direct.
▶ Vídeo completo no meu canal do YouTube.

#mercadolivre #shopee #ecommerce #inteligenciaartificial #marketplace
```

**TikTok**
```
Precisa ser programador pra criar um sistema de expedição? Não.

Mandei um vídeo pro Claude com o Marketplace Connect e saiu o painel Operação 360° funcionando: vendas, notas, etiquetas e bipagem ao vivo.

Saiba mais no link da bio: marketplaces.tiops.com.br

#mercadolivre #shopee #ecommerce #inteligenciaartificial #marketplace
```

**YouTube Shorts**
- Título: `Não precisa ser programador pra criar um sistema de expedição com IA #shorts`
- Descrição:
```
Mandei um vídeo pro Claude com o Marketplace Connect e saiu um painel de expedição funcionando: vendas, notas, etiquetas e bipagem ao vivo.

Vídeo completo: https://youtu.be/q0FYiWQuZE4
Comece aqui: https://l.tiops.com.br/comece?o=youtube-shorts-expedicao
Comunidade no WhatsApp: https://l.tiops.com.br/comunidade
```

---

## Corte 3: Pedi pro Claude copiar um sistema de um vídeo

**Instagram (Reel)**
```
Mandei um vídeo pro Claude e pedi: "use o Marketplace Connect para implementar esta solução. Apenas planeje primeiro."

Ele assistiu, cruzou com o que eu já tenho conectado e respondeu: dá pra fazer, faltam só 3 peças (o agendador, o robô de impressão e a bipagem).

Vídeo original: @roque.ecom_

💬 Comente CONNECT que eu te mando o link no direct.

#claude #inteligenciaartificial #mercadolivre #ecommerce #marketplace
```

**TikTok**
```
Mandei um vídeo pro Claude e pedi pra ele planejar o mesmo sistema de expedição. Resposta: dá pra fazer, faltam só 3 peças.

Saiba mais no link da bio: marketplaces.tiops.com.br

#claude #inteligenciaartificial #mercadolivre #ecommerce #marketplace
```

**YouTube Shorts**
- Título: `Pedi pro Claude copiar um sistema de expedição de um vídeo #shorts`
- Descrição: mesma estrutura do corte 1.

---

## Corte 2: Impressão automática e bipagem no celular

**Instagram (Reel)**
```
A cada 30 minutos o robô busca os pedidos prontos e manda a etiqueta direto pra impressora térmica.

E a bipagem? Um app no celular do operador. Pode ser até um Android velho que tava na gaveta.

Tudo montado pelo Claude, conectado às lojas pelo Marketplace Connect.

💬 Comente CONNECT que eu te mando o link no direct.

#mercadolivre #shopee #ecommerce #expedicao #inteligenciaartificial
```

**TikTok**
```
Robô que imprime a etiqueta sozinho a cada 30 minutos e bipagem num Android velho. Montado pelo Claude.

Saiba mais no link da bio: marketplaces.tiops.com.br

#mercadolivre #shopee #ecommerce #expedicao #inteligenciaartificial
```

**YouTube Shorts**
- Título: `Impressão de etiqueta automática e bipagem num Android velho #shorts`

---

## Carrossel

```
Sistema de expedição com IA em 10 minutos, sem programar 👇

1. Mandei o vídeo pro Claude
2. Ele montou o plano com o que o Marketplace Connect já faz
3. Faltavam 3 peças: agendador, robô de impressão e bipagem
4. Respondi 4 perguntas
Resultado: painel Operação 360° no ar.

Inspirado no vídeo do @roque.ecom_.

💬 Comente CONNECT que eu te mando o link no direct.
Salva pra montar o seu depois.

#mercadolivre #shopee #ecommerce #inteligenciaartificial #marketplace
```
