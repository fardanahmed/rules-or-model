"""Finds the total and the items with plain rules. The number a model has to beat."""
import re

from prepare import number

AMOUNT = r'(?:rp\.?\s*|@\s*)?-?\d[\d.,]*'
TOTAL = re.compile(r'\b(grand\s*)?total\b|\bjumlah\b', re.I)
NOT_THE_TOTAL = re.compile(r'sub\s*-?\s*total|item|qty|disc|pcs|tax|pajak', re.I)
# With one of these the list of what was bought is over.
END = re.compile(r'sub\s*-?\s*total|\btotal|\btax\b|pajak|\bpb1\b|\bppn\b|service|\bcash\b|tunai|change|kembali|disc', re.I)


def last_amount(line):
    found = re.findall(r'\d[\d.,]*', line)
    return number(found[-1]) if found else None


def read(lines):
    total = None
    for i, line in enumerate(lines):
        if TOTAL.search(line) and not NOT_THE_TOTAL.search(line):
            here = last_amount(line)
            # The amount can stand alone on the line below.
            below = lines[i + 1] if i + 1 < len(lines) and not re.search('[a-z]{3}', lines[i + 1], re.I) else ''
            here = here if here is not None and here > 99 else last_amount(below)
            if here is not None:
                total = here

    items = []
    for line in lines:
        if END.search(line):
            break
        found = re.search(rf'\s({AMOUNT})$', f' {line}', re.I)
        # Off comes the count in front ("2 ", "2x ") and behind ("x 2", "2 15,000").
        name = re.sub(r'^\s*\d+\s*x?\s+', '', line[: found.start()] if found else line, flags=re.I)
        name = re.sub(rf'(\s+(x\s*)?{AMOUNT}(\s*x)?)+\s*$', '', name, flags=re.I).strip()
        price = number(found[1]) if found else None
        if price is not None and re.search('[a-z]', name, re.I):
            items.append({'name': name, 'price': price})
        elif price is None and items and name:
            items[-1]['name'] += f' {name}'
    return {'total': total, 'items': items}
