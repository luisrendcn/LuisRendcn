"""Create small profile SVG cards from GitHub's public account data."""

from collections import Counter
from html import escape
import json
import os
from pathlib import Path
from urllib.request import Request, urlopen


USER = "luisrendcn"
OUT = Path("dist")
BG = "#100D18"
PANEL = "#171222"
LINE = "#3E3154"
TEXT = "#F0EAF8"
MUTED = "#B1A5C2"
GREEN = "#8EFF89"
PURPLE = "#9B78CF"
PALETTE = ["#8EFF89", "#B88BEA", "#69DDB1", "#9A85FF", "#B7E889", "#E5A4DB", "#75C9D4"]
TOKEN = os.environ.get("GITHUB_TOKEN", "")


def get_json(url):
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "profile-cards-generator",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    request = Request(url, headers=headers)
    with urlopen(request, timeout=25) as response:
        return json.load(response)


def svg_start(width, height, title, description):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">'
        f'<title id="title">{escape(title)}</title><desc id="desc">{escape(description)}</desc>'
        f'<rect width="100%" height="100%" rx="18" fill="{BG}"/>'
        f'<rect x="1" y="1" width="{width-2}" height="{height-2}" rx="17" fill="none" stroke="{LINE}"/>'
        '<style>text{font-family:ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif}</style>'
    )


def make_stats(user, repos):
    stars = sum(repo.get("stargazers_count", 0) for repo in repos)
    forks = sum(repo.get("forks_count", 0) for repo in repos)
    followers = user.get("followers", 0)
    metrics = [
        ("REPOS PÚBLICOS", f"{len(repos)}", GREEN),
        ("ESTRELLAS", f"{stars}", PURPLE),
        ("SEGUIDORES", f"{followers}", "#69DDB1"),
        ("FORKS", f"{forks}", "#B7E889"),
    ]
    parts = [svg_start(800, 190, "Actividad pública en GitHub", "Repositorios, estrellas, seguidores y forks públicos.")]
    parts.append(f'<text x="28" y="38" fill="{MUTED}" font-size="12" letter-spacing="2">ACTIVIDAD EN GITHUB</text>')
    for index, (label, value, color) in enumerate(metrics):
        x = 22 + index * 194
        parts.append(f'<rect x="{x}" y="57" width="178" height="108" rx="13" fill="{PANEL}" stroke="{LINE}"/>')
        parts.append(f'<rect x="{x+16}" y="74" width="4" height="44" rx="2" fill="{color}"/>')
        parts.append(f'<text x="{x+31}" y="91" fill="{MUTED}" font-size="10" letter-spacing="1">{label}</text>')
        parts.append(f'<text x="{x+31}" y="135" fill="{TEXT}" font-size="31" font-weight="700">{value}</text>')
    parts.append(f'<text x="28" y="180" fill="{MUTED}" font-size="10">Datos de repositorios públicos · actualización automática</text></svg>')
    return "".join(parts)


def make_languages(language_counts):
    total = sum(language_counts.values()) or 1
    top = language_counts.most_common(6)
    if not top:
        top = [("Sin datos", 1)]
    parts = [svg_start(800, 250, "Lenguajes más usados", "Distribución de lenguajes en repositorios públicos propios.")]
    parts.append(f'<text x="28" y="38" fill="{MUTED}" font-size="12" letter-spacing="2">LENGUAJES EN MIS REPOSITORIOS</text>')
    y = 69
    for index, (name, amount) in enumerate(top):
        percent = amount / total * 100
        color = PALETTE[index % len(PALETTE)]
        parts.append(f'<text x="29" y="{y+13}" fill="{TEXT}" font-size="13" font-weight="600">{escape(name)}</text>')
        parts.append(f'<rect x="170" y="{y}" width="470" height="14" rx="7" fill="{PANEL}"/>')
        parts.append(f'<rect x="170" y="{y}" width="{max(4, 470*percent/100):.1f}" height="14" rx="7" fill="{color}"/>')
        parts.append(f'<text x="755" y="{y+12}" fill="{MUTED}" font-size="12" text-anchor="end">{percent:.1f}%</text>')
        y += 27
    parts.append(f'<text x="28" y="235" fill="{MUTED}" font-size="10">Distribución por tamaño de código · repositorios públicos propios</text></svg>')
    return "".join(parts)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    user = get_json(f"https://api.github.com/users/{USER}")
    repos = get_json(f"https://api.github.com/users/{USER}/repos?type=owner&per_page=100&sort=updated")
    repos = [repo for repo in repos if not repo.get("fork") and not repo.get("private")]

    languages = Counter()
    for repo in repos:
        if repo.get("languages_url"):
            languages.update(get_json(repo["languages_url"]))

    (OUT / "profile-stats.svg").write_text(make_stats(user, repos), encoding="utf-8")
    (OUT / "top-languages.svg").write_text(make_languages(languages), encoding="utf-8")


if __name__ == "__main__":
    main()
