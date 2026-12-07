"""Gera assets/stats.svg com dados da API do GitHub (sem serviços externos)."""
import json, os, urllib.request
from html import escape

USER = os.environ.get("GH_USER", "euwalteraugusto")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
EXCLUDE = {"HTML", "CSS"}  # linguagens de template que distorcem o gráfico
COLORS = ["#38bdf8", "#a78bfa", "#34d399", "#f472b6", "#fbbf24", "#94a3b8"]


def get(url):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    with urllib.request.urlopen(req) as r:
        return json.load(r)


user = get(f"https://api.github.com/users/{USER}")
repos = [r for r in get(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner") if not r["fork"]]
langs = {}
for r in repos:
    for lang, n in get(r["languages_url"]).items():
        if lang not in EXCLUDE:
            langs[lang] = langs.get(lang, 0) + n
total = sum(langs.values()) or 1
top = sorted(langs.items(), key=lambda kv: -kv[1])[:5]
stars = sum(r["stargazers_count"] for r in repos)

bars, legend, x = [], [], 32
for i, (name, n) in enumerate(top):
    w = max(4, round(536 * n / total))
    bars.append(f'<rect x="{x}" y="132" width="{w}" height="10" fill="{COLORS[i]}"/>')
    x += w
    legend.append(
        f'<circle cx="{40 + (i % 3) * 190}" cy="{170 + (i // 3) * 24}" r="5" fill="{COLORS[i]}"/>'
        f'<text x="{52 + (i % 3) * 190}" y="{175 + (i // 3) * 24}" class="s">{escape(name)} {100 * n / total:.0f}%</text>'
    )

stats = [("Repositórios", len(repos)), ("Estrelas", stars), ("Seguidores", user["followers"])]
cards = "".join(
    f'<text x="{32 + i * 190}" y="78" class="n">{v}</text><text x="{32 + i * 190}" y="100" class="s">{escape(k)}</text>'
    for i, (k, v) in enumerate(stats)
)

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="600" height="230" viewBox="0 0 600 230" role="img" aria-label="Estatísticas do GitHub">
<style>.t{{font:600 16px 'Segoe UI',Helvetica,Arial,sans-serif;fill:#e2e8f0}}.n{{font:700 28px 'Segoe UI',Helvetica,Arial,sans-serif;fill:#f8fafc}}.s{{font:13px 'Segoe UI',Helvetica,Arial,sans-serif;fill:#94a3b8}}</style>
<defs><clipPath id="c"><rect x="32" y="132" width="536" height="10" rx="5"/></clipPath></defs>
<rect width="600" height="230" rx="14" fill="#0d1117" stroke="#30363d"/>
<text x="32" y="40" class="t">GitHub em números</text>
{cards}
<g clip-path="url(#c)">{"".join(bars)}</g>
{"".join(legend)}
</svg>'''
os.makedirs("assets", exist_ok=True)
open("assets/stats.svg", "w", encoding="utf-8").write(svg)
print("ok", len(repos), stars, top)
