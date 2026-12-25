"""Turns CORD v2 into the small file the rest reads: python prepare.py <file.parquet> <out.json>

What a receipt's lines are called and which words belong together stays out of the text, because it gives the answer away.
Only the words and their places are used."""
import json
import re
import statistics
import sys




def lines(words):
    """The words as somebody would read them: from top to bottom, and in a line from left to right."""
    if not words:
        return []
    quads = [word['quad'] for word in words]
    # Many photos are tilted. The long words say how much, and that is taken out again.
    wide = sorted(quads, key=lambda q: q['x1'] - q['x2'])[: max(1, len(quads) // 2)]
    tilt = statistics.median((q['y2'] - q['y1']) / max(1, q['x2'] - q['x1']) for q in wide)
    placed = []
    for quad, word in zip(quads, words):
        left = min(quad['x1'], quad['x4'])
        middle = sum(quad[f'y{n}'] - tilt * quad[f'x{n}'] for n in (1, 2, 3, 4)) / 4
        placed.append((middle, left, word['text']))
    half = statistics.median(abs(q['y4'] - q['y1']) for q in quads) / 2
    rows = []
    for middle, left, text in sorted(placed):
        if not rows or middle - rows[-1][0] > half:
            rows.append((middle, []))
        rows[-1][1].append((left, text))
    return [' '.join(text for _, text in sorted(row)) for _, row in rows]


def number(text):
    """45.500, Rp 45,500 and @45500 are one amount. Cents of zero don't count."""
    digits = re.sub(r'[^\d.,]', '', str(text)).strip('.,')
    digits = re.sub(r'[.,]00$', '', digits)
    return int(re.sub(r'\D', '', digits)) if re.search(r'\d', digits) else None


def truth(parsed):
    menu = parsed.get('menu', [])
    items = []
    for item in menu if isinstance(menu, list) else [menu]:
        if isinstance(item, dict) and item.get('nm') and item.get('price'):
            one = lambda value: value[0] if isinstance(value, list) else value
            items.append({'name': one(item['nm']), 'price': number(one(item['price']))})
    total = parsed.get('total')
    total = total[0] if isinstance(total, list) else total or {}
    price = total.get('total_price')
    return {'total': number(price[-1] if isinstance(price, list) else price) if price else None, 'items': items}


if __name__ == '__main__':
    import pyarrow.parquet as parquet

    source, out = sys.argv[1:]
    receipts = []
    for i, raw in enumerate(parquet.read_table(source, columns=['ground_truth']).column('ground_truth').to_pylist()):
        whole = json.loads(raw)
        words = [word for line in whole['valid_line'] for word in line['words']]
        receipts.append({'id': i, 'lines': lines(words), 'truth': truth(whole['gt_parse'])})
    with open(out, 'w', encoding='utf-8', newline='\n') as file:
        json.dump(receipts, file, ensure_ascii=False, indent=1)
    print(len(receipts), 'receipts')
