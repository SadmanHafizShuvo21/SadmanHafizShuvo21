"""Draw the last year of commits in public repos as 3D SVGs and a rotatable STL."""
import datetime as dt, glob, json, math, os, subprocess, sys, tempfile, urllib.request

USER = "SadmanHafizShuvo21"
AUTHOR = "ug2102021@cse.pstu."  # matches the commit author e-mail


def git(*args):
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout


def clone_all(into):
    headers = {"Accept": "application/vnd.github+json"}
    if os.getenv("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    url = f"https://api.github.com/users/{USER}/repos?type=owner&per_page=100"
    repos = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=headers)))
    for r in repos:
        if not r["fork"] and not r["private"] and r["size"]:
            git("clone", "-q", "--bare", "--filter=blob:none", r["clone_url"], f"{into}/{r['name']}.git")


def collect(root):
    today = dt.datetime.now(dt.timezone(dt.timedelta(hours=6))).date()
    start = today - dt.timedelta(days=(today.weekday() + 1) % 7 + 52 * 7)  # a Sunday
    days = {}
    for repo in glob.glob(f"{root}/*.git"):
        for line in git("-C", repo, "log", "--format=%ae %ad", "--date=short").splitlines():
            mail, date = line.rsplit(" ", 1)
            d = dt.date.fromisoformat(date)
            if mail.startswith(AUTHOR) and start <= d <= today:
                days[d] = days.get(d, 0) + 1
    return start, today, days


def height(n, peak):
    return 0 if not n else 8 + 92 * math.sqrt(n / peak)


def shade(colour, f):
    return "#" + "".join(f"{int(int(colour[i:i+2], 16) * f):02x}" for i in (1, 3, 5))


def svg(start, today, days, theme):
    bg, fg, mut, border, ramp = {
        "dark": ("#0d1117", "#e6edf3", "#9198a1", "#30363d", ["#161b22", "#0c4a6e", "#0369a1", "#0ea5e9", "#7dd3fc"]),
        "light": ("#ffffff", "#1f2328", "#59636e", "#d1d9e0", ["#ebedf0", "#bae0ff", "#69b7ff", "#1f8fff", "#0a5cc2"]),
    }[theme]
    peak = max(days.values(), default=1)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 500" width="900" height="500" role="img" aria-label="3D graph of commits">',
           f'<rect x="1" y="1" width="898" height="498" rx="14" fill="{bg}" stroke="{border}" stroke-width="2"/>',
           "<style>.b{transform-box:fill-box;transform-origin:bottom;animation:rise .8s backwards cubic-bezier(.2,1.4,.4,1),wave 7s infinite}"
           "@keyframes rise{from{transform:scaleY(0);opacity:0}}@keyframes wave{0%,12%,100%{translate:0 0;filter:none}6%{translate:0 -7px;filter:brightness(1.6)}}"
           "@media (prefers-reduced-motion:reduce){.b{animation:none}}</style>"]
    cells = [(w, d) for w in range(53) for d in range(7) if start + dt.timedelta(w * 7 + d) <= today]
    for w, d in sorted(cells, key=lambda c: (c[0] + c[1], c[0])):  # back to front
        n = days.get(start + dt.timedelta(w * 7 + d), 0)
        x, y = 110 + (w - d) * 13, 120 + (w + d) * 5.6
        h = max(height(n, peak), 2)
        c = ramp[0 if not n else min(4, 1 + int(3.999 * math.sqrt(n / peak)))]
        top = y - h
        out.append(f'<g class="b" style="animation-delay:{(w + d) * .025:.2f}s,{2.5 + w * .07:.2f}s">'
                   f'<path fill="{shade(c, .6)}" d="M{x-12} {top:.1f}L{x} {top+5.2:.1f}V{y+5.2:.1f}L{x-12} {y:.1f}Z"/>'
                   f'<path fill="{shade(c, .8)}" d="M{x} {top+5.2:.1f}L{x+12} {top:.1f}V{y:.1f}L{x} {y+5.2:.1f}Z"/>'
                   f'<path fill="{c}" d="M{x} {top-5.2:.1f}L{x+12} {top:.1f}L{x} {top+5.2:.1f}L{x-12} {top:.1f}Z"/></g>')
    total, active = sum(days.values()), len(days)
    font = 'font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace"'
    out.append(f'<g {font}><text x="860" y="60" text-anchor="end" font-size="44" font-weight="700" fill="{fg}">{total:,}</text>'
               f'<text x="860" y="88" text-anchor="end" font-size="17" fill="{mut}">commits in the last year</text>'
               f'<text x="40" y="432" font-size="17" fill="{fg}">{active} active days · best day {peak if days else 0}</text>'
               f'<text x="40" y="462" font-size="15" fill="{mut}">public repos · {start:%b %Y} to {today:%b %Y}</text></g></svg>')
    return "".join(out)


def stl(start, today, days):
    peak = max(days.values(), default=1)
    tris = ["solid commits"]

    def box(x0, y0, z0, x1, y1, z1):
        v = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
        for a, b, c, d in ((0,2,3,1), (4,5,7,6), (0,1,5,4), (2,6,7,3), (0,4,6,2), (1,3,7,5)):
            for t in ((a, b, c), (a, c, d)):
                tris.append("facet normal 0 0 0\nouter loop\n" + "".join("vertex %g %g %g\n" % v[i] for i in t) + "endloop\nendfacet")

    box(-4, -4, -6, 53 * 10 + 2, 7 * 10 + 2, 0)
    for day, n in sorted(days.items()):
        w, d = divmod((day - start).days, 7)
        box(w * 10, (6 - d) * 10, 0, w * 10 + 8, (6 - d) * 10 + 8, round(height(n, peak), 1))
    return "\n".join(tris + ["endsolid commits"]) + "\n"


def main():
    with tempfile.TemporaryDirectory() as tmp:
        root = sys.argv[1] if len(sys.argv) > 1 else tmp
        if root == tmp:
            clone_all(tmp)
        data = collect(root)
    if not data[2]:
        sys.exit("No commits found; keeping the old files.")
    os.makedirs("assets", exist_ok=True)
    for theme in ("dark", "light"):
        open(f"assets/commits-3d-{theme}.svg", "w").write(svg(*data, theme))
    open("assets/commits-3d.stl", "w").write(stl(*data))
    print(sum(data[2].values()), "commits on", len(data[2]), "days")


if __name__ == "__main__":
    main()
