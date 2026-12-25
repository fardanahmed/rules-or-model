"""Asks a language model on this computer for the total and the items. The answer is checked before it counts."""
import json
import re
import urllib.request
from pathlib import Path

from prepare import number

SERVER = 'http://127.0.0.1:8099/v1/chat/completions'
SHAPE = {
    'type': 'object',
    'properties': {
        'items': {
            'type': 'array',
            'items': {
                'type': 'object',
                'properties': {'name': {'type': 'string'}, 'price': {'type': 'string'}},
                'required': ['name', 'price'],
                'additionalProperties': False,
            },
        },
        'total': {'type': ['string', 'null']},
    },
    'required': ['items', 'total'],
    'additionalProperties': False,
}


def ask(messages):
    body = {
        'messages': messages,
        'temperature': 0,
        'max_tokens': 1500,
        'response_format': {'type': 'json_schema', 'json_schema': {'name': 'receipt', 'strict': True, 'schema': SHAPE}},
        # Qwen3 thinks aloud first unless it is told not to.
        'chat_template_kwargs': {'enable_thinking': False},
    }
    request = urllib.request.Request(SERVER, json.dumps(body).encode(), {'content-type': 'application/json'})
    with urllib.request.urlopen(request, timeout=300) as answer:
        return json.load(answer)['choices'][0]['message']['content']


def faults(text, lines):
    """What is wrong with an answer, in words the model can use. A name or an amount that the receipt doesn't have is made up."""
    try:
        got = json.loads(text)
        items, total = got['items'], got['total']
        names, prices = [item['name'] for item in items], [item['price'] for item in items]
    except (ValueError, KeyError, TypeError):
        return None, ['This is not the JSON that was asked for.']
    there = {number(found) for line in lines for found in re.findall(r'\d[\d.,]*', line)}
    squeeze = lambda words: re.sub(r'\W', '', words).upper()
    whole = squeeze(''.join(lines))
    found = [f'The amount {price} is not on the receipt.' for price in [*prices, total] if price is not None and number(price) not in there]
    found += [f'"{name}" is not on the receipt.' for name in names if not squeeze(name) or squeeze(name) not in whole]
    return {'total': number(total) if total else None, 'items': [{'name': n, 'price': number(p)} for n, p in zip(names, prices)]}, found


def read(lines, prompt):
    """One question, one more try when the check finds a fault, then a person: `person` is true."""
    messages = [
        {'role': 'system', 'content': (Path(__file__).parent / 'prompts' / f'{prompt}.txt').read_text(encoding='utf-8')},
        {'role': 'user', 'content': '\n'.join(lines)},
    ]
    for tries in (1, 2):
        text = ask(messages)
        got, wrong = faults(text, lines)
        if not wrong:
            break
        messages += [{'role': 'assistant', 'content': text}, {'role': 'user', 'content': ' '.join(wrong) + ' Answer again.'}]
    return {**(got or {'total': None, 'items': []}), 'tries': tries, 'person': bool(wrong), 'faults': wrong}
