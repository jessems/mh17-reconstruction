"""P10 attachment study. Local image geometry in the original July frame."""

import csv, json
from pathlib import Path
from five import np, cv, project, ims, xyz, t, m, eye

out = Path("evidence/continuity")
out.mkdir(exist_ok=True)


def load(k):
    return json.loads(Path("evidence/five/" + k + ".json").read_text())


def save(name, cols, rows):
    with (out / (name + ".csv")).open("w") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(cols.split())
        for r in rows:
            assert len(r) == len(cols.split())
            writer.writerow(r)


model = load("viewer")
Z = np.array(load("joint")["0"][0])
rays = np.array(model["rays"]["0"])[24:39]
E = rays[:, 0] + Z[:, None] * (rays[:, 1] - rays[:, 0])
off = np.array(model["offsets"]["affine"])


def cam(n, P):
    return project(n, P) + (off if n == "J008" else 0)


def norm(P):
    v = np.gradient(P, axis=0)[:, ::-1] * [1, -1]
    return v / np.linalg.norm(v, axis=1, keepdims=True)


def point_from_uv(uv, z):
    v = (uv + np.array(m["bounds"]["J007"][:2]) - [2303.5, 1295.5]) / t["f"]
    q = v.copy()
    for _ in range(8):
        q = v / (1 + t["k"] * (q * q).sum(-1, keepdims=True))
    A = np.array(t["camera"]["J007"])[:, :3] @ np.array(t["basis"])
    ray = (
        np.concatenate([q, np.ones(q.shape[:-1] + (1,))], axis=-1) @ np.linalg.inv(A).T
    )
    return eye + ray * ((np.array(z)[..., None] - eye[2]) / ray[..., 2:])


UV = cam("J007", E)
N = norm(UV)
surface = np.array(load("arc")["affine"][4])[24:39]


def crossings(P=E, flat=surface):
    uv = project("J007", P)
    normals = norm(uv)
    rows = []
    for n in ims:
        trace = cam(n, P)
        normal = norm(trace)
        s = np.arange(0, 100.1, 0.1)
        U = uv[:, None] + normals[:, None] * s[None, :, None]
        Q = point_from_uv(U, flat[:, None])
        a = ((cam(n, Q) - trace[:, None]) * normal[:, None]).sum(-1)
        for i in range(len(P)):
            j = np.argmax(a[i] >= 0)
            rows.append(
                [
                    n,
                    24 + i,
                    *trace[i],
                    *normal[i],
                    a[i, 0],
                    a[i, 100],
                    a[i, 200],
                    a[i, 400],
                    s[j] if a[i, -1] > 0 else None,
                ]
            )
    return rows


def read(n, Q):
    shape = Q.shape[:-1]
    return cv.remap(
        ims[n], cam(n, Q).reshape(-1, Q.shape[-2], 2).astype("f"), None, cv.INTER_LINEAR
    ).reshape(shape)


def strips():
    rows = []
    for mode in ["local", "edge"]:
        for d in np.arange(0, 61, 1):
            P = point_from_uv(UV + N * d, surface if mode == "local" else Z)
            y = np.stack([read(n, P) for n in ims])
            for i, pt in enumerate(P):
                rows.append([mode, 24 + i, d, *pt, *y[:, i]])
    save("strips", "model station step x y z " + " ".join(ims), rows)


