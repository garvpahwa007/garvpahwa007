"""Generate self-hosted SVG artwork from public GitHub data; standard library only."""
import argparse
import html
import json
import math
import os
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'assets'
USER = 'garvpahwa007'
MINT, CYAN, PURPLE, WHITE, MUTED = '#52f5bf', '#55cfff', '#a78bfa', '#edf6ff', '#8fa7b9'


def api(path, payload=None):
    token = os.environ.get('GITHUB_TOKEN')
    if not token:
        raise RuntimeError('Set GITHUB_TOKEN to read the GitHub GraphQL API.')
    req = urllib.request.Request('https://api.github.com/' + path,
        data=json.dumps(payload).encode() if payload else None,
        headers={'Authorization': 'Bearer ' + token, 'Accept': 'application/vnd.github+json',
                 'User-Agent': 'garvpahwa007-profile', 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=45) as response:
        result = json.load(response)
    if isinstance(result, dict) and result.get('errors'):
        raise RuntimeError(result['errors'])
    return result


def fetch():
    query = '''query($login:String!) { user(login:$login) {
      followers { totalCount }
      contributionsCollection { contributionCalendar {
        totalContributions weeks { contributionDays { date contributionCount } }
      } }
    } }'''
    user = api('graphql', {'query': query, 'variables': {'login': USER}})['data']['user']
    repos, page = [], 1
    while True:
        batch = api(f'users/{USER}/repos?type=owner&per_page=100&page={page}')
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    languages = {}
    for repo in repos:
        if repo['fork'] or repo['name'].lower() == USER.lower():
            continue
        for name, size in api(f"repos/{USER}/{repo['name']}/languages").items():
            languages[name] = languages.get(name, 0) + size
    return {'user': user, 'repos': repos, 'languages': languages}


def text(x, y, value, size=14, color=WHITE, weight=400, mono=False, extra=''):
    family = "'SFMono-Regular',Consolas,monospace" if mono else "-apple-system,BlinkMacSystemFont,'Segoe UI',Arial,sans-serif"
    return f'<text x="{x}" y="{y}" fill="{color}" font-family="{family}" font-size="{size}" font-weight="{weight}" {extra}>{html.escape(str(value))}</text>'


def rect(x, y, w, h, fill, stroke='none', r=12):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}"/>'


def svg(w, h, title, body, description=''):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">
<title id="title">{html.escape(title)}</title><desc id="desc">{html.escape(description or title)}</desc>
<defs>
 <linearGradient id="bg" x2="1" y2="1"><stop stop-color="#0b1925"/><stop offset="1" stop-color="#060e17"/></linearGradient>
 <radialGradient id="aura"><stop stop-color="#163c48" stop-opacity=".7"/><stop offset="1" stop-color="#07111b" stop-opacity="0"/></radialGradient>
