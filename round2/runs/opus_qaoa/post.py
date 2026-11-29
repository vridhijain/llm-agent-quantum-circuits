def prune(seq, endpar, nodes):
    """seq reverse-view; returns pruned reverse-view seq (drops forward-trivial CNOTs)."""
    fresh = {}
    for q, p in zip(nodes, endpar): fresh[q] = 'plus' if p else 'zero'
    fwd = list(reversed(seq)); keep = []
    for (c, t, newp) in fwd:
        if newp: fresh[t] = None
        if fresh.get(t) == 'plus' and not newp: continue
        if fresh.get(c) == 'zero': continue
        fresh[c] = None; fresh[t] = None
        keep.append((c, t, newp))
    return list(reversed(keep))
