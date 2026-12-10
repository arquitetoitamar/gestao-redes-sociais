"""Plano editorial do vídeo da expedição (tempos no BRUTO, em segundos).

Lido por monta.py e motions.py. Conferir com trab/leitura.txt (transcrição) e os quadros em trab/k/.
"""

INICIO, FIM = 9.03, 857.40

# trechos que saem (reel do Roque encurtado + tropeços de fala)
CORTES = [
    (13.00, 18.42),    # reel: "é isso aqui é um sistema nosso de saída de pacote..."
    (36.55, 53.17),    # reel: "a galera da expedição vem e pega... quem coletou"
    (112.70, 130.35),  # "eu posso qual é a maneira mais simples... algumas ocupações"
    (164.40, 171.40),  # "então tô gravando esse vídeo sem muita preparação..."
    (328.00, 343.40),  # "eu sei que vocês não têm muito tempo... já passou um minuto e 13"
]

# pausas: até ACELERA_MIN viram PAUSA_FICA; acima disso o trecho é acelerado (vídeo rápido, sem som)
PAUSA_MIN, PAUSA_FICA = 0.30, 0.22
ACELERA_MIN = 1.6
ACELERA_DUR = (0.9, 2.6)          # duração final de um silêncio acelerado (mín, máx)
SEM_ACELERAR = [(853.0, 860.0)]   # o fim fica no tempo normal (cartão final)

TELA = (63, 75, 1653, 968)        # 1590 x 893 (16:9)
CHEIA = (63, 75, 1430, 968)       # tela sem a faixa que fica atrás da câmera do Vids (1367 x 893)
CHEIA169 = (63, 75, 1430, 845)    # o mesmo em 16:9, para a tela cheia
REEL = (536, 134, 1018, 966)      # o reel do Roque aberto no QuickTime (9:16), depois de ampliar
REEL0 = (630, 105, 1020, 805)     # janela menor antes de ampliar (até ~19 s)


def r169(cx, cy, w):
    h = w * 9 / 16
    return (round(cx - w / 2), round(cy - h / 2), round(cx + w / 2), round(cy + h / 2))


# chaves de layout: (tempo no bruto, layout, retângulo de foco na tela)
#   reel  = reel em pé + câmera grande ao lado
#   cam   = câmera grande (falando) + tela pequena
#   split = tela à esquerda + câmera média à direita
#   full  = tela cheia (com zoom) + câmera em círculo
LAYOUT = [
    (INICIO, 'reel', REEL0),
    (19.3, 'reel', REEL),
    (61.00, 'cam', CHEIA),
    (99.50, 'split', CHEIA),
    (133.0, 'full', r169(794, 610, 1060)),      # arrastando o vídeo para o Claude
    (171.6, 'full', (63, 140, 1393, 888)),      # Marketplace Connect: conectar conta
    (196.0, 'full', r169(880, 500, 1180)),      # integrações
    (210.0, 'full', r169(800, 560, 1180)),      # plugins do Claude e conector personalizado
    (237.5, 'full', r169(792, 626, 1000)),      # digitando o prompt
    (266.0, 'split', CHEIA),
    (286.5, 'cam', CHEIA),
    (322.0, 'split', CHEIA),
    (362.0, 'full', r169(796, 520, 1093)),      # o plano do Claude
    (429.6, 'split', CHEIA),                    # mostra as lojas conectadas (borrado)
    (437.8, 'full', r169(796, 520, 1093)),
    (466.5, 'full', r169(652, 487, 900)),       # perguntas do Claude
    (505.0, 'split', CHEIA),
    (527.0, 'cam', CHEIA),
    (552.0, 'split', CHEIA),
    (569.0, 'cam', CHEIA),
    (606.5, 'split', CHEIA),
    (659.0, 'cam', CHEIA),
    (684.0, 'full', CHEIA169),                     # esperando o Claude construir (acelerado)
    (711.3, 'full', (560, 215, 1440, 710)),     # Operação 360 pronta
    (730.5, 'split', CHEIA),
    (744.0, 'full', (560, 215, 1440, 710)),     # rodar agora
    (751.5, 'cam', CHEIA),
    (784.0, 'full', (270, 292, 1440, 950)),     # configuração
    (826.0, 'cam', CHEIA),
]
TRANS = 0.6

