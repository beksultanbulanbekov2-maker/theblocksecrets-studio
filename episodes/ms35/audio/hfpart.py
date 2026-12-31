def fx(y, *pl): return pb.Pedalboard(list(pl))(np.ascontiguousarray(y.T), SR).T.astype(np.float32)
def hf_tame(y, split=4500.0, hi_ceiling=-20.0):
    hi = fx(y, pb.HighpassFilter(split), pb.HighpassFilter(split)); lo = y - hi
    pk = 20 * np.log10(np.abs(y).max() + 1e-9)
    hl = pb.Pedalboard([pb.Limiter(threshold_db=pk + hi_ceiling, release_ms=60), pb.Gain(pk + hi_ceiling)])(np.ascontiguousarray(hi.T), SR).T
    return (lo + hl).astype(np.float32)
