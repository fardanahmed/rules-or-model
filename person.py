"""When should a person look? When the rules and the model don't agree, or the check found a fault: python person.py <results.json>

This was decided before the results were known."""
import json
import sys
from collections import Counter

from score import key


def look(rules, model):
    same = rules['total'] == model['total'] and Counter(map(key, rules['items'])) == Counter(map(key, model['items']))
    return model['person'] or not same


def answer(results):
    rules, model = results.values()
    pairs = [(look(one, other), one['score']['whole'], other['score']['whole']) for one, other in zip(rules, model, strict=True)]
    alone = [pair for pair in pairs if not pair[0]]
    seen = [pair for pair in pairs if pair[0]]
    return {
        'receipts': len(pairs),
        'nobody looks': len(alone),
        'of those wrong': sum(not right for _, right, _ in alone),
        'a person looks': len(seen),
        'of those the rules were right': sum(right for _, right, _ in seen),
        'of those the model was right': sum(right for _, _, right in seen),
    }


if __name__ == '__main__':
    with open(sys.argv[1], encoding='utf-8') as file:
        for name, count in answer(json.load(file)).items():
            print(f'{name}: {count}')
