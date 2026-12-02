"""Trilha da demo (sintetizada em numpy, sem direitos de terceiros): pad + baixo + batida leve, whoosh nas trocas de tela.
Saída: trab/trilha.wav (48 kHz estéreo, 48 s)."""
import json, os, subprocess
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt
AQUI = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(AQUI, '../../..'))
SFX = os.path.join(REPO, '.agents/skills/media-use/audio/assets/sfx')
cfg = json.load(open(os.path.join(AQUI, 'cenas.json')))
SR = 48000; DUR = max(c['fim'] for c in cfg['cenas']); N = int(DUR * SR)
rng = np.random.default_rng(11)
lp = lambda x, f: sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
hp = lambda x, f: sosfilt(butter(2, f, 'high', fs=SR, output='sos'), x)
def ler(p):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)
def add(buf, x, t0, g=1.0):
    i = int(t0 * SR)
    if i >= len(buf): return
    x = x[:len(buf) - i]; buf[i:i + len(x)] += g * x
bpm = 104; beat = 60 / bpm; m = np.zeros(N)
def kick():
    tt = np.arange(int(.3 * SR)) / SR; f = 48 + 80 * np.exp(-tt * 30)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 10)
def hat():
    tt = np.arange(int(.04 * SR)) / SR; return hp(rng.standard_normal(len(tt)), 8000) * np.exp(-tt * 80)
def pad(f, d):
    tt = np.arange(int(d * SR)) / SR
    x = sum(np.sin(2 * np.pi * f * k * tt + rng.uniform(0, 6)) / (i + 1) for i, k in enumerate([1, 1.004, 2, 0.996, 3]))
    return lp(x, 1800) * np.minimum(1, tt / .4) * np.minimum(1, (d - tt) / .5)
def baixo(f, d):
    tt = np.arange(int(d * SR)) / SR
    return lp(np.sin(2 * np.pi * f * tt) + .3 * np.sin(4 * np.pi * f * tt), 260) * np.exp(-tt * 2.5)
def sino(f, d=.9):
    tt = np.arange(int(d * SR)) / SR
    return (np.sin(2 * np.pi * f * tt) + .35 * np.sin(2 * np.pi * 2.01 * f * tt)) * np.exp(-tt * 4)
# Dó maior, I - V - vi - IV (Dó, Sol, Lá m, Fá)
acordes = [(261.6, 329.6, 392.0), (246.9, 293.7, 392.0), (220.0, 261.6, 329.6), (220.0, 261.6, 349.2)]
baixos = [65.4, 98.0, 110.0, 87.3]
arpejo = [523.3, 659.3, 784.0, 659.3]
b = 0; t = 0.0
while t < DUR:
    c = int(b // 8) % 4
    if b % 8 == 0:
        for f in acordes[c]: add(m, pad(f, 8 * beat + .3), t, .055)
    if t >= 2.0:  # batida entra depois do título
        if b % 2 == 0: add(m, kick(), t, .42)
        add(m, hat(), t + beat / 2, .07)
    if b % 2 == 0: add(m, baixo(baixos[c], beat * 1.8), t, .2)
    add(m, sino(arpejo[b % 4] * (1 if c != 2 else 0.84)), t, .028)
    b += 1; t = b * beat
m = lp(m, 9500)
fx = np.zeros(N)
trocas = sorted({c['ini'] for c in cfg['cenas'] if c['ini'] > 0})
for t0 in trocas:
    mesma = any(c['ini'] == t0 and c['img'] == p['img'] for c in cfg['cenas'] for p in cfg['cenas'] if p['fim'] == t0)
    if mesma: add(fx, ler(os.path.join(SFX, 'pop.mp3')), t0 + .35, .22)
    else: add(fx, ler(os.path.join(SFX, 'whoosh-short.mp3')), t0 - .3, .3)
if cfg.get('fim'):
    add(fx, ler(os.path.join(SFX, 'riser.mp3')), cfg['fim'] - 1.2, .16)
    add(fx, ler(os.path.join(SFX, 'chime.mp3')), cfg['fim'] + .1, .25)
mix = m + fx
mix[:int(.6 * SR)] *= np.linspace(0, 1, int(.6 * SR))
mix[-int(1.8 * SR):] *= np.linspace(1, 0, int(1.8 * SR))
rms = np.sqrt(np.mean(mix ** 2)); mix *= 10 ** (-21 / 20) / rms  # trilha baixa: ~-21 dBFS RMS
mix = np.clip(mix, -.89, .89)
wavfile.write(os.path.join(AQUI, 'trilha.wav'), SR, np.stack([mix, mix], 1).astype(np.float32))
print('ok', round(len(mix) / SR, 2), 's, pico', round(float(np.max(np.abs(mix))), 2))
