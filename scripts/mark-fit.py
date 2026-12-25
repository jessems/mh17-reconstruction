from pathlib import Path
import csv, json, hashlib, zipfile, os
import numpy as np
import cv2 as cv

root = Path(os.environ.get('MH17_RESEARCH', 'research'))
out = Path("evidence/mark-fit")
out.mkdir(exist_ok=True)
src = next(
    r for r in csv.DictReader(open("evidence/p10/sources.csv")) if r["view"] == "J008"
)
with zipfile.ZipFile(next((root / "flickr/reserve").glob("2014-07-23*.zip"))) as z:
    raw = z.read(src["file"])
assert hashlib.sha256(raw).hexdigest() == src["original_sha256"]
im = cv.imdecode(np.frombuffer(raw, np.uint8), 1)
crop = im[0:660, 3330:3740]
cv.imwrite(str(out / "J008.png"), crop)
t = json.load(open("evidence/trace/model.json"))
M = np.array(t["camera"]["J008"])
names = list(json.load(open("src/cockpit-damage.json"))["controls"])


def project(n):
    q = (
        M
        @ np.r_[
            np.array(t["basis"]) @ np.array(t["points"][n]) * t["unit"] + t["center"], 1
        ]
    )
    u = q[:2] / q[2]
    return u * (1 + t["k"] * (u @ u)) * t["f"] + [2303.5, 1295.5]


picks = {
    "r1": [69, 114],
    "r2": [115, 60],
    "r3": [160, 16],
    "s1": [200, 173],
    "s2": [240, 114],
    "s3": [278, 62],
    "l1": [186, 346],
    "l2": [208, 469],
    "l3": [228, 593],
    "m1": [143, 399],
    "m2": [174, 514],
}
ids = list(picks)
P = np.array([project(n) - [3330, 0] for n in ids])
Q = np.array(list(picks.values()))
D = Q - P
print("manual minus projected", np.round(D, 2))
print(
    "median",
    np.median(D, axis=0),
    "mean",
    D.mean(0),
    "radial",
    np.median(np.linalg.norm(D, axis=1)),
)


def save(name, header, rows):
    with (out / (name + ".csv")).open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header.split())
        w.writerows(rows)


rows = []
for n in names:
    p = project(n) - [3330, 0]
    if n not in ids:
        rows.append(
            [
                n,
                *p,
                "",
                "",
                "",
                "",
                "",
                "",
                ("off image" if n == "r4" else "unresolved"),
            ]
        )
        continue
    j = ids.index(n)
    loo = np.median(np.delete(D, j, axis=0), axis=0)
    rows.append(
        [
            n,
            *p,
            *Q[j],
            *D[j],
            np.linalg.norm(D[j]),
            np.linalg.norm(D[j] - loo),
            "tentative" if n in ["s3", "l3", "m1", "m2"] else "used",
        ]
    )
save(
    "centres",
    "name predicted_x predicted_y observed_x observed_y dx dy miss leave_out_miss status",
    rows,
)
# Compare with the arc only after computing control-based corrections.
arc = [
    r
    for r in csv.DictReader(open("evidence/lip-top/checks.csv"))
    if r["trace"] == "gradient"
    and r["view"] == "J008"
    and r["test"] == "relief"
    and r["blur"] == "1.3"
    and r["radius"] == "15"
]
xy = np.array([[float(r[a]) for a in ["u", "v"]] for r in arc])
peak = np.array([[float(r[a]) for a in ["peak_x", "peak_y"]] for r in arc])
normal = (peak - xy) / np.array([float(r["signed_shift"]) for r in arc])[:, None]
offset = np.array([3425 - 3330, 160])
A = np.c_[P, np.ones(len(P))]
methods = {
    "original": np.zeros_like(xy),
    "median": np.median(D, 0) + xy * 0,
    "mean": D.mean(0) + xy * 0,
    "affine": np.c_[xy + offset, np.ones(len(xy))]
    @ np.linalg.lstsq(A, D, rcond=None)[0],
    "clearer": np.median(
        D[[i for i, n in enumerate(ids) if n not in ["s3", "l3", "m1", "m2"]]], 0
    )
    + xy * 0,
}
for j, n in enumerate(ids):
    methods["omit_" + n] = np.median(np.delete(D, j, 0), 0) + xy * 0
# Compare constant corrections and an unrestricted 2D affine displacement field.
validation = []
for j, n in enumerate(ids):
    use = np.arange(len(ids)) != j
    for key in ["original", "median", "mean", "affine"]:
        W = np.vstack([np.c_[xy + offset, np.ones(len(xy))], A[j]])
        if key == "original":
            S = W[:, :2] * 0
        elif key == "affine":
            S = W @ np.linalg.lstsq(A[use], D[use], rcond=None)[0]
        else:
            S = W[:, :2] * 0 + getattr(np, key)(D[use], axis=0)
        if key in ["mean", "affine"]:
            methods[key + "_omit_" + n] = S[:-1]
        err = D[j] - S[-1]
        validation.append([n, key, *S[-1], *err, np.linalg.norm(err), *S[4]])
