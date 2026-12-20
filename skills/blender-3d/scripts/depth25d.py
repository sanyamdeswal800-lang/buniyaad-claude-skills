"""2.5D parallax from ONE real photo (face, news photo, archive still) using Depth Anything V2 (ONNX, runs on CPU).
python depth25d.py photo.jpg out.mp4 [--dur 3] [--move push|left|right|up] [--amount 0.06]
Near things (face) move more than the background = real depth camera move. 1080x1920 output, cover-cropped."""
import sys, argparse, numpy as np, cv2, onnxruntime as ort, subprocess

MODEL = r"C:\vedit\models\depth-anything-v2-small\onnx\model.onnx"
a = argparse.ArgumentParser(); a.add_argument("img"); a.add_argument("out")
a.add_argument("--dur", type=float, default=3.0); a.add_argument("--move", default="push"); a.add_argument("--amount", type=float, default=0.06)
A = a.parse_args()
W, H, FPS = 1080, 1920, 30

src = cv2.imread(A.img)[:, :, ::-1].astype(np.float32) / 255
h0, w0 = src.shape[:2]; s = max(W / w0, H / h0) * (1 + 2 * A.amount)
img = cv2.resize(src, (int(w0 * s), int(h0 * s)), interpolation=cv2.INTER_CUBIC)
ih, iw = img.shape[:2]

x = cv2.resize(src, (518, 518)); x = ((x - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]).transpose(2, 0, 1)[None].astype(np.float32)
sess = ort.InferenceSession(MODEL, providers=["CPUExecutionProvider"])
d = sess.run(None, {sess.get_inputs()[0].name: x})[0].squeeze()
d = cv2.resize(d, (iw, ih)); d = (d - d.min()) / (d.max() - d.min() + 1e-6)  # 1 = near
d = cv2.GaussianBlur(d, (0, 0), 3)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
ox, oy = (iw - W) / 2, (ih - H) / 2
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", str(FPS), "-i", "-",
                      "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", A.out], stdin=subprocess.PIPE)
n = int(A.dur * FPS); dcrop = d[int(oy):int(oy) + H, int(ox):int(ox) + W]
for k in range(n):
    u = k / max(1, n - 1); u = u * u * (3 - 2 * u); m = A.amount * (u - 0.5) * 2
    if A.move == "push":
        z = 1 + A.amount * u * (0.4 + dcrop)
        mx = (xx - W / 2) / z + W / 2 + ox; my = (yy - H / 2) / z + H / 2 + oy
    else:
        dx, dy = {"left": (1, 0), "right": (-1, 0), "up": (0, 1)}[A.move]
        mx = xx + ox + dx * m * W * dcrop; my = yy + oy + dy * m * H * dcrop * 0.6
    fr = cv2.remap(img, mx.astype(np.float32), my.astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    p.stdin.write((np.clip(fr, 0, 1) * 255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait(); print("DONE", A.out)
