"""Generate self-hosted SVG artwork from public GitHub data; standard library only."""
import argparse
import datetime
import html
import json
import math
import os
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'assets'
USER = 'garvpahwa007'
MINT, CYAN, PURPLE, WHITE, MUTED = '#70f5d7', '#70c9ff', '#e979c3', '#f0f4ff', '#9baeca'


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
      contributionsCollection {
        totalCommitContributions totalIssueContributions
        totalPullRequestContributions totalPullRequestReviewContributions
        contributionCalendar {
          totalContributions weeks { contributionDays { date contributionCount contributionLevel } }
        }
      }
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
 <linearGradient id="bg" x2="1" y2="1"><stop stop-color="#111629"/><stop offset="1" stop-color="#090d1c"/></linearGradient>
 <radialGradient id="aura"><stop stop-color="#294e66" stop-opacity=".7"/><stop offset="1" stop-color="#090d1c" stop-opacity="0"/></radialGradient>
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
    b += text(925, 37, 'SECTOR 26  //  DATA VISUALIZATION', 10, PURPLE, 500, True, 'text-anchor="end"')
    b += text(32, 75, 'ACTIVITY, BUILT IN 3D', 25, WHITE, 700, True)
    b += text(32, 99, 'A skyline shaped by real GitHub contributions.', 13, MUTED)
    b += '<path d="M32 117H928" stroke="#203744"/>'
    b += text(34, 157, 'LAST 26 WEEKS', 10, CYAN, 600, True)
    b += text(31, 208, f'{total:,}', 49, WHITE, 700, True)
    b += text(34, 230, 'CONTRIBUTIONS', 10, MUTED, 500, True)
    b += '<path d="M34 252H190" stroke="#203744"/>'
    b += text(34, 280, f'{active:02d}  ACTIVE DAYS', 11, MINT, 600, True)
    b += text(34, 304, f'{peak:02d}  PEAK / DAY', 11, CYAN, 600, True)
    b += '<ellipse cx="580" cy="280" rx="310" ry="145" fill="url(#aura)"/>'
    # A sparse star field gives the real contribution grid a night-city setting.
    for i in range(36):
        sx, sy = 240 + (i * 127 % 671), 135 + (i * 83 % 165)
        r = 1.8 if i % 7 == 0 else .9
        b += f'<circle cx="{sx}" cy="{sy}" r="{r}" fill="{CYAN if i % 3 else PURPLE}" opacity=".5"><animate attributeName="opacity" values=".2;.8;.2" dur="{2 + i % 4}s" repeatCount="indefinite"/></circle>'
    b += '<circle cx="861" cy="168" r="28" fill="none" stroke="#755483" stroke-width="1" opacity=".55"/>'
    b += '<circle cx="861" cy="168" r="22" fill="#c16bb0" opacity=".10"/>'
    b += '<circle cx="861" cy="168" r="35" fill="none" stroke="#79dbef" stroke-width="1" stroke-dasharray="14 30" opacity=".6"><animateTransform attributeName="transform" type="rotate" from="0 861 168" to="360 861 168" dur="14s" repeatCount="indefinite"/></circle>'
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
            b += f'<path d="M{x-18},{y-6.4-height}L{x},{y-height}V{y}L{x-18},{y-6.4}Z" fill="#294578" stroke="#406b99" stroke-width=".7"/>'
            b += f'<path d="M{x},{y-height}L{x+18},{y-6.4-height}V{y-6.4}L{x},{y}Z" fill="#9b54a4" stroke="#774a8f" stroke-width=".7"/>'
            for level in range(18, int(height), 18):
                b += f'<path d="M{x-18},{y-6.4-level}L{x},{y-level}L{x+18},{y-6.4-level}" fill="none" stroke="#ffb6e7" opacity=".38" stroke-width=".7"/>'
        fill, stroke = ('#76f5dc', '#dcfff8') if count else ('#17253c', '#33445f')
        b += f'<path d="M{x},{y-12.8-height}L{x+18},{y-6.4-height}L{x},{y-height}L{x-18},{y-6.4-height}Z" fill="{fill}" stroke="{stroke}" stroke-width=".8"/></g>'
    b += '<path d="M32 394H928" stroke="#203744"/>'
    b += text(34, 420, '1 TILE = 1 DAY  /  HEIGHT = ACTIVITY', 10, MUTED, 500, True)
    if days:
        b += text(925, 420, f"{days[0]['date']} → {days[-1]['date']}", 10, MINT, 400, True, 'text-anchor="end"')
    return svg(960, 442, "Garv's contribution city", b,
               f'{total} contributions across {active} active days in the last 26 weeks. Busiest day: {peak}. Each building represents real daily GitHub activity.')


