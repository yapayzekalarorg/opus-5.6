"""Duruşlardan neon tüp yolları -> veri/neon.npz (birim: Filiz boyu; x sağ, z yukarı)"""
import os, numpy as np, cv2, json
KOK = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); D = dict(np.load(KOK + '/veri/filiz.npz')); Q = np.load(KOK + '/cache/neon_durus.npz'); S = 1000; OX, OY = 900, 1300; W, H = 1800, 1400
K = np.concatenate([D['yesil_k'], np.full(len(D['kol_k']), 3)]); T = np.concatenate([D['yesil_t'], D['kol_t'] + 87014]); P0 = np.concatenate([D['yesil_p'], D['kol_p']]); px = lambda q: np.stack([q[:, 0] * S + OX, OY - q[:, 1] * S], 1)
def ras(q, t): I = np.zeros((H, W), np.uint8); [cv2.fillConvexPoly(I, a, 255, 8, 3) for a in np.round(px(q)[t] * 8).astype(np.int32)]; return cv2.morphologyEx(I, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
def yum(p, kapali, g=5):
    n = len(p); k = np.exp(-.5 * (np.arange(-3 * g, 3 * g + 1) / g) ** 2); k /= k.sum(); r = 3 * g
    if n < 8: return p
    q = np.concatenate([p[-r:], p, p[:r]]) if kapali and n > r else np.pad(p, ((r, r), (0, 0)), 'reflect', reflect_type='odd') if n > r else p
    return np.stack([np.convolve(q[:, i], k, 'valid') for i in (0, 1)], 1) if len(q) > 2 * r else p
def orn(p, adim, kapali):
    if kapali: p = np.concatenate([p, p[:1]])
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); n = max(int(d[-1] / adim), 3); u = np.linspace(0, d[-1], n); return np.stack([np.interp(u, d, p[:, i]) for i in (0, 1)], 1)
def kon(M, ic, on=None, enaz=60):
    """Maskenin içe çekilmiş konturu; ön parçaların altında kalan yerler kesilir"""
    A = cv2.erode(M, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * ic + 1, 2 * ic + 1))); C = [c[:, 0].astype(float) for c in cv2.findContours(A, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)[0] if len(c) > enaz]; O = []
    B = None if on is None else cv2.dilate(on, np.ones((13, 13), np.uint8))
    for c in C:
        c = orn(yum(orn(c, 2, True), True, 6), 6, True)
        if B is None: O.append((c, True)); continue
        g = np.array([B[int(np.clip(y, 0, H - 1)), int(np.clip(x, 0, W - 1))] == 0 for x, y in c])
        if g.all(): O.append((c, True)); continue
        if not g.any(): continue
        i0 = int(np.nonzero(~g)[0][0]); c, g = np.roll(c, -i0, 0), np.roll(g, -i0); s = None
        for j in range(len(c) + 1):
            if j < len(c) and g[j]: s = j if s is None else s
            elif s is not None: (j - s > 5) and O.append((c[s:j], False)); s = None
    return O
def svg(d):
    t = d.replace('M', ' M ').replace('C', ' C ').replace('L', ' L ').split(); i = 0; P = []
    while i < len(t):
        if t[i] in 'ML': c = np.array([[float(t[i + 1]), float(t[i + 2])]]); P = c if len(P) == 0 else np.concatenate([P, P[-1] + (c - P[-1]) * np.linspace(0, 1, 12)[1:, None]]); i += 3
        else:
            i += 1
            while i < len(t) and t[i] not in 'MCL': a, b, e = (np.array([float(t[i + 2 * j]), float(t[i + 2 * j + 1])]) for j in range(3)); u = np.linspace(0, 1, 24)[1:, None]; P = np.concatenate([P, (1 - u) ** 3 * P[-1] + 3 * u * (1 - u) ** 2 * a + 3 * u * u * (1 - u) * b + u ** 3 * e]); i += 6
    return P
