def equal_set(lhs, rhs):
    """
    Order-independent set equality over list-represented collections.
    Works for crisp attribute lists as well as sparse Element lists
    (via Element.__eq__), assuming duplicate-free inputs.
    """
    if len(lhs) != len(rhs):
        return False
    return all(item in rhs for item in lhs)


def intersect(s1, s2):
    """Return elements common to s1 and s2, preserving s1's ordering."""
    return [item for item in s1 if item in s2]