def heatmap(data):
    # Reference-style GitHub contribution grid. Dates decide rows, not response order.
    calendar = data['user']['contributionsCollection']['contributionCalendar']
    all_weeks = calendar['weeks']
    shown_weeks = all_weeks[-53:]
    days = sorted((d for week in all_weeks for d in week['contributionDays']), key=lambda d: d['date'])
    by_date = {d['date']: d['contributionCount'] for d in days}
    longest = run = 0
    previous = None
    for day in days:
        date = datetime.date.fromisoformat(day['date'])
        if day['contributionCount']:
            run = run + 1 if previous and (date - previous).days == 1 else 1
            longest = max(longest, run)
            previous = date
        else:
            run, previous = 0, None
    today = datetime.datetime.now(datetime.timezone.utc).date()
    cursor = today if by_date.get(today.isoformat(), 0) else today - datetime.timedelta(days=1)
    current = 0
    while by_date.get(cursor.isoformat(), 0):
        current += 1
        cursor -= datetime.timedelta(days=1)
    best = max((d['contributionCount'] for d in days), default=0)
    colors = ['#161b22', '#0e4429', '#006d32', '#26a641', '#39d353']
    levels = {'NONE': 0, 'FIRST_QUARTILE': 1, 'SECOND_QUARTILE': 2,
              'THIRD_QUARTILE': 3, 'FOURTH_QUARTILE': 4}
    width = 38 + len(shown_weeks) * 15 - 3 + 20
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="176" viewBox="0 0 {width} 176" role="img" aria-labelledby="t d">',
           '<title id="t">GitHub contribution heatmap</title>',
           '<desc id="d">Real GitHub contribution activity over the last year.</desc>',
           f'<rect width="{width}" height="176" fill="#010409"/>']
    for label, row in [('Mon',1), ('Wed',3), ('Fri',5)]:
        out.append(text(30, 26 + row*15 + 9.5, label, 10, '#8b949e', 400, True, 'text-anchor="end"'))
    last_month = None
    last_label = -9
    for i, week in enumerate(shown_weeks):
        wd = week['contributionDays']
        if not wd:
            continue
        month = datetime.date.fromisoformat(wd[-1]['date']).month
        if month != last_month and i - last_label >= 3:
            out.append(text(38+i*15, 17, datetime.date.fromisoformat(wd[-1]['date']).strftime('%b'), 10, '#8b949e', 400, True))
            last_label = i
        last_month = month
        # Animated in-place; fully visible in renderers without animation support.
        out.append(f'<g><animate attributeName="opacity" from="0.25" to="1" begin="{.05+i*.013:.3f}s" dur=".4s" fill="freeze"/>')
        for day in wd:
            dt = datetime.date.fromisoformat(day['date'])
            row = (dt.weekday()+1)%7
            count = day['contributionCount']
            level = levels.get(day.get('contributionLevel'), 0 if count == 0 else min(4, 1 + (count>=3) + (count>=6) + (count>=10)))
            out.append(f'<rect x="{38+i*15}" y="{26+row*15}" width="12" height="12" rx="2.5" fill="{colors[level]}"><title>{dt}: {count} contributions</title></rect>')
        out.append('</g>')
    total = calendar['totalContributions']
    out.append(text(38, 162, f"{total:,} contributions in the last year  ·  longest streak {longest}d  ·  current streak {current}d  ·  best day {best}", 10, '#8b949e', 400, True))
    # The original reference's concise Less / More scale.
    out.append(text(width-143, 162, 'Less', 10, '#8b949e', 400, True))
    for i, color in enumerate(colors):
        out.append(f'<rect x="{width-110+i*13}" y="153" width="9" height="9" rx="2" fill="{color}"/>')
    out.append(text(width-38, 162, 'More', 10, '#8b949e', 400, True))
    out.append('</svg>')
    return '\n'.join(out)


