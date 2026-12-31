"""Cancellation test on fixed tables and optional future relaxed pair tables."""
from argparse import ArgumentParser
from decimal import Decimal as D
from itertools import product

from periodic import check, emit, expand, kernel, read
from crystal import distance


A = (17, 19, 28, 33)
B = (22, 24, 31, 43)
MOVE = (1, 0, 1)
C = (19, 17, 26, 37)
E = (18, 20, 27, 35)
FILES = {'0.3.0': 'mp.csv', 'r2scan': 'transfer.csv'}


def translated(quartet, movement):
    atoms = expand()
    by_location = {(a.site, *(round(x*20000) for x in a.frac)): a.index for a in atoms}
    target = []
    for idx in quartet:
        atom = atoms[idx-1]
        target.append(by_location[(atom.site, *((round(x*20000)+10000*t) % 20000
                                               for x, t in zip(atom.frac, movement)))])
    return tuple(target)


def pairing(q):
    i, j, k, l = q
    return [tuple(sorted(pair)) for pair in ((i,l),(j,k),(i,k),(j,l))]


def curl(table, q):
    u, v, w, x = pairing(q)
    return table[u]+table[v]-table[w]-table[x]


def difference(table, q=A, t=B):
    return curl(table, q)-curl(table, t)


def read_pairs(rows, keys):
    host, doped = {}, {}
    for row in rows:
        i, j = (int(row[k]) for k in keys)
        if i and j:
            check((i,j) not in host and 17 <= i < j <= 48, 'duplicate or inconsistent indices')
            host[i,j], doped[i,j] = D(row['host_eV']), D(row['W_eV'])
            check(host[i,j].is_finite() and doped[i,j].is_finite(), 'nonfinite energy')
    check(len(host) == 496, 'need the complete 2x2x2 indexed table')
    return host, doped


def lines(label, host, doped):
    atoms = expand()

    def radius(i):
        return distance(atoms[0], atoms[i-1])

    qs = {move: translated(A, move) for move in product((0, 1), repeat=3)}
    check(qs[MOVE] == B and max(qs.values(), key=lambda q: min(map(radius, q))) == B, 'translation')
    check(max(map(radius,A)) < 3 and min(map(radius,B)) > 4, 'shell')
    check(qs[0,1,0] == C and qs[0,0,1] == E, 'mixed-quartet translation')
    near = {i: int(radius(i)<3) for i in range(17,49)}
    check(tuple(near[i] for i in C+E) == (1,1,0,0,0,0,1,1), 'swapped shell')
    check(tuple(atoms[i-1].site for i in A) == ('Li1','Li1','Li2','Li3'), 'site sequence')
    def length(p):
        return distance(*(atoms[i-1] for i in p))

    shift = {p: doped[p]-host[p] for p in host}
    # Geometry-based counterexample. Choose u,v to reproduce R(A),R(B)
    # exactly from an effective pair coefficient k = u + v*n_close/2.
    g = kernel(2, .30, 4, 9)
    pair_g = {p:g(*p)[1] for q in qs.values() for p in pairing(q)}
    u = float(curl(shift,B))/curl(pair_g,B)
    v = float(curl(shift,A))/curl(pair_g,A)-u
    delta = {p:(u+v*sum(near[i] for i in p)/2)*x for p,x in pair_g.items()}
    for move,q in qs.items():
        check(max(abs(length(u)-length(v)) for u,v in zip(pairing(A),pairing(q))) < 1e-8,
              'changed displacement length')
        yield (label, ''.join(map(str,move)), '-'.join(map(str,q)), f'{min(map(radius,q)):.5f}',
               *(f'{length(p):.5f}' for p in pairing(q)),
               *(1000*curl(tab,q) for tab in (host,doped,shift)),
               1000*(curl(shift,A)-curl(shift,q)), ''.join(str(near[i]) for i in q),
               f'{1000*curl(delta,q):.6f}', f'{1000*(float(curl(shift,q))-curl(delta,q)):.6f}')
    print(label, 'G combination per angstrom, u v eV angstrom', curl(pair_g,A), u, v)
    for name,a,b in [('D',A,B),('J',C,E)]:
        print(label, name, 'W, host, net in meV',
              *(1000*difference(tab,a,b) for tab in (doped,host,shift)))


def fixed_rows():
    for label, name in FILES.items():
        yield from lines(label, *read_pairs(read(name), ('Li_1','Li_2')))


def selected():
    # The two mixed pairs are symmetry equivalent in the ideal nonmagnetic
    # parent with one W fixed. Only 19-44 was independently relaxed here.
    for label in FILES:
        for col in ('start_eV', 'end_eV'):
            t = {(row['system'],row['vacancies']): D(row[col]) for row in read('selected_runs.csv')
                 if row['weights'] == label and row['repeat'] == '2'}
            h, w = (t[s,'19-44']-(t[s,'19-23']+t[s,'34-44'])/2 for s in ('host','W'))
            yield label, col, 1000*h, 1000*w, 1000*(w-h)


if __name__ == '__main__':
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('--write', action='store_true', help='Update fixed results only')
    cli.add_argument('--relaxed', help='Absolute path or path relative to tungsten, expected pair_table format')
    options = cli.parse_args()
    emit('quartet.csv', 'weights,translation,sites,minimum_W_A,plus1_A,plus2_A,minus1_A,minus2_A,'
         'R_host_meV,R_W_meV,R_shift_meV,A_minus_row_shift_meV,'
         'near_mask,count_fit_meV,error_meV', fixed_rows())
    emit('mixed.csv', 'weights,column,host_meV,W_meV,closed_meV', selected())
    if options.relaxed:
        check(not options.write, 'separate relaxed input from fixed regeneration')
        rows = read(options.relaxed)
        for label in FILES:
            input_rows = [row for row in rows if row['weights'] == label
                          and row['stage'] in ('relaxed','final')]
            for row in lines(label+' relaxed', *read_pairs(input_rows, ('i','j'))):
                print(*row)
