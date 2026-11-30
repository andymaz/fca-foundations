def equal_set(ls, r):
    if not len(ls) == len(r):
        return False
    for v in ls:
        if v not in r:
            return False
    return True


def intersect(s1, s2):
    r = []
    for x in s1:
        if x in s2:
            r.append(x)
    return r
