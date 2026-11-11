import json, sys
st = json.load(open('services.json'))
cmd, svc = sys.argv[1], sys.argv[2]
s = st.get(svc)
if s is None:
    print(f'{svc}: unknown service'); sys.exit(3)
extra = f" ({s['ready']} replicas ready)" if s['status'] != 'running' else ''
print(f"{svc}: {s['status']} version={s['version']}{extra}")
