"""Compares what was found with what a person wrote down."""
import re
from collections import Counter


def key(item):
    return re.sub(r'[^0-9A-Z]', '', item['name'].upper()), item['price']


def score(found, truth):
    ours, theirs = Counter(map(key, found['items'])), Counter(map(key, truth['items']))
    right = (ours & theirs).total()
    return {
        'total right': found['total'] == truth['total'],
        'total wrong': found['total'] not in (None, truth['total']),
        'total missing': found['total'] is None and truth['total'] is not None,
        'right': right,
        'missed': theirs.total() - right,
        'wrong': ours.total() - right,
        'whole': found['total'] == truth['total'] and ours == theirs,
    }


def table(scores):
    n = len(scores)
    add = lambda name: sum(one[name] for one in scores)
    return (
        f"totals: {add('total right')} right, {add('total wrong')} wrong, {add('total missing')} missing, of {n} | "
        f"items: {add('right')} right, {add('wrong')} wrong, {add('missed')} missing, of {add('right') + add('missed')} | "
        f"whole receipt right: {add('whole')} of {n}"
    )
