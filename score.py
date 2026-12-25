"""Compares what was found with what a person wrote down."""
import re
from collections import Counter


def key(item):
    return re.sub(r'[^0-9A-Z]', '', item['name'].upper()), item['price']


def score(found, truth):
    ours, theirs = Counter(map(key, found['items'])), Counter(map(key, truth['items']))
    right = (ours & theirs).total()
    return {
        'total': truth['total'] is not None and found['total'] == truth['total'],
        'right': right,
        'missed': theirs.total() - right,
        'wrong': ours.total() - right,
        'whole': found['total'] == truth['total'] and ours == theirs,
    }


def table(scores):
    n = len(scores)
    add = lambda name: sum(one[name] for one in scores)
    return f"totals right {add('total')} of {n}, items right {add('right')}, missed {add('missed')}, wrong {add('wrong')}, whole receipt right {add('whole')} of {n}"