</defs>
{rect(1, 1, w-2, h-2, 'url(#bg)', '#203744', 18)}
{body}
</svg>'''


def chip(x, y, label, color=MINT):
    width = len(label) * 7 + 25
    return rect(x, y, width, 28, '#0c202b', '#24414d', 7) + text(x+12, y+19, label, 12, color, 500, True), width


def hero(data):
    u, repos = data['user'], data['repos']
    b = '<path d="M0 42H960M0 294H960" stroke="#1a3948"/>'
    b += '<circle cx="35" cy="23" r="4" fill="#52f5bf"/>'
    b += text(48, 27, 'GP / SYSTEM PROFILE', 11, MINT, 600, True)
    b += text(925, 27, 'BUILD  •  EXPERIMENT  •  LEARN', 10, MUTED, 400, True, 'text-anchor="end"')
    b += text(34, 104, 'GARV PAHWA', 49, WHITE, 700, True)
    b += text(36, 139, 'SOFTWARE  /  ROBOTICS  /  SYSTEMS', 15, CYAN, 600, True)
    b += text(36, 171, 'Computer science student building at the intersection', 15, MUTED)
    b += text(36, 194, 'of code, machines and mechanical design.', 15, MUTED)
    x = 36
    for label, color in [('C', CYAN), ('PYTHON', MINT), ('ROBOTICS', PURPLE), ('CAD', CYAN)]:
        shape, width = chip(x, 221, label, color)
        b += shape
        x += width + 8
    # Decorative circuit-board schematic; intentionally not a drone.
    b += '<g fill="none" stroke="#214653" stroke-width="1"><path d="M630 42v252M690 42v252M750 42v252M810 42v252M870 42v252M930 42v252M600 72h360M600 112h360M600 152h360M600 192h360M600 232h360M600 272h360" opacity=".4"/><circle cx="775" cy="168" r="95"/><circle cx="775" cy="168" r="76" stroke-dasharray="3 8"/><path d="M680 168h-65l-18-18h-27M870 168h42l18-18h30M775 73V55M775 263v25"/></g>'
    b += '<rect x="727" y="120" width="96" height="96" rx="12" fill="#0b2330" stroke="#52f5bf" stroke-width="2"/>'
    b += '<rect x="739" y="132" width="72" height="72" rx="6" fill="#102e3b" stroke="#55cfff"/>'
    b += text(775, 172, '</>', 24, MINT, 700, True, 'text-anchor="middle"')
    b += text(775, 190, 'GP.01', 9, CYAN, 500, True, 'text-anchor="middle"')
    for i in range(4):
        off = 744 + i * 20
        b += f'<path d="M{off} 110v10M{off} 216v10M717 {off-624}h10M823 {off-624}h10" stroke="#55cfff" stroke-width="2"/>'
    values = [(len(repos), 'PUBLIC REPOS', CYAN), (sum(r['stargazers_count'] for r in repos), 'REPO STARS', PURPLE), (u['contributionsCollection']['contributionCalendar']['totalContributions'], 'CONTRIBUTIONS / YEAR', MINT), (u['followers']['totalCount'], 'FOLLOWERS', CYAN)]
    for i, (value, label, color) in enumerate(values):
        x = 34 + i * 238
        if i:
            b += f'<path d="M{x-18} 310V351" stroke="#203744"/>'
        b += text(x, 333, f'{value:,}', 28, color, 650, True)
        b += text(x, 354, label, 10, MUTED, 500, True)
    return svg(960, 375, 'Garv Pahwa — software, robotics and systems', b,
               '; '.join(f'{value} {label.lower()}' for value, label, _ in values))


def city(data):
    calendar = data['user']['contributionsCollection']['contributionCalendar']
    weeks = calendar['weeks'][-26:]
    days = [d for w in weeks for d in w['contributionDays']]
    total = sum(d['contributionCount'] for d in days)
    active = sum(d['contributionCount'] > 0 for d in days)
    peak = max((d['contributionCount'] for d in days), default=0)
    b = text(32, 37, '02 / CONTRIBUTION CITY', 11, MINT, 600, True)
    b += text(32, 75, 'ACTIVITY, BUILT IN 3D', 25, WHITE, 700, True)
    b += text(32, 99, 'A skyline shaped by real GitHub contributions.', 13, MUTED)
    b += '<path d="M32 117H928" stroke="#203744"/>'
    b += text(34, 157, 'LAST 26 WEEKS', 10, CYAN, 600, True)
    b += text(31, 208, f'{total:,}', 49, WHITE, 700, True)
    b += text(34, 230, 'CONTRIBUTIONS', 10, MUTED, 500, True)
    b += '<path d="M34 252H190" stroke="#203744"/>'
    b += text(34, 280, f'{active:02d}  ACTIVE DAYS', 11, MINT, 600, True)
    b += text(34, 304, f'{peak:02d}  PEAK / DAY', 11, CYAN, 600, True)
    b += '<ellipse cx="580" cy="280" rx="310" ry="120" fill="url(#aura)"/>'
    blocks = []
    for w, week in enumerate(weeks):
        for d, day in enumerate(week['contributionDays']):
            x, y = 242 + (w + d) * 19, 340 + (d - w) * 5.2
            count = day['contributionCount']
            height = 0 if not count else 8 + math.sqrt(count / max(peak, 1)) * 98
            blocks.append((y, x, height, count, day['date']))
    for y, x, height, count, date in sorted(blocks):
        b += f'<g><title>{date}: {count} contributions</title>'
        if height:
            b += f'<path d="M{x-18},{y-6.4-height}L{x},{y-height}V{y}L{x-18},{y-6.4}Z" fill="#087c79" stroke="#1b6265" stroke-width=".7"/>'
            b += f'<path d="M{x},{y-height}L{x+18},{y-6.4-height}V{y-6.4}L{x},{y}Z" fill="#159cad" stroke="#1b6265" stroke-width=".7"/>'
            for level in range(18, int(height), 18):
                b += f'<path d="M{x-18},{y-6.4-level}L{x},{y-level}L{x+18},{y-6.4-level}" fill="none" stroke="#a7fff0" opacity=".38" stroke-width=".7"/>'
        fill, stroke = ('#6afad4', '#cbfff1') if count else ('#102c39', '#24505d')
        b += f'<path d="M{x},{y-12.8-height}L{x+18},{y-6.4-height}L{x},{y-height}L{x-18},{y-6.4-height}Z" fill="{fill}" stroke="{stroke}" stroke-width=".8"/></g>'
    b += '<path d="M32 394H928" stroke="#203744"/>'
    b += text(34, 420, '1 TILE = 1 DAY  /  HEIGHT = ACTIVITY', 10, MUTED, 500, True)
    if days:
        b += text(925, 420, f"{days[0]['date']} → {days[-1]['date']}", 10, MINT, 400, True, 'text-anchor="end"')
    return svg(960, 442, "Garv's contribution city", b,
               f'{total} contributions across {active} active days in the last 26 weeks. Busiest day: {peak}. Each building represents real daily GitHub activity.')


def languages(data):
    values = sorted(data['languages'].items(), key=lambda x: x[1], reverse=True)
    total = sum(v for _, v in values)
    b = text(32, 40, 'Language stack', 23, WHITE, 650)
    b += text(32, 65, 'Public source bytes · profile repo excluded', 12, MUTED)
    b += text(925, 40, '03 / STACK.SCAN', 10, MINT, 400, True, 'text-anchor="end"')
    colors = {'C': CYAN, 'C++': PURPLE, 'Python': '#f3ce62', 'Makefile': MINT, 'TypeScript': '#6ea5ff', 'JavaScript': '#f3ce62'}
    if not total:
        b += text(32, 110, 'No language data available yet.', 14, MUTED)
    for i, (name, size) in enumerate(values[:4]):
        y, percent = 100 + i * 34, size / total * 100
        color = colors.get(name, PURPLE)
        b += f'<circle cx="38" cy="{y-4}" r="5" fill="{color}"/>'
        b += text(53, y, name, 14, WHITE, 500)
        b += text(481, y, f'{percent:.1f}%', 12, color, 500, True, 'text-anchor="end"')
        b += rect(184, y-13, 220, 11, '#102c38', r=5)
        b += rect(184, y-13, max(2, 220*percent/100), 11, color, r=5)
    b += '<path d="M524 87V166" stroke="#203744"/>'
    b += text(555, 102, 'BEYOND THE CODE', 10, MINT, 500, True)
    b += text(555, 130, 'Robotics · drones · autonomous systems', 15, WHITE, 500)
    b += text(555, 155, 'CAD, mechanical design & hands-on experiments', 12, MUTED)
    height = max(194, 113 + min(len(values), 4) * 34)
    if len(values) > 4:
        b += text(32, height-13, 'Top 4 languages shown; percentages use all public source bytes.', 10, MUTED)
    return svg(960, height, 'Public repository language breakdown', b,
               ', '.join(f'{name}: {size/total*100:.1f}%' for name, size in values) if total else 'No public source language data yet.')


PROJECTS = [
    ('c-programs', 'C-Programs', 'Terminal games, calculators, and the', 'fundamentals behind working programs.', 'C', CYAN, '01'),
    ('selected-programs', 'Selected-programs', 'A curated collection of C programs:', 'banking, games, and everyday logic.', 'C / PRACTICE', MINT, '02'),
    ('autocad', 'AutoCAD', 'A mecanum wheel model and engineering', 'references for things that move.', 'CAD / HARDWARE', PURPLE, '03'),
    ('progress-meter', 'Progress-Meter', 'A collaborative progress-tracking project', 'built for SIH 2026.', 'COLLABORATION', CYAN, '04'),
]


def project_card(project):
    slug, name, line1, line2, tag, color, number = project
    width = 470
    b = text(22, 30, f'PROJECT / {number}', 10, color, 500, True)
    b += text(width-28, 32, '↗', 23, color, 500, extra='text-anchor="end"')
    b += text(22, 64, name, 24, WHITE, 650)
    b += text(22, 93, line1, 13, MUTED)
    b += text(22, 113, line2, 13, MUTED)
    shape, _ = chip(22, 134, tag, color)
    b += shape
    b += text(width-29, 154, 'VIEW REPOSITORY', 9, MUTED, 400, True, 'text-anchor="end"')
    return svg(width, 180, name, b, f'{line1} {line2}')


def render(data):
    OUT.mkdir(exist_ok=True)
    files = {'header.svg': hero(data), 'contribution-city.svg': city(data), 'languages.svg': languages(data)}
    files.update({f'project-{p[0]}.svg': project_card(p) for p in PROJECTS})
    for name, value in files.items():
        (OUT / name).write_text(value + '\n', encoding='utf-8')
    print(f'Generated {len(files)} profile assets from GitHub data.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--snapshot', type=Path, help='Render from a local JSON snapshot without network access')
    args = parser.parse_args()
    data = json.loads(args.snapshot.read_text()) if args.snapshot else fetch()
    render(data)