# Fixed intrinsics. Translation gives the change of optical centre in local spacings.
from scipy.optimize import least_squares
arc3 = np.array(json.load(open("evidence/lip-top/model.json"))["gradient"]["xyz"])[24:33]
world = np.vstack([[t["points"][n] for n in ids], arc3])
cam = ((world @ np.array(t["basis"]).T * t["unit"] + t["center"]) @ M[:, :3].T + M[:, 3]) / t["unit"]
def pose(v):
    q = (cam - (v[3:] if len(v) == 6 else 0)) @ cv.Rodrigues(v[:3])[0].T
    assert np.min(q[:,2]) > 0
    h = q[:,:2]/q[:,2:]
    return h*(1+t["k"]*(h*h).sum(1,keepdims=True))*t["f"]+[-1026.5,1295.5]
nominal = np.vstack([P,xy+offset])
assert np.allclose(pose(np.zeros(6)), nominal, atol=1e-6,rtol=0)
poses = []
for typ, npar in [("rotation",3), ("pose",6)]:
    for j, n in enumerate(ids+["all","clearer"]):
        use = np.arange(len(ids)) != j
        if n=="clearer":
            use = np.array([k not in ["s3","l3","m1","m2"] for k in ids])
        fit=least_squares(lambda v:(pose(v)[:len(ids)]-Q)[use].ravel(),np.zeros(npar),x_scale="jac",ftol=1e-12)
        assert fit.success
        v=fit.x
        S=pose(v)-nominal
        tag=typ+("_omit_"+n if j<len(ids) else "" if n=="all" else "_clearer")
        methods[tag]=S[len(ids):]
        poses.append([tag,*v[:3],*(v[3:] if npar==6 else [0]*3),np.rad2deg(np.linalg.norm(v[:3])),np.linalg.norm(v[3:]),np.sqrt(2*fit.cost/use.sum()),*S[-5]])
        if j<len(ids):
            err = D[j] - S[j]
            validation.append([n,typ,*S[j],*err,np.linalg.norm(err),*S[-5]])
save("pose","method rx ry rz cx cy cz angle_deg centre_shift fit_rms middle_dx middle_dy",poses)
print("median range",np.median(np.linalg.norm(cam,axis=1)))
save("holdout", "omitted method dx dy err_x err_y miss middle_dx middle_dy", validation)
rows = []
g = cv.GaussianBlur(
    cv.imread("evidence/p10/J008.png", 0).astype(np.float32), (0, 0), 1.3
)
for key, shift in methods.items():
    y = xy + shift
    steps = np.arange(-17, 17.1, 0.25)
    pixels = np.float32(y[:, None] + normal[:, None] * steps[None, :, None])
    z = cv.remap(g, pixels, None, cv.INTER_LINEAR)
    contrast = z[:, 16:] - z[:, :-16]
    shift2 = steps[8:-8][contrast.argmax(1)]
    if key == "original":
        assert np.allclose(shift2, [float(r["signed_shift"]) for r in arc])
    for i, r in enumerate(arc):
        rows.append(
            [
                key,
                r["index"],
                *shift[i],
                *y[i],
                (peak[i] - y[i]) @ normal[i],
                shift2[i],
                contrast[i, 60],
            ]
        )
    print(
        key,
        np.median(abs(shift2)),
        shift2.min(),
        shift2.max(),
        np.median(contrast[:, 60]),
    )
save(
    "arc",
    "method index dx dy x y old_peak_normal_remaining new_peak_shift predicted_contrast",
    rows,
)
(out / "model.json").write_text(
    json.dumps(
        dict(
            names=ids,
            read=Q.tolist(),
            pred=P.tolist(),
            median=np.median(D, 0).tolist(),
            arc=(xy + offset).tolist(),
            adjusted=(xy + methods["median"] + offset).tolist(),
        ),
        indent=1,
    )
    + "\n"
)
import base64

uri = base64.b64encode((out / "J008.png").read_bytes()).decode()
svg = [
    '<svg xmlns="http://www.w3.org/2000/svg" width="820" height="1380" viewBox="0 0 410 690"><rect width="410" height="690" fill="#102430"/><image width="410" height="660" href="data:image/png;base64,'
    + uri
    + '"/>'
]
for name, observed, expected in zip(ids, Q, P):
    x, y = observed + 0.5
    a, b = expected + 0.5
    svg.append(
        f'<circle cx="{x}" cy="{y}" r="7" fill="none" stroke="#036a57" stroke-width="1.5"/><path d="M{a - 4},{b - 4} l8,8 m0,-8 l-8,8" stroke="#bf3f24" stroke-width="1.6"/><text x="{x + 10}" y="{y + 4}" font-size="12" font-family="sans-serif" font-weight="bold" fill="#002637">{name}</text>'
    )
svg.append(
    '<text x="10" y="680" font-size="11" font-family="sans-serif" fill="white">Ring · reading　 Cross · prediction　 J008 · Jeroen Akkermans</text></svg>'
)
(out / "marks.svg").write_text("".join(svg))