CAPITULOS = [
    {'num': 1, 'titulo': 'Precisa ser programador?', 'src': 72.6},
    {'num': 2, 'titulo': 'Conectando o Marketplace Connect ao Claude', 'src': 171.6},
    {'num': 3, 'titulo': 'O prompt: planeje a solução do vídeo', 'src': 237.5},
    {'num': 4, 'titulo': 'O plano do Claude', 'src': 362.0},
    {'num': 5, 'titulo': 'Impressão automática e bipagem', 'src': 505.0},
    {'num': 6, 'titulo': 'O sistema pronto: Operação 360°', 'src': 711.3},
    {'num': 7, 'titulo': 'Configuração e próximos passos', 'src': 784.0},
]

DESTAQUES = [
    {'id': 'citizen', 'titulo': 'Citizen developer', 'icone': '🧑‍💼', 'src': 82.0, 'lado': 'esq',
     'texto': 'A pessoa de negócio cria as próprias aplicações com IA. Sem precisar programar.'},
    {'id': 'conector', 'titulo': 'Conector no Claude', 'icone': '🔌', 'src': 216.5,
     'texto': 'Plugins → Adicionar conector personalizado → cole o endereço do Marketplace Connect.'},
    {'id': 'planeje', 'titulo': 'Peça o plano primeiro', 'icone': '🧭', 'src': 256.6,
     'texto': 'A IA assiste ao vídeo, cruza com as ferramentas da sua conta e diz o caminho antes de construir.'},
    {'id': 'jafaz', 'titulo': 'O que já existe pronto', 'icone': '✅', 'src': 407.2,
     'texto': 'Puxar pedidos, emitir a nota, mandar a nota ao canal, gerar a etiqueta e olhar os prazos.'},
    {'id': 'robo', 'titulo': 'Robô de impressão', 'icone': '🖨️', 'src': 559.5, 'lado': 'esq',
     'texto': 'A cada 30 minutos ele busca os pedidos prontos e manda as etiquetas para a impressora da expedição.'},
    {'id': 'bip', 'titulo': 'Bipagem no celular', 'icone': '📱', 'src': 586.7, 'lado': 'esq',
     'texto': 'Um app simples no celular do funcionário confirma o que foi embalado. Serve até um Android velho.'},
    {'id': 'code', 'titulo': 'Quer algo mais robusto?', 'icone': '💻', 'src': 763.5, 'lado': 'esq',
     'texto': 'Continue no Claude Code e transforme em um aplicativo para Windows.'},
]

CTA = [176.9, 470.0, 834.9]   # pílula "Saiba mais: link na descrição"
INTRO = 61.2                   # cartão de título quando o Itamar começa a falar
NOME = 76.0                    # nome e cargo
CREDITO = INICIO               # crédito do reel
FINAL = 849.8                  # cartão final com os links (segura até o fim)

# borrões fixos (além do OCR): (início, fim, caixa no bruto)
BORROES = [
    (171.5, 200.5, (300, 540, 575, 960)),      # lista de contas do Marketplace Connect (atrás do modal)
    (181.0, 181.85, (290, 470, 720, 970)),     # Suas Integrações: nomes e IDs das contas 
    (181.75, 193.75, (290, 470, 580, 970)),    # idem, só a parte atrás do modal "Conectar nova conta"
    (193.65, 200.5, (290, 470, 720, 970)),     # idem, depois que o modal fecha
    (209.0, 240.3, (66, 225, 432, 960)),       # barra lateral do Claude inteira: projetos e conversas com nome de loja/cliente
    (430.6, 437.7, (300, 150, 760, 960)),      # lojas conectadas (nomes e IDs)
    (771.0, 777.7, (66, 110, 492, 968)),       # barra lateral com conversas de clientes
    (730.8, 741.2, (680, 330, 1430, 600)),     # 1º modal de configuração: conta ML (meliUserId) e empresa emitente
]

LINKS = {
    'comece': 'l.tiops.com.br/comece',
    'whatsapp': 'l.tiops.com.br/comunidade',
    'instagram': '@tiopstecnologia',
    'tiktok': '@itamarfrombrazil',
}
