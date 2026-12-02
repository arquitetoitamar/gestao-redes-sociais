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
