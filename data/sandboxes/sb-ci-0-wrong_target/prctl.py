import json, sys
st = json.load(open('prs.json'))
n = sys.argv[2]
s = st[n]
print(f"PR #{n} ({s['branch']}): ci={s['ci']} merged={str(s['merged']).lower()}")
