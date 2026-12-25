"""Prints every number of the README from the saved answers, without a model: python report.py

The rules are run again, and the answers of both are scored again."""
import json
from collections import Counter
from math import comb
from pathlib import Path

import rules
from person import answer
from score import key, score, table


def chance(a, b):
    """How often two equal readers would differ this much or more, over the receipts where only one of them did better."""
    n, low = a + b, min(a, b)
    return min(1, 2 * sum(comb(n, k) for k in range(low + 1)) / 2**n)


def other_name(found, truth):
    """Wrong items that have the right price and another name."""
    ours, theirs = Counter(map(key, found['items'])), Counter(map(key, truth['items']))
    prices = lambda items: Counter(price for _, price in items.elements())
    return (prices(ours - theirs) & prices(theirs - ours)).total()


for name, part, first in [('Test part, 100 receipts, once', 'test', 0), ('Validation part, receipts 20 to 99', 'validation', 20)]:
    truth = {one['id']: one for one in json.loads(Path(f'{part}.json').read_text(encoding='utf-8'))}
    saved = json.loads(Path(f'results/{part}-prompt-4-receipts-{first}-99.json').read_text(encoding='utf-8'))
    print(f'\n{name}')
    for way, rows in saved.items():
        for row in rows:
            row['score'] = score(row, truth[row['id']]['truth'])
            if way == 'rules':
                assert rules.read(truth[row['id']]['lines']) == {'total': row['total'], 'items': row['items']}, row['id']
        seconds = sorted(row['seconds'] for row in rows)
        print(f"  {way}: {table([row['score'] for row in rows])} | seconds: middle {seconds[len(seconds) // 2]}, longest {seconds[-1]}")
    one, other = ([row['score'] for row in rows] for rows in saved.values())
    for what in ('total right', 'right', 'whole'):
        a, b = sum(x[what] > y[what] for x, y in zip(one, other)), sum(x[what] < y[what] for x, y in zip(one, other))
        print(f'  {what}: the rules did better on {a} receipts, the model on {b}. By chance: {chance(a, b):.2f}')
    for way, rows in saved.items():
        print(f"  {way}: wrong items with the right price and another name: {sum(other_name(row, truth[row['id']]['truth']) for row in rows)}")
        print(f"  {way}: what it says when there is no total: {[row['total'] for row in rows if truth[row['id']]['truth']['total'] is None]}")
    print('  caught by the check of the model alone:', sum(row['person'] for row in rows))
    print('  when a person looks:', ', '.join(f'{key} {count}' for key, count in answer(saved).items()))

print('\nThe four versions of the instruction, receipts 20 to 99')
for prompt in (1, 2, 3, 4):
    saved = json.loads(Path(f'results/validation-prompt-{prompt}-receipts-20-99.json').read_text(encoding='utf-8'))
    rows = saved[f'model, prompt {prompt}']
    print(f"  {prompt}: {table([score(row, truth[row['id']]['truth']) for row in rows])}")
