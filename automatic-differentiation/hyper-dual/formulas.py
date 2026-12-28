"""Ordered products. Pure Python graph shared by the CPU kernel and count proof."""


def nine_graph(inputs, gemm):
    a, b, c, d, e, f, g, h = inputs
    p = gemm(a, e)
    x = gemm(a, f, gemm(b, e))
    y = gemm(a, g, gemm(c, e))
    z = gemm(d, e, gemm(a, h, gemm(c, f, gemm(b, g))))
    return p, x, y, z


def seven_graph(inputs, sx, sy, mix, gemm, *, centered=False):
    """mix(a,x,b,y) returns a fresh x*a+y*b. Only temporaries are overwritten."""
    a, b, c, d, e, f, g, h = inputs
    p = gemm(a, e)
    u = mix(b, sx, c, sy)
    v = mix(f, sx, g, sy)
    t = gemm(u, v)
    u += a
    v += e
    i = gemm(u, v)
    if not centered:
        i -= t
    del u, v

    u = mix(b, sx, c, -sy)
    v = mix(f, sx, g, -sy)
    s = gemm(u, v)
    u += a
    v += e
    j = gemm(u, v)
    if not centered:
        j -= s
    del u, v
    rz = 1 / (2 * sx * sy)
    z = mix(t, rz, s, -rz)
    if centered:
        # Subtract the two baselines before extracting either derivative.
        # This retains small W when p and t (or s) nearly cancel.
        t += p
        s += p
        i -= t
        j -= s
    del t, s
    z = gemm(a, h, z)
    z = gemm(d, e, z)
    y = mix(i, 1 / (2 * sy), j, -1 / (2 * sy))
    if centered:
        x = mix(i, 1 / (2 * sx), j, 1 / (2 * sx))
    else:
        i += j
        x = mix(i, 1 / (2 * sx), p, -1 / sx)
    return p, x, y, z
