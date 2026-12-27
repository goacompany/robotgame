# how Chugo's panels are cut into pieces for the change of shape (closed car, right side, metres): piece -> (panel, planes [x, y, z, d]: kept where x*X+y*Y+z*Z >= d)
X = (1, 0, 0); Y = (0, 1, 0); Z = (0, 0, 1)
ge = lambda a, d: (*a, d); le = lambda a, d: (*(-x for x in a), -d)
DK = (0, 1, 1, .93 - 2.19)           # the deck starts at the upper rear edge
face = tuple(-x for x in DK)
CUTS = {
    'tailA': ('tail', [le(X, .36), face]), 'tailB': ('tail', [ge(X, .36), le(X, .80), face]), 'tailC': ('tail', [ge(X, .80)]),
    'tailD': ('tail', [le(X, .36), DK]), 'tailE': ('tail', [ge(X, .36), le(X, .80), DK]),
    'hoodA': ('hood', [ge(X, .37), ge(Z, 1.51)]), 'hoodB': ('hood', [ge(X, .37), ge(Z, 1.05), le(Z, 1.51)]), 'hoodC': ('hood', [ge(X, .37), le(Z, 1.05)]),
    'hoodD': ('hood', [le(X, .37), ge(Z, 1.51)]), 'hoodE': ('hood', [le(X, .37), ge(Z, 1.05), le(Z, 1.51)]), 'hoodF': ('hood', [le(X, .37), le(Z, 1.05)]),
    'fenderA': ('fender', [ge(Z, 1.47)]), 'fenderB': ('fender', [ge(Z, .98), le(Z, 1.47)]), 'fenderC': ('fender', [le(Z, .98)]),
    'glassA': ('rearWin', [ge(X, 0), ge(Z, -1.16)]), 'glassB': ('rearWin', [ge(X, 0), le(Z, -1.16)]),
}