def activity_overview(data):
    collection = data['user']['contributionsCollection']
    keys = ['totalPullRequestReviewContributions', 'totalIssueContributions',
            'totalPullRequestContributions', 'totalCommitContributions']
    labels = ['Code review', 'Issues', 'Pull requests', 'Commits']
    available = all(key in collection and isinstance(collection[key], int) for key in keys)
    counts = [collection[k] for k in keys] if available else []
    total = sum(counts)
    percentages = [c * 100 / total for c in counts] if total else [0] * 4
    cx, cy, radius_x, radius_y = 480, 250, 200, 155
    b = '<rect width="960" height="500" fill="#0d1117" rx="10"/><rect x="1" y="1" width="958" height="498" rx="10" fill="none" stroke="#30363d"/>'
    b += '<path d="M480 95V405M280 250H680" stroke="#3fb950" stroke-width="4" stroke-linecap="round"/>'
    color = '#9da5b1'
    b += text(480, 69, labels[0], 25, color, 400, extra='text-anchor="middle"')
    b += text(734, 253, labels[1], 25, color, 400, extra='text-anchor="start"')
    b += text(480, 452, labels[2], 25, color, 400, extra='text-anchor="middle"')
    b += text(226, 253, labels[3], 25, color, 400, extra='text-anchor="end"')
    if available and total:
        # Percentages are shares of the four types, not the heatmap's total;
        # repository creations and other types are not included.
        top, right, bottom, left = (p/100 for p in percentages)
        coords = [(cx,cy-radius_y*top), (cx+radius_x*right,cy),
                  (cx,cy+radius_y*bottom), (cx-radius_x*left,cy)]
        points = ' '.join(f'{x:.2f},{y:.2f}' for x,y in coords)
        b += f'<polygon points="{points}" fill="#3fb950" fill-opacity=".25" stroke="#3fb950" stroke-width="4"/>'
        for (x,y), count in zip(coords,counts):
            if count:
                b += f'<circle cx="{x:.2f}" cy="{y:.2f}" r="7" fill="#f0fff4" stroke="#3fb950" stroke-width="4"/>'
        positions = [(480,39,'middle'),(734,222,'start'),(480,480,'middle'),(226,222,'end')]
        for percent,(x,y,anchor) in zip(percentages,positions):
            if percent:
                b += text(x,y,f'{percent:.0f}%',23,color,400,extra=f'text-anchor="{anchor}"')
        description = ', '.join(f'{label}: {count} ({p:.1f}%)' for label,count,p in zip(labels,counts,percentages))
    else:
        message = 'Waiting for GitHub Actions to fetch activity' if not available else 'No contributions in these four categories yet'
        b += '<rect x="300" y="226" width="360" height="48" rx="7" fill="#0d1117" stroke="#30363d"/>'
        b += text(480, 256, message, 14, color, 500, extra='text-anchor="middle"')
        description = message
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="960" height="500" viewBox="0 0 960 500" role="img" aria-labelledby="t d"><title id="t">Contribution activity overview</title><desc id="d">{html.escape(description)}</desc>{b}</svg>'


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
    b = '<path d="M1 42H469M142 42V188" stroke="#293852"/>'
    b += text(20, 27, f'ARCHIVE  /  {number}', 10, color, 600, True)
    b += text(448, 27, 'OPEN ↗', 10, MUTED, 500, True, 'text-anchor="end"')
    # Each project gets a unique geometric symbol, not a stock badge.
    b += '<circle cx="72" cy="112" r="50" fill="#111b31" stroke="#2c425c"/>'
    b += '<circle cx="72" cy="112" r="39" fill="none" stroke="#394967" stroke-dasharray="4 5"/>'
    if slug == 'c-programs':
        b += '<path d="M53 92l-16 20 16 20M91 92l16 20-16 20M78 84l-14 57" fill="none" stroke="#70d7ff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
    elif slug == 'selected-programs':
        b += '<rect x="46" y="86" width="52" height="52" rx="7" fill="none" stroke="#70f5d7" stroke-width="3"/><path d="M56 101l6 5 10-11M56 123l6 5 10-11M78 102h12M78 124h12" fill="none" stroke="#70f5d7" stroke-width="3"/>'
    elif slug == 'autocad':
        b += '<path d="M72 82l27 15v30l-27 15-27-15V97zM45 97l27 15 27-15M72 112v30" fill="none" stroke="#ef8bcf" stroke-width="3" stroke-linejoin="round"/>'
    else:
        b += '<path d="M44 134V93M44 134H101M53 125l14-14 11 7 22-27" fill="none" stroke="#70c9ff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/><circle cx="100" cy="91" r="5" fill="#70f5d7"/>'
    b += text(162, 76, name, 21, WHITE, 700)
    b += text(162, 103, line1, 12, MUTED)
    b += text(162, 122, line2, 12, MUTED)
    shape, _ = chip(162, 143, tag, color)
    b += shape
    return svg(width, 188, name, b, f'{line1} {line2}')


def render(data):
    OUT.mkdir(exist_ok=True)
    files = {'header.svg': hero(data), 'contribution-city.svg': city(data), 'contribution-heatmap.svg': heatmap(data), 'activity-overview.svg': activity_overview(data), 'languages.svg': languages(data)}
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
