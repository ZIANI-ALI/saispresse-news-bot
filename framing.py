"""Cadrage dkki: kanl9aw nas (NanoDet, Apache-2.0) w wjouh (YuNet, MIT) f tswira, w kankhtaro l crop
bach 7tta wa7d mn l mohimin ma yt9te3 f nossou (tswira dima 3amra l cover).
Ila ma kaynach models/onnxruntime/opencv: None (l 9dim)."""
from __future__ import annotations

import threading
from pathlib import Path

import numpy as np
from PIL import Image

MODELS = Path(__file__).with_name("models")
NANODET = MODELS / "object_detection_nanodet_2022nov.onnx"
YUNET = MODELS / "face_detection_yunet_2023mar.onnx"
_STRIDES = (8, 16, 32)
_IN = 416
_lock = threading.Lock()  # YuNet (setInputSize + detect) machi thread-safe: maqal w l bot y9dro ykhdmo f nefs l w9t
_det = None  # (onnx session, anchors, face detector | None) wla False ila ma khdamch


def _load():
    global _det
    if _det is None:
        try:
            import onnxruntime as ort
            o = ort.SessionOptions()
            o.log_severity_level = 3
            sess = ort.InferenceSession(str(NANODET), o, providers=["CPUExecutionProvider"])
            anchors = []
            for st in _STRIDES:
                n = _IN // st
                xv, yv = np.meshgrid(np.arange(n) * st, np.arange(n) * st)
                anchors.append(np.column_stack((xv.ravel() + 0.5 * (st - 1), yv.ravel() + 0.5 * (st - 1))))
            face = None
            try:
                import cv2
                face = cv2.FaceDetectorYN.create(str(YUNET), "", (320, 320), 0.7, 0.3, 5000)
            except Exception:  # bla opencv: ghir nas
                face = None
            _det = (sess, anchors, face)
        except Exception:
            _det = False
    return _det or None


def _persons(det, a: np.ndarray) -> list[tuple[float, float, float, float, float]]:
    sess, anchors, _ = det
    h, w = a.shape[:2]
    k = _IN / max(h, w)
    nh, nw = max(1, round(h * k)), max(1, round(w * k))
    small = np.asarray(Image.fromarray(a).resize((nw, nh), Image.BILINEAR))
    pad = np.zeros((_IN, _IN, 3), np.float32)
    pad[:nh, :nw] = small[:, :, ::-1]  # BGR
    x = (pad - [103.53, 116.28, 123.675]) / [57.375, 57.12, 58.395]
    outs = sess.run(None, {sess.get_inputs()[0].name: x.astype(np.float32).transpose(2, 0, 1)[None]})
    boxes, scores = [], []
    for st, cs, bp, an in zip(_STRIDES, outs[:3], outs[3:], anchors):
        cs, bp = cs.reshape(-1, cs.shape[-1]), bp.reshape(-1, 8)
        e = np.exp(bp - bp.max(1, keepdims=True))
        d = ((e / e.sum(1, keepdims=True)) @ np.arange(8)).reshape(-1, 4) * st
        boxes.append(np.column_stack([an[:, 0] - d[:, 0], an[:, 1] - d[:, 1], an[:, 0] + d[:, 2], an[:, 1] + d[:, 3]]))
        scores.append(cs[:, 0])  # class 0 = person
    boxes, scores = np.concatenate(boxes) / k, np.concatenate(scores)
    keep = []
    for i in np.argsort(-scores):  # NMS
        if scores[i] < 0.4 or len(keep) >= 20:
            break
        b = boxes[i]
        if all(_iou(b, boxes[j]) < 0.5 for j in keep):
            keep.append(i)
    return [(*np.clip(boxes[i], 0, [w, h, w, h]).tolist(), float(scores[i])) for i in keep]


