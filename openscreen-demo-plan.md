# Plano: demo do GestorPro com o OpenScreen (passagem para a próxima sessão)

Pedido do Itamar (02/12/2026): usar o OpenScreen (https://github.com/getopenscreen/openscreen) para fazer vídeos de demonstração do GestorPro. Ele aprovou a instalação ("ok").

## Já feito em 02/12
- OpenScreen 2.4.0 instalado: `brew install --cask openscreen` → `/Applications/Openscreen.app`, CLI em `/opt/homebrew/bin/openscreen`.
- Servidor MCP registrado no Claude Code (escopo usuário): `claude mcp add openscreen -s user -- /Applications/Openscreen.app/Contents/MacOS/Openscreen mcp`. As ferramentas aparecem só numa sessão nova.
- Skill `openscreen-demo` instalada em `.agents/skills/openscreen-demo` (link em `.claude/skills/`), conferida igual à do repositório.
- `openscreen sources` pelo Bash da sessão falhou com "Renderer crashed" (provável limite do sandbox do Bash ou permissão ainda não dada). Testar pelas ferramentas MCP na sessão nova.

## Falta o Itamar
- Ajustes do Sistema → Privacidade e Segurança: **Gravação de Tela** e **Acessibilidade** para o **Claude** (o app que roda o agente) e para o **OpenScreen**.
- Escolhas do primeiro vídeo (sugestão entre parênteses, vale se ele não disser outra coisa):
  - tela/recurso do GestorPro (Promoções + Guardião de margem, já roteirizado em `output/aula-gestorpro-promocoes/`);
  - voz (voz HeyGen do Itamar, `c463ef5b…`, mixada com `--audio` / `importMedia`);
  - formato (16:9 para YouTube; versão 9:16 depois).

## Decidido em 02/12 (depois do primeiro rascunho)
- Tema: **visão geral** — "Precisa de um escritório de agentes trabalhando para você? O GestorPro é isso." (Itamar trocou o pós-venda por "uma geral"; o pós-venda entra como uma das cenas.)
- Conta: GestorPro aberto no Chrome do Itamar na conta **São Paulo Autopeças**, que NÃO está entre as provas sociais liberadas → **todo dado do cliente sai borrado** ("apague os dados do cliente" = esconder no vídeo; nada é apagado no sistema).
- Olho de privacidade já fechado em 02/12 (botão agora diz "Mostrar valores"). Ele borra valores em R$, títulos e fotos de produto, mas **NÃO** borra:
  - Vendas: coluna CLIENTE (apelido do comprador), número do pedido, data, "Pedidos válidos" e as contagens das abas;
  - Financeiro: Pedidos, Itens vendidos e as variações em % (▲15,4% etc.);
  - Pós-venda: texto dos casos (relato do comprador), número do caso, contagens de reclamação/devolução por conta.
  → blur (`addAnnotation type: "blur"`) em todas essas áreas pelo tempo em que aparecem, conferido com `getFrames`. Se o blur ficar grande demais, cortar a cena.
- Não gravar Inteligência → TikTok Shop (fica em "consultando...").
- Formato: 16:9, 40–50 s, título nos 3 primeiros segundos, legendas curtas; voz HeyGen do Itamar opcional por cima (`--audio`). Fundo claro, CTA "Saiba mais" (nunca "teste grátis").

## Storyboard proposto (mostrar ao Itamar antes de gravar)
| Tempo | Na tela | Legenda | Zoom |
|---|---|---|---|
| 0–4 s | Escritório 3D com os agentes nas mesas (`#/office`) | **Um escritório de agentes trabalhando para você** | aberto |
| 4–10 s | cartões Atendente, Guardião de margem, Analista de estoque | Cada agente cuida de uma área | nos cartões |
| 10–18 s | Operação → Pós-venda (`#/claims`): prazos 0 / 4 / 21 / 15 e "Decisões que esperam você" | O Atendente responde no prazo. Você decide. | nos contadores; texto dos casos borrado |
| 18–26 s | Vendas (`#/sales`): pedidos com taxa, imposto e frete descontados | Cada pedido com a conta que fecha | cabeçalho; cliente, pedido e contagens borrados |
| 26–34 s | Financeiro: visão financeira por loja | Receita, repasse e margem por loja | cartões (valores já borrados); contagens e % borrados |
| 34–42 s | "Entender com a IA" ou "Falar com o Gestor" (só abrir e mostrar; nada que execute ação) | Pergunte em português | no chat |
| 42–48 s | volta ao Escritório | **GestorPro · Saiba mais** | aberto |

## Regras para gravar o GestorPro (as mesmas das aulas)
- Olho de privacidade **fechado**: botão `aria-label="Mostrar valores"` no topo (valores e nomes de produto borrados). Nada de faturamento, margem ou nome da loja na tela ou na fala.
- Nunca clicar em botão que muda dado: Enviar para aprovação, Mandar para a fila, Rodar o motor, Sincronizar, Conferir…, interruptores. Só navegação.
- Esconder o robô flutuante: `.robo-global{display:none!important}`.
- Janela só do app, sem barra do navegador (`--app=` no Chrome com a sessão já logada), ~1600×1000.
- Cliques pelo Claude in Chrome não movem o mouse real: registrar o log de ações e passar em `setPointerTrack`, senão o vídeo sai sem cursor e sem zoom nos cliques.
- Disco: ~6 GB livres em 02/12. Liberar espaço antes de gravações longas.
- Nada é publicado sem "sim" do Itamar.

## Para continuar
Numa sessão nova, dizer: **"continue the OpenScreen demo"** (ou "continua a demo do OpenScreen"). Ler este arquivo e seguir a skill `openscreen-demo` a partir do passo 2 (storyboard).

## Feito em 02/12 (versão com imagens, sem OpenScreen)
- Demo "visão geral" montada a partir de capturas retina da conta São Paulo Autopeças, com os dados do cliente borrados na página e no render: `output/demo-gestorpro-visao-geral/` (`trab/render.py`, `trab/video.html`, `trab/cenas.json` 16:9, `trab/cenas-9x16.json`, `trab/trilha.py`).
- Sem voz (HeyGen sem saldo de API, chave do Gemini inválida). Só trilha sintetizada, baixa.
- Publicada no mesmo dia a pedido do Itamar ("publique no instagram e no shorts", "agora"): Short https://youtube.com/shorts/wiiTtq1spQk e Reel no @tiopstecnologia às 20h39 (ver `publicado.json`).
- A gravação de verdade pelo OpenScreen continua pendente (permissões de Gravação de Tela e Acessibilidade).