def match():
    # Fronto-parallel small windows referenced to J007. Filter projections
    # to the exterior half-plane of each local edge before accepting matches.
    anchors = ["J007", "J012", "J015", "J014"]
    z = np.arange(-5, 36) * 0.01
    rows = []
    for r in [4, 7, 10]:
        patch = np.mgrid[-r : r + 1 : 2, -r : r + 1 : 2].reshape(2, -1).T
        for i in range(15):
            d = np.arange(r + 4, 67, 3)
            U = UV[i] + N[i] * d[:, None]
            Q = point_from_uv(U[None, :, None, :] + patch, z[:, None, None])
            scores = []
            safes = []
            for n in anchors:
                A = cam(n, E)
                q = cam(n, Q)
                safes.append((((q - A[i]) * norm(A)[i]).sum(-1)).min(-1))
                y = read(n, Q)
                y -= y.mean(-1, keepdims=True)
                y /= np.sqrt((y * y).mean(-1, keepdims=True) + 4)
                if n == "J007":
                    master = y
                else:
                    scores.append((master * y).mean(-1))
            metrics = np.stack(scores)
            safe = np.min(safes, axis=0)
            score = metrics.mean(0)
            for j, step in enumerate(d):
                k = score[:, j].argmax()
                rival = score[abs(z - z[k]) > 0.05 + 1e-8, j].max()
                good = (
                    0 < k < len(z) - 1
                    and safe[k, j] > 2
                    and score[k, j] > 0.55
                    and score[k, j] - rival > 0.06
                    and np.min(metrics[:, k, j]) > 0.2
                )
                rows.append(
                    [
                        r,
                        24 + i,
                        step,
                        *U[j],
                        z[k],
                        safe[k, j],
                        *metrics[:, k, j],
                        score[k, j],
                        rival,
                        int(good),
                    ]
                )
    save(
        "patches",
        "radius station step u v z clearance J012 J015 J014 score rival pass",
        rows,
    )


def slopes():
    # Cross-sectional models trained on the outer band, with a gap before the test region.
    rows = list(csv.DictReader(open(out / "patches.csv")))
    result = []
    curves = []
    for i in range(15):
        good = [
            r
            for r in rows
            if int(r["station"]) == i + 24
            and r["pass"] == "1"
            and 38 <= float(r["step"]) <= 64
            and r["radius"] == "7"
        ]
        if len(good) < 3:
            continue
        x, y = np.array([[float(r["step"]), float(r["z"])] for r in good]).T
        if np.ptp(x) < 9:
            continue
        coef = np.polyfit(x, y, 1)
        z0 = np.median(y)
        for lo in [6, 10, 14]:
            # Distances measured along the local normal to the J007 traced contour.
            d, b = np.mgrid[lo:29, -6:7]
            d = d.ravel()
            b = b.ravel()
            u = UV[i] + d[:, None] * N[i] + b[:, None] * (N[i, ::-1] * [1, -1])
            for stop in [28, 36, 44]:
                height = np.polyval(coef, stop)
                profiles = {
                    "flat": d * 0 + z0,
                    "extension": np.polyval(coef, d),
                    "ramp": Z[i] + (height - Z[i]) * d / stop,
                }
                v = {}
                use = np.ones(len(u), bool)
                for key, z in profiles.items():
                    P = point_from_uv(u, z)
                    for n in ("J007", "J012", "J015", "J014"):
                        pos = cam(n, P)
                        trace = cam(n, E)
                        safe = ((pos - trace[i]) * norm(trace)[i]).sum(-1)
                        use &= safe >= 3
                        v[key, n] = read(n, P)
                if use.sum() < 26:
                    continue

                def correlate(a, b):
                    g = a[use] - a[use].mean()
                    h = b[use] - b[use].mean()
                    return np.mean(g * h) / np.sqrt(
                        (4 + np.mean(g * g)) * (4 + np.mean(h * h))
                    )

                for n in ("J012", "J015", "J014"):
                    scores = [correlate(v[k, "J007"], v[k, n]) for k in profiles]
                    result.append(
                        [
                            24 + i,
                            lo,
                            stop,
                            n,
                            *scores,
                            use.sum(),
                            np.std(v["flat", "J007"][use]),
                            min(d[use]),
                            np.median(d[use]),
                            z0,
                            coef[1],
                            height,
                            Z[i],
                        ]
                    )
    save(
        "models",
        "station start end view flat extension ramp count std earliest middle median_sheet intercept transition arc",
        result,
    )


