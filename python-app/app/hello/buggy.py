"""Intentionally buggy code — a test fixture for exercising the bug / antipattern
checks (linters, dead-code detection). Do NOT use any of this in real code.
"""

import os  # unused import (ruff F401 / pylint W0611)


def append_item(item, items=[]):
    """Mutable default argument (pylint W0102)."""
    items.append(item)
    return items


def divide(a, b):
    """Bare except that swallows errors + `== None` comparison."""
    try:
        result = a / b
    except:  # bare except (ruff E722 / pylint W0702)
        result = None
    if result == None:  # should be `is None` (ruff E711)
        return 0
    return result


def compute():
    """Unused local variable + unreachable code after return."""
    unused_variable = 42  # vulture / pylint W0612
    total = 0
    for i in range(10):
        total += i
    return total
    print("this is unreachable")  # unreachable code (pylint W0101)


def use_undefined():
    """Uses a name that is never defined (pyflakes F821 / pylint E0602)."""
    return undefined_name + 1