DAMAR = ['M570 536 C570 505 545 445 520 390 C508 362 503 350 500 330 C491 285 489 220 492 160', 'M507 362 C492 325 455 290 414 260', 'M507 362 C510 322 535 283 571 257', 'M600 528 C598 490 630 450 680 420 C705 405 722 400 742 390 C790 376 850 378 900 390', 'M736 393 C762 378 774 355 776 329', 'M736 393 C775 392 808 410 826 440']
YZ = [['M514 639 C528 625 552 625 570 643', 'M633 641 C648 624 670 622 687 635', 'M526 668 L567 668 C567 684 558 692 546 692 C534 692 526 683 526 668', 'M642 666 L682 664 C683 680 674 689 662 689 C650 689 642 681 642 666', 'M569 771 C588 778 610 778 628 770 C632 790 618 815 599 815 C580 815 566 792 569 771'], ['M514 635 C528 621 552 621 570 639', 'M633 637 C648 620 670 618 687 631', 'M512 684 C524 658 556 657 570 684', 'M637 683 C650 656 680 655 692 680', 'M562 769 C585 777 613 777 636 768 C640 796 622 826 599 826 C576 826 559 796 562 769'],
      ['M514 628 C528 608 552 604 570 612', 'M633 610 C648 600 670 604 687 624', 'M511 676 C528 666 552 666 571 677', 'M635 675 C652 664 676 664 692 673', 'M572 768 C588 762 610 762 626 768 C636 784 632 812 599 814 C566 812 562 784 572 768'], ['M516 636 C530 634 552 640 568 652', 'M636 652 C650 640 672 632 686 634', 'M514 656 L566 673 L516 690', 'M690 652 L638 671 L690 687', 'M556 766 C582 760 616 760 642 765 C652 792 636 838 599 840 C562 838 546 792 556 766']]
BK = np.concatenate([D[r + '_i'][np.arange(len(D[r + '_i'])), D[r + '_w'].argmax(1)] for r in ('yesil', 'kol')]); O = {}; pan = np.zeros((H, W), np.uint8)
def tasi(q, d, msk, z):
    """Çizim px yolunu duruşa taşı: en yakın köşelerin afin hareketi"""
    p = svg(d); k = 2000 / (2000 - z); m = np.stack([(p[:, 0] - 590) / k, 535 - (p[:, 1] - 627) / k], 1); A = P0[msk]; B = q[msk]; o = []
    for a in m: w = np.exp(-((A[:, :2] - a) ** 2).sum(1) / (2 * 14. ** 2)) + 1e-12; w /= w.sum(); o.append((w[:, None] * B).sum(0) + (a - (w[:, None] * A[:, :2]).sum(0)) / 1135)
    return px(np.array(o))
for i in range(4):
    q, b = Q[f'g{i}'], Q[f'b{i}']; f = lambda m: ras(q, T[m[T].all(1)]); gv = f((K == 0) | (K == 4)); ys = f((K == 1) & np.isin(BK, (2, 3))); yr = f((K == 1) & np.isin(BK, (4, 5))); kl = f((K == 3)); by = ras(b, D['biyik_t']); pan |= gv | ys | yr | kl | by
    L = dict(govde=kon(gv, 7, by | cv2.erode(kl, np.ones((9, 9), np.uint8))), yap=kon(ys, 7) + kon(yr, 7, ys), kol=kon(kl, 6, by), biyik=kon(by, 11), damar=[(orn(yum(tasi(q, d, (K == 1) | ((K == 0) & (P0[:, 1] > 600)), -60), False, 3), 6, False), False) for d in DAMAR], yuz=[(orn(tasi(q, d, (K == 0) & (P0[:, 2] > 20), 145), 4, False), False) for d in YZ[i]])
    for ad, C in L.items(): O[f'{ad}{i}_n'] = len(C); [O.update({f'{ad}{i}_{j}': np.append(((c - [OX, OY]) * [1, -1] / S).ravel(), float(kp))}) for j, (c, kp) in enumerate(C)]
    O[f'bp{i}'] = (kon(cv2.dilate(by, np.ones((5, 5), np.uint8)), 1)[0][0] - [OX, OY]) * [1, -1] / S
    I = np.zeros((H, W, 3), np.uint8)
    for ad, r in (('govde', (90, 255, 120)), ('yap', (120, 255, 160)), ('kol', (220, 230, 40)), ('damar', (255, 255, 255)), ('biyik', (230, 230, 255)), ('yuz', (90, 200, 255))): [cv2.polylines(I, [np.int32(c)], kp, r, 5, cv2.LINE_AA) for c, kp in L[ad]]
    O_ = I if i == 0 else np.hstack([O_, I])
pan = cv2.dilate(pan, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (37, 37))); O['pan'] = (kon(pan, 1)[0][0] - [OX, OY]) * [1, -1] / S; np.savez(KOK + '/veri/neon.npz', **O); cv2.imwrite(os.environ['TEMP'] + '/claude/s/596193297676/scratchpad/neonyol.jpg', cv2.resize(O_, None, fx=.27, fy=.27, interpolation=cv2.INTER_AREA))
