"""OCR (1 quadro/s, tela 1,5x, cores invertidas porque a interface é escura) para achar dado sensível.
uso: python3 ocr_scan.py  -> trab/ocr_hits.json
"""
import csv, glob, io, json, os, re, subprocess
from concurrent.futures import ProcessPoolExecutor

AQUI = os.path.dirname(os.path.abspath(__file__))
PASTA = os.path.join(AQUI, 'trab', 'ocr')
OX, OY, ESC = 63, 75, 1.5
SENS = re.compile(r'isantos|kei\s?imports|kei\s?prod\w*|\bKEI\b|stampa\w*|alberto|edson|igor|emp_\w+|'
                  r'\b\d{7,}\b|[\w.]+@[\w-]+\.\w+|gmail|hotmail|cpf|cnpj|\+?\d[\d\s().-]{9,}\d', re.I)


def um(arq):
    t = int(os.path.basename(arq)[2:7]) - 1
    out = subprocess.run(['tesseract', arq, '-', '--psm', '11', 'tsv'], capture_output=True, text=True).stdout
    linhas = {}
    for r in csv.DictReader(io.StringIO(out), delimiter='\t', quoting=csv.QUOTE_NONE):
        if r.get('level') != '5' or not (r.get('text') or '').strip():
            continue
        x, y, w, h = (int(r[k]) for k in ('left', 'top', 'width', 'height'))
        linhas.setdefault((r['block_num'], r['par_num'], r['line_num']), []).append((x, y, x + w, y + h, r['text']))
    hits = []
    for ws in linhas.values():
        txt, pos = '', []
        for w in ws:
            if txt:
                txt += ' '
            pos.append((len(txt), len(txt) + len(w[4])))
            txt += w[4]
        for m in SENS.finditer(txt):
            for w, (a, b) in zip(ws, pos):
                if a < m.end() and b > m.start():
                    hits.append({'t': t, 'texto': txt, 'palavra': m.group(),
                                 'caixa': [round(OX + w[0] / ESC), round(OY + w[1] / ESC),
                                           round(OX + w[2] / ESC), round(OY + w[3] / ESC)]})
    return hits


if __name__ == '__main__':
    arqs = sorted(glob.glob(os.path.join(PASTA, 's_*.jpg')))
    todos = []
    with ProcessPoolExecutor(4) as ex:
        for h in ex.map(um, arqs, chunksize=8):
            todos.extend(h)
    json.dump(todos, open(os.path.join(AQUI, 'trab', 'ocr_hits.json'), 'w'), ensure_ascii=False)
    print('quadros', len(arqs), 'hits', len(todos))
