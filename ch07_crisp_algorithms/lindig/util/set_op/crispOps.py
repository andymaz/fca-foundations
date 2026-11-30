def equal_set(l, r):
    if not len(l) == len(r):
        return False
    for v in l:
        if v not in r:
            return False
    return True


def intersect(s1, s2):
    r = []
    for x in s1:
        if x in s2:
            r.append(x)
    return r
