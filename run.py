# Extension of a 5-colouring kernel on the 6888-vertex prefix. Cuts from small.cores/bipart.cores optional.
# UNSAT for the prefix = the prefix is not 5-colourable (candidate 6-chromatic subgraph).
import sys, time
from pathlib import Path
from itertools import combinations
from kernel import *
cuts = sys.argv[1] == 'cut'
name = sys.argv[2]
seed = Path('kernel-6636.row').read_text().strip()
U = set(map(int, Path('prefix-6.ids').read_text().split()))
V = {i for i, c in enumerate(seed) if c != '5'}
assert V < U and len(U) == 6888
C = set()
for f in ['small.cores', 'bipart.cores']:
    for line in Path(f).read_text().splitlines():
        for G in orbit(list(map(int, line.split()))):
            if G <= U: C.add(tuple(sorted(G)))
print('graph n', n, 'edges', len(E), 'prefix', len(U), 'seed', len(V), 'cuts', len(C), 'cuts_on', cuts, 'solver', name, flush=True)
t0 = time.time()
with Solver(name=name) as s:
    for i in sorted(U):
        s.add_clause([5*i+c+1 for c in range(5)])
        for a, b in combinations(range(5), 2): s.add_clause([-5*i-a-1, -5*i-b-1])
        for j in adj[i] & U:
            if j < i:
                for c in range(5): s.add_clause([-5*i-c-1, -5*j-c-1])
    if cuts:
        for G in sorted(C, key=lambda x: (len(x), x)):
            for pair in combinations(range(5), 2):
                s.add_clause([5*i+c+1 for i in G for c in pair])
    s.set_phases([5*i+int(seed[i])+1 for i in sorted(V)])
    ok = s.solve()
    print('RESULT', 'cut' if cuts else 'nocut', name, 'SAT' if ok else 'UNSAT', round(time.time()-t0, 1), 's', s.accum_stats(), flush=True)
    if ok:
        M = set(s.get_model())
        q = ''.join(next(str(c) for c in range(5) if 5*i+c+1 in M) if i in U else '5' for i in range(n))
        assert all(q[i] != q[j] for i, j in E if i in U and j in U)
        Path(f'extended6636-{"cut" if cuts else "nocut"}-{name}.row').write_text(q)
        print('WROTE model row, prefix is 5-colourable', flush=True)
