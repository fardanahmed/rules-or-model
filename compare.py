"""Rules against the model on the same receipts: python compare.py <validation|test> <prompt> <first> <last>. The model's server has to run."""
import json
import sys
import time

import model
import rules
from score import score, table

part, prompt, first, last = sys.argv[1:]
with open(f'{part}.json', encoding='utf-8') as file:
    receipts = json.load(file)[int(first) : int(last) + 1]
ways = {'rules': rules.read, f'model, prompt {prompt}': lambda lines: model.read(lines, prompt)}
results = {}
for way, read in ways.items():
    rows = []
    for receipt in receipts:
        start = time.perf_counter()
        got = read(receipt['lines'])
        rows.append({'id': receipt['id'], 'seconds': round(time.perf_counter() - start, 4), **got, 'score': score(got, receipt['truth'])})
    results[way] = rows
    seconds = sorted(row['seconds'] for row in rows)
    print(f"{way}: {table([row['score'] for row in rows])}")
    print(f"  seconds per receipt: median {seconds[len(seconds) // 2]}, longest {seconds[-1]}")
    if 'tries' in rows[0]:
        print(f"  asked twice {sum(row['tries'] == 2 for row in rows)}, left to a person {sum(row['person'] for row in rows)}")
with open(f'results/{part}-prompt-{prompt}-receipts-{first}-{last}.json', 'w', encoding='utf-8', newline='\n') as file:
    json.dump(results, file, ensure_ascii=False, indent=1)
