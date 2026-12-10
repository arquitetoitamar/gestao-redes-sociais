"""Rosto na câmera (YuNet), 2x por segundo -> trab/rosto.json [[t, cx, cy, lado]] em coordenadas do bruto."""
import json, os, subprocess
import cv2, numpy as np
AQUI = os.path.dirname(os.path.abspath(__file__))
YUNET = '/Users/itamar/tools/autoclip/venv/lib/python3.11/site-packages/backend/assets/models/face_detection_yunet_2023mar.onnx'
X0, Y0, L = 1434, 245, 474
det = cv2.FaceDetectorYN.create(YUNET, '', (L, L), 0.6)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', os.path.join(AQUI, 'trab', 'bruto.mp4'), '-vf', f'fps=2,crop={L}:{L}:{X0}:{Y0}',
                      '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=subprocess.PIPE)
out, i = [], 0
while True:
    b = p.stdout.read(L * L * 3)
    if len(b) < L * L * 3:
        break
    q = np.frombuffer(b, np.uint8).reshape(L, L, 3)
    _, f = det.detect(q)
    if f is not None and len(f):
        x, y, w, h = max(f, key=lambda r: r[2] * r[3])[:4]
        out.append([i / 2, float(X0 + x + w / 2), float(Y0 + y + h / 2), float(max(w, h))])
    i += 1
json.dump(out, open(os.path.join(AQUI, 'trab', 'rosto.json'), 'w'))
print('quadros', i, 'com rosto', len(out))
