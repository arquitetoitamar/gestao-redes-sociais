# Anúncio Meta do Reel do Muse (11/12/2026)

Rascunho criado pelo conector Meta ADS (não publicado; publica com `ads_activate_entity` na campanha).

- Campanha `120255635147850007` "MC | Muse conectar | Reel 11/12 | Tráfego LPV | 11-18/12"
  - Tráfego, CBO, orçamento total R$ 210, fim 18/12 23h59
- Conjunto `120255635148660007`: visitas à página (LPV), Brasil, 25+ (sugestão 25–55),
  público do A1 como sugestão (donos de pequeno negócio, admins de página, interesse Mercado Livre),
  Advantage+ público e posicionamentos
- Anúncio `120255635149820007`, criativo `1054874377636349`: post existente do Reel (IG media 17959642533285305)
  + botão Saiba mais → https://l.tiops.com.br/comece?o=meta-muse
- Comentário CONNECT no anúncio cai no post → ManyChat

## Bloqueios em 11/12
- Conta com "limite de gastos atingido" desde ~01/12 (nada entrega, nem o A1). Cobrança pede código 2FA do Itamar.
- ManyChat deslogado no Chrome.

## Rastreio de assinaturas
- Pixel recebe Purchase (servidor, webhook Stripe) e CompleteRegistration, mas o Meta atribui 0 aos anúncios.
- Causa: o link curto l.tiops.com.br descarta o fbclid (repasse.ts só repassa o, ind, utm_*). Cobertura de fbc no PageView: 1,6%.
- Purchase sai só com email + external_id (EMQ 4,6). Tarefa separada aberta para o conserto (repo meli-oauth-buddy).
- Até lá: medir pela origem `?o=meta-muse` no link curto + Stripe.

## Revisão das campanhas (11/12, últimos 30 dias)
| Campanha | Gasto | Visitas | R$/visita | Decisão |
|---|---|---|---|---|
| A1 Topo VSL /comece | R$ 429 | 2.668 | R$ 0,16 | manter; R$ 150 restantes até 13/12, volta quando o limite liberar |
| C Remarketing /comece | R$ 199 | 777 | R$ 0,26 | encerrada em 04/12; religar só com OK |
| 1 milhão de visualizações | R$ 316 | 36 | R$ 8,78 | segue pausada (pior custo) |
| Seguidores visita ao perfil | R$ 52 | — | — | segue pausada (0 seguidores atribuídos) |

## ManyChat (11/12)
- `CONNECT - Marketplace Connect` (geral, qualquer post) manda o passo a passo do **Claude**.
- Criada e **LIVE** `CONNECT - Reel Muse conectar (11/12)`: só no Reel do Muse, palavra CONNECT, DM com os 4 passos do Muse.
  Botões: "Conectar minha loja" → l.tiops.com.br/automatizar-loja?o=manychat-muse · "Saiba mais" → l.tiops.com.br/connect-saiba-mais?o=manychat-muse
- Gatilho de post específico deve ter prioridade sobre o de "qualquer post"; conferir no primeiro comentário real.

## Rastreio (11/12)
- PR arquitetoitamar/meli-oauth-buddy#787: link curto repassa fbclid; tela Integrações manda origem/fbp/fbc ao checkout. Aguardando merge.
- Diagnóstico Stripe 07–10/12: maioria das assinaturas MC fecha pelo Payment Link estático (sem metadata) → Purchase segue só com e-mail.

## Publicação (11/12)
- Bloqueio era saldo pré-pago zerado (não limite). Itamar recarregou R$ 500 por Pix.
- Campanha Muse publicada e ativa; anúncio aprovado, entrega "preparando".
- Topo VSL /comece (até 13/12) voltou a entregar com A3 (MadeiraMadeira) e A4 (Reel série #20 Devolução).
