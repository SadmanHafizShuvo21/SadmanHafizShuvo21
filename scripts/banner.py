"""Write the animated profile banners (pure SVG + CSS)."""
THEMES = {
    "dark": ("#0d1117", "#30363d", "#e6edf3", "#9198a1", "#4cc2ff", "#7d8590"),
    "light": ("#ffffff", "#d1d9e0", "#1f2328", "#59636e", "#0969da", "#6e7781"),
}
ROLES = ["competitive programmer", "Flutter + Firebase developer", "systems and web builder"]
NODES = [(740, 58), (690, 110), (800, 110), (660, 165), (725, 165), (835, 165)]
EDGES = [(0, 1), (0, 2), (1, 3), (1, 4), (2, 5)]
SLOT, CHAR = 4, 12.6  # seconds per role, px per character

for name, (bg, border, fg, mut, acc, faint) in THEMES.items():
    total = SLOT * len(ROLES)
    share = 100 / len(ROLES)
    css, roles = [], []
    for i, text in enumerate(ROLES):
        w = len(text) * CHAR
        css.append(
            f".r{i}{{animation:show {total}s {i*SLOT}s infinite}}"
            f".c{i}{{animation:type{i} {total}s {i*SLOT}s infinite backwards}}"
            f"@keyframes type{i}{{0%{{transform:translateX(0);animation-timing-function:steps({len(text)})}}"
            f"{share*.4:.2f}%,{share*.8:.2f}%{{transform:translateX({w:.0f}px);animation-timing-function:steps({len(text)})}}"
            f"{share:.2f}%,100%{{transform:translateX(0)}}}}")
        roles.append(
            f'<g class="role r{i}"><text x="40" y="142" font-size="21" fill="{acc}" textLength="{w:.0f}">{text}</text>'
            f'<g class="c{i} cover"><rect x="40" y="120" width="380" height="30" fill="{bg}"/>'
            f'<rect class="cursor" x="42" y="123" width="10" height="23" fill="{acc}"/></g></g>')
    css.append(f"@keyframes show{{0%,{share-.01:.2f}%{{opacity:1}}{share:.2f}%,100%{{opacity:0}}}}")
    # binary-search walk: root, left child, its right child
    for step, node in enumerate((0, 1, 4)):
        css.append(f".n{node}{{animation:visit 4s {step*.7}s infinite}}")
    edges = "".join(f'<path class="edge" d="M{NODES[a][0]} {NODES[a][1]}L{NODES[b][0]} {NODES[b][1]}"/>' for a, b in EDGES)
    nodes = "".join(f'<circle class="node n{i}" cx="{x}" cy="{y}" r="15"/>' for i, (x, y) in enumerate(NODES))
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="220" viewBox="0 0 900 220" role="img" aria-label="Sadman Hafiz Shuvo, competitive programmer and software developer">
<style>
text{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}}
.role{{opacity:0}}.r0{{opacity:1}}
.cover{{transform:translateX({len(ROLES[0])*CHAR:.0f}px)}}
.cursor{{animation:blink .9s steps(1) infinite}}@keyframes blink{{50%{{opacity:0}}}}
.edge{{stroke:{border};stroke-width:2;fill:none;stroke-dasharray:6 5;animation:flow 1.2s linear infinite}}@keyframes flow{{to{{stroke-dashoffset:-22}}}}
.node{{fill:{bg};stroke:{acc};stroke-width:3;transform-box:fill-box;transform-origin:center}}
@keyframes visit{{0%,30%,100%{{fill:{bg};transform:scale(1)}}8%,18%{{fill:{acc};transform:scale(1.3)}}}}
{"".join(css)}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<rect x="1" y="1" width="898" height="218" rx="14" fill="{bg}" stroke="{border}" stroke-width="2"/>
<text x="40" y="52" font-size="19" fill="{faint}">// PSTU · CS&amp;IT · Level 4</text>
<text x="40" y="104" font-size="44" font-weight="700" fill="{fg}">Sadman Hafiz Shuvo</text>
{"".join(roles)}
<text x="40" y="184" font-size="19" fill="{mut}">C++23  |  Flutter + Firebase  |  Web</text>
{edges}{nodes}
</svg>'''
    open(f"assets/banner-{name}.svg", "w").write(svg)