def free():
    # Fit slopes only from pixels away from the rim. Hold out each view in turn.
    rows = []
    curves = []
    for i in range(15):
        for lo, hi, w in [(12, 30, 6), (10, 26, 5), (16, 32, 7)]:
            d, b = np.mgrid[lo : hi + 1, -w : w + 1]
            d = d.ravel()
            b = b.ravel()
            U = UV[i] + N[i] * d[:, None] + b[:, None] * (N[i, ::-1] * [1, -1])
            anchor, outer = np.mgrid[0:37, 0:25].reshape(2, -1) * 0.01
            depths = anchor[:, None] * (1 - d / 32) + outer[:, None] * (d / 32)
            P = point_from_uv(U, depths)
            views = ["J012", "J015", "J014"]
            A = cam("J007", E)

            def normalized(x):
                x = x - x.mean(-1, keepdims=True)
                return x / np.sqrt(4 + (x * x).mean(-1, keepdims=True))

            master = normalized(
                cv.remap(ims["J007"], U[None].astype("f"), None, cv.INTER_LINEAR)
            )
            scores = []
            clear = []
            for n in views:
                trace = cam(n, E)
                q = cam(n, P)
                sep = ((q - trace[i]) * norm(trace)[i]).sum(-1)
                clear.append(sep.min(-1))
                photo = cv.remap(ims[n], q.astype("f"), None, cv.INTER_LINEAR)
                scores.append((master * normalized(photo)).mean(-1))
            scores = np.array(scores)
            ok = np.min(clear, axis=0) >= 3
            for j, n in enumerate(views + ["all"]):
                tr = (
                    scores.mean(0)
                    if n == "all"
                    else np.delete(scores, j, axis=0).mean(0)
                )
                tr = np.where(ok, tr, -np.inf)
                test = tr if n == "all" else scores[j]
                if not ok.any():
                    continue
                for f, valid in [
                    ("free", ok),
                    ("rim", abs(anchor - Z[i]) < 0.0051),
                    ("flat", anchor == outer),
                    ("below", anchor <= Z[i] - 0.06),
                    ("above", anchor >= Z[i] + 0.06),
                ]:
                    sel = ok & valid
                    if not sel.any():
                        continue
                    k = np.where(sel, tr, -np.inf).argmax()
                    alt = sel & (tr >= tr[k] - 0.04)
                    rows.append(
                        [
                            24 + i,
                            lo,
                            hi,
                            w,
                            n,
                            f,
                            anchor[k],
                            outer[k],
                            Z[i],
                            anchor[k] - Z[i],
                            tr[k],
                            test[k],
                            anchor[alt].min(),
                            anchor[alt].max(),
                            np.min(clear, axis=0)[k],
                        ]
                    )
                if n == "all" and lo == 12:
                    for g in np.unique(anchor):
                        a = ok & (anchor == g)
                        if not a.any():
                            continue
                        k = np.where(a, tr, -np.inf).argmax()
                        curves.append([24 + i, g, outer[k], tr[k]])
    save(
        "free",
        "station start end width held model intercept outer arc difference train test low high clearance",
        rows,
    )
    save("curves", "station intercept outer score", curves)


