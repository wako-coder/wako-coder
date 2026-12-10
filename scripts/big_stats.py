"""Draw charts-lightblue/big-stats.svg from the owner's real GitHub numbers,
private work included. Needs GH_TOKEN (a personal token) in the environment."""
import datetime, json, os, urllib.request

TOKEN = os.environ["GH_TOKEN"]


def gql(q):
    r = urllib.request.Request("https://api.github.com/graphql", data=json.dumps({"query": q}).encode(),
                               headers={"Authorization": "bearer " + TOKEN, "Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(r))["data"]["viewer"]


v = gql("""{ viewer { createdAt
  repositories(ownerAffiliations: OWNER) { totalCount }
  contrib: repositoriesContributedTo(includeUserRepositories: true, contributionTypes: [COMMIT, PULL_REQUEST, REPOSITORY]) { totalCount }
  pullRequests { totalCount } merged: pullRequests(states: MERGED) { totalCount }
  organizations(first: 50) { totalCount }
  langs: repositories(ownerAffiliations: [OWNER, COLLABORATOR, ORGANIZATION_MEMBER], first: 100) { nodes { languages(first: 10) { nodes { name } } } }
  contributionsCollection { contributionYears } } }""")

contributions = 0
this_year = 0
for y in v["contributionsCollection"]["contributionYears"]:
    c = gql('{ viewer { contributionsCollection(from: "%d-01-01T00:00:00Z", to: "%d-12-31T23:59:59Z") {'
            ' totalCommitContributions restrictedContributionsCount contributionCalendar { totalContributions } } } }' % (y, y))["contributionsCollection"]
    contributions += c["contributionCalendar"]["totalContributions"]
    if y == datetime.date.today().year:
        this_year = c["contributionCalendar"]["totalContributions"]

langs = {l["name"] for r in v["langs"]["nodes"] for l in r["languages"]["nodes"]}
years = datetime.date.today().year - int(v["createdAt"][:4])


def k(n):
    return f"{n / 1000:.1f}k" if n >= 1000 else str(n)


tiles = [
    (k(contributions), "Contributions"),
    (k(this_year), f"Contributions in {datetime.date.today().year}"),
    (f'{v["merged"]["totalCount"]}', "PRs merged"),
    (f'{v["repositories"]["totalCount"]}', "Repositories"),
    (f'{v["contrib"]["totalCount"]}', "Repos contributed to"),
    (f'{v["organizations"]["totalCount"]}', "Organizations"),
    (f"{len(langs)}", "Languages"),
    (f"{years}+", "Years on GitHub"),
]

W, H, cols = 820, 250, 4
cw, ch = (W - 40) / cols, 90
out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
       f'<rect x="0.5" y="0.5" width="{W-1}" height="{H-1}" rx="8" fill="#EAF4FF" stroke="#BFDBFE"/>',
       '<text x="20" y="34" font-family="Segoe UI,Helvetica,Arial,sans-serif" font-size="18" font-weight="600" fill="#1E3A8A">GitHub at a glance (private work included)</text>']
for i, (num, label) in enumerate(tiles):
    x = 20 + (i % cols) * cw + cw / 2
    y = 60 + (i // cols) * ch
    out.append(f'<text x="{x:.0f}" y="{y+34}" text-anchor="middle" font-family="Segoe UI,Helvetica,Arial,sans-serif" font-size="30" font-weight="700" fill="#1D4ED8">{num}</text>')
    out.append(f'<text x="{x:.0f}" y="{y+58}" text-anchor="middle" font-family="Segoe UI,Helvetica,Arial,sans-serif" font-size="13" fill="#1E3A8A">{label}</text>')
out.append("</svg>")
os.makedirs("charts-lightblue", exist_ok=True)
open("charts-lightblue/big-stats.svg", "w").write("\n".join(out))
print(tiles)