def _iou(a, b) -> float:
    ix = max(0.0, min(a[2], b[2]) - max(a[0], b[0]))
    iy = max(0.0, min(a[3], b[3]) - max(a[1], b[1]))
    inter = ix * iy
    return inter / ((a[2] - a[0]) * (a[3] - a[1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter + 1e-9)


def _faces(det, a: np.ndarray) -> list[tuple[float, float, float, float]]:
    face = det[2]
    if face is None:
        return []
    h, w = a.shape[:2]
    k = min(1.0, 960 / max(h, w))
    small = np.ascontiguousarray(np.asarray(Image.fromarray(a).resize((max(1, round(w * k)), max(1, round(h * k)))))[:, :, ::-1])
    try:
        face.setInputSize((small.shape[1], small.shape[0]))
        _, f = face.detect(small)
    except Exception:
        return []
    return [] if f is None else [(r[0] / k, r[1] / k, (r[0] + r[2]) / k, (r[1] + r[3]) / k) for r in f]


def _sharp(gray: np.ndarray, b) -> float:
    x1, y1, x2, y2 = (int(v) for v in b)
    g = gray[y1:y2, x1:x2]
    if g.shape[0] < 8 or g.shape[1] < 8:
        return 0.0
    lap = g[1:-1, 1:-1] * 4 - g[:-2, 1:-1] - g[2:, 1:-1] - g[1:-1, :-2] - g[1:-1, 2:]
    return float(lap.var())


def subjects(img: Image.Image) -> list[tuple] | None:
    """L mohimin f tswira: (x1, y1, x2, y2, wazn). Nas kbar (>= 45% d l 3lou wla 3ndhom wjeh kbir) w wjouh
    kbar (portrait): (x1, y1, x2, y2, wazn, mflou, x d l wjeh | None).
    Wazn = mesa7a × (wjeh ban) × (wadi7 machi mflou).
    None ila ma kaynch detecteur."""
    cached = img.info.get("_subs")
    if cached and cached[0] == img.size:
        return cached[1]
    with _lock:
        det = _load()
        if det is None:
            return None
        out = _subjects(det, img)
    img.info["_subs"] = (img.size, out)
    return out


def _subjects(det, img: Image.Image):
    a = np.asarray(img.convert("RGB"))
    h, w = a.shape[:2]
    try:
        persons, faces = _persons(det, a), _faces(det, a)
    except Exception:
        return None
    gray = np.asarray(img.convert("L"), dtype=np.float32)
    big_faces = [f for f in faces if (f[3] - f[1]) >= 0.07 * h]
    out = []
    for p in persons:
        x1, y1, x2, y2, s = p
        ph = y2 - y1
        inner = [f for f in faces if f[0] >= x1 - 5 and f[2] <= x2 + 5 and f[1] >= y1 - 5 and f[3] <= y2 + 5]
        has_face = bool(inner)
        fcx = (max(inner, key=lambda f: f[2] - f[0])[0] + max(inner, key=lambda f: f[2] - f[0])[2]) / 2 if inner else None
        if ph < 0.45 * h and not any(f[0] >= x1 and f[2] <= x2 and f[1] >= y1 and f[3] <= y2 for f in big_faces):
            continue  # jomhour / nas sghar f l khalfiya
        out.append([x1, y1, x2, y2, (x2 - x1) * ph * (1.6 if has_face else 1.0), _sharp(gray, p[:4]), fcx])
    for f in big_faces:  # wjeh kbir bla jism (portrait / close-up)
        if not any(f[0] >= o[0] - 5 and f[2] <= o[2] + 5 and f[1] >= o[1] - 5 and f[3] <= o[3] + 5 for o in out):
            fw, fh = f[2] - f[0], f[3] - f[1]
            box = [max(0, f[0] - fw * 0.6), max(0, f[1] - fh * 0.5), min(w, f[2] + fw * 0.6), min(h, f[3] + fh * 1.5)]
            out.append(box + [(box[2] - box[0]) * (box[3] - box[1]) * 1.6, _sharp(gray, f), (f[0] + f[2]) / 2])
    if not out:
        return []
    top = max(o[5] for o in out) or 1.0
    # mflou (premier plan / khalfiya): wazn 9lil, w ymken ykhrej mn l crop
    return [(o[0], o[1], o[2], o[3], o[4] * (0.3 if o[5] < 0.25 * top else 1.0), o[5] < 0.25 * top, o[6])
            for o in out]


def plan(img: Image.Image, size: tuple[int, int], focus: tuple[float, float] | None = None):
    """('crop', box) wla None (bla detection / bla nas: l methode l 9dima). Box b nefs ratio d l format:
    nas yla ma dkhlouch kamlin, kankhtaro li dkhlou kamlin (wadi7in 9bel), bla ma n9te3o 7tta wa7d f nossou.
    focus: (x, y) 0..1 d l chakhs l mohim f l khabar (Gemini: li kayatsallam jai2iza, li kayhder...):
    howa li kaykoun f l wost d l crop, w l khrin ghir ila dkhlou."""
    subs = subjects(img)
    W, H = img.size
    if focus and not subs:  # bla detection: ghir ncentriw 3la l point
        subs = [(focus[0] * W - 0.1 * W, 0, focus[0] * W + 0.1 * W, H, 1.0, False, focus[0] * W)]
    if not subs:
        return None
    key = None
    if focus:
        fx, fy = focus[0] * W, focus[1] * H
        inside = [s for s in subs if s[0] <= fx <= s[2] and s[1] <= fy <= s[3]]
        key = min(inside, key=lambda s: (s[2] - s[0]) * (s[3] - s[1])) if inside else \
            min(subs, key=lambda s: abs((s[0] + s[2]) / 2 - fx))
        total0 = sum(s[4] for s in subs)
        subs = [(*s[:4], s[4] + 3 * total0, *s[5:]) if s is key else s for s in subs]
        key = subs[[i for i, s in enumerate(subs) if s[4] > 3 * total0][0]]
    ratio = size[0] / size[1]
    total = sum(s[4] for s in subs)
    if W / H > ratio:  # 3rida: n9elbo 3la x
        cw = round(H * ratio)
        # chakhs kbir (close-up / portrait): ma khassoch ykoun kaml, ghir l wjeh w ktafo (jnab ymken yt9t3o)
        req = []
        for s in subs:
            if s[2] - s[0] > 0.75 * cw:
                c = s[6] if s[6] is not None else (s[0] + s[2]) / 2
                req.append((c - 0.375 * cw, s[1], c + 0.375 * cw, s[3], s[4], s[5], s[6]))
            else:
                req.append(s)
        subs = req
        best, best_sc = None, -1e18
        for x in range(0, W - cw + 1, max(1, (W - cw) // 120 or 1)):
            kept = cut = 0.0
            for s in subs:
                fr = max(0.0, min(s[2], x + cw) - max(s[0], x)) / max(1.0, s[2] - s[0])
                if fr >= 0.92:
                    kept += s[4]
                elif fr > 0.08:
                    cut += s[4] * fr  # jism m9te3: a9b7 7aja
            cx = x + cw / 2
            mass = sum(s[4] * (s[0] + s[2]) / 2 for s in subs if s[0] >= x - 5 and s[2] <= x + cw + 5)
            mc = mass / kept if kept else W / 2
            if key is not None:  # l mohim f l wost (machi wast d jma3a)
                mc = key[6] if key[6] is not None else (key[0] + key[2]) / 2
            sc = kept - 2.0 * cut - 0.15 * total * abs(cx - mc) / cw
            if sc > best_sc:
                best, best_sc = x, sc
        # dima tswira 3amra l cover: l crop li fih ktar nas kamlin, w 7tta wa7d ma kayt9te3 f nossou
        return "crop", (best, 0, best + cw, H)
    ch = round(W / ratio)  # twila: n9elbo 3la y, w nkhelliw r2ous dima
    top_need = min(s[1] for s in subs)
    bot_need = max(s[3] for s in subs)
    y = min(max(0, top_need - 0.08 * ch), H - ch)
    if bot_need - top_need > ch:  # ma kaydkhlouch: r2ous l owla (rjlin y9dro yt9t3o)
        y = max(0, top_need - 0.05 * ch)
    return "crop", (0, round(y), W, round(y) + ch)