def oblique():
    # Visibility diagnostic only. No oblique texture enters the free slope fit.
    data = []
    rs = []
    points = {}
    A = cam("J008", E)
    normals = norm(A)
    shifts = model["offsets"]
    for r in csv.DictReader(open(out / "free.csv")):
        if r["held"] != "all" or r["start"] != "12":
            continue
        i = int(r["station"]) - 24
        z0, z1 = [float(r[k]) for k in ["intercept", "outer"]]
        d, b = np.mgrid[12:31, -6:7]
        u = UV[i] + d[..., None] * N[i] + b[..., None] * (N[i, ::-1] * [1, -1])
        z = z0 + (z1 - z0) * d / 32
        P = point_from_uv(u, z)
        src = cv.remap(ims["J007"], u.astype("f"), None, cv.INTER_LINEAR)
        for tag in ["affine", "marks", "previous", "far", "near", "all", "nominal"]:
            pred = project("J008", P) + shifts[tag]
            values = cv.remap(ims["J008"], pred.astype("f"), None, cv.INTER_LINEAR)
            sep = ((pred - A[i]) * normals[i]).sum(-1)
            extent = np.diff(pred[:, 6], axis=0) @ normals[i]
            light = src >= 140
            dark = values <= 90
            data.append(
                [
                    24 + i,
                    r["model"],
                    tag,
                    np.median(sep),
                    np.median(values),
                    light.sum(),
                    (light & dark).sum(),
                    np.mean(light & dark),
                    extent.sum(),
                    np.median(extent),
                ]
            )
            if tag == "affine":
                for j in range(len(d)):
                    rs.append(
                        [
                            24 + i,
                            r["model"],
                            d[j, 6],
                            *u[j, 6],
                            *P[j, 6],
                            *pred[j, 6],
                            sep[j, 6],
                            src[j, 6],
                            values[j, 6],
                        ]
                    )
                points.setdefault(str(i + 24), {})[r["model"]] = [
                    z0,
                    z1,
                    float(r["train"]),
                ]
    save(
        "oblique",
        "station model alignment clearance gray light conflict fraction width slope",
        data,
    )
    save("samples", "station model step u7 v7 x y z u8 v8 clearance gray7 gray8", rs)
    # Geometry for display. Only slope estimates at distances 12-30 px
    # use the measured strip. All other endpoints are extrapolations.
    display = dict(stations={}, offset=off.tolist())
    for i in range(15):
        item = dict(
            edge=E[i].tolist(),
            normal=N[i].tolist(),
            models=points[str(i + 24)],
            profiles={},
        )
        for name, (a, b, score) in item["models"].items():
            d = np.array([0, 12, 30, 32])
            P = point_from_uv(UV[i] + N[i] * d[:, None], a + (b - a) * d / 32)
            item["profiles"][name] = P.tolist()
        display["stations"][str(i + 24)] = item
    (out / "model.json").write_text(json.dumps(display, separators=(",", ":")) + "\n")


def orientation():
    rows = []
    display = json.loads((out / "model.json").read_text())
    T = N[:, ::-1] * [-1, 1]

    def det(a, b):
        return a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]

    for name in ["flat", "free", "rim", "below", "above"]:
        pars = np.array(
            [display["stations"][str(i)]["models"][name] for i in range(24, 39)]
        )
        for d in [12, 21, 30]:
            z = pars[:, 0] + (pars[:, 1] - pars[:, 0]) * d / 32
            U = UV + N * d
            C = point_from_uv(U, z)
            # Normal and tangent directions at each station. The tangent can
            # follow the arc depth, the adjacent profiles, or be constant in z.
            h = 0.05
            Q = point_from_uv(U + h * N, z + h * (pars[:, 1] - pars[:, 0]) / 32)
            g = np.linalg.norm(np.gradient(U, axis=0), axis=1)
            for typ, sl in [
                ("constant", np.zeros(15)),
                (
                    "rim",
                    np.gradient(Z) / np.linalg.norm(np.gradient(UV, axis=0), axis=1),
                ),
                ("neighbors", np.gradient(z) / g),
            ]:
                L = point_from_uv(U + h * T, z + h * sl)
                for n in ims:
                    a = (cam(n, Q) - cam(n, C)) / h
                    b = (cam(n, L) - cam(n, C)) / h
                    width = det(a, b) / np.linalg.norm(b, axis=1) * 18
                    for i in range(15):
                        rows.append([i + 24, name, d, typ, n, width[i], det(a, b)[i]])
                        if n == "J008" and d == 21:
                            display["stations"][str(i + 24)].setdefault(
                                "widths", {}
                            ).setdefault(name, {})[typ] = width[i]
    save("orientation", "station model step tangent view width determinant", rows)
    (out / "model.json").write_text(json.dumps(display, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    save(
        "crossings",
        "view station u v nx ny at0 at10 at20 at40 first_exterior",
        crossings(),
    )
    strips()
    match()
    slopes()
    free()
    oblique()
    orientation()
