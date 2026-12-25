import json
import unittest
from unittest import mock

import model
from person import answer
from prepare import lines, number
from rules import read
from score import score

RECEIPT = ['2 Choco Devil 63,636', 'SubTotal: 63,636', 'Total: 70.000', 'Cash 100.000']
GOOD = json.dumps({'items': [{'name': 'Choco Devil', 'price': '63,636'}], 'total': '70.000'})


def word(text, x, y, tilt=0.0):
    return {'text': text, 'quad': {'x1': x, 'x2': x + 100, 'x3': x + 100, 'x4': x, 'y1': y + tilt * x, 'y2': y + tilt * (x + 100), 'y3': y + 20 + tilt * (x + 100), 'y4': y + 20 + tilt * x}}


class All(unittest.TestCase):
    def test_a_tilted_photo_keeps_name_and_amount_together(self):
        for tilt in (0, 0.08, -0.08):
            words = [word('16,500', 500, 0, tilt), word('13,000', 500, 30, tilt), word('TART', 0, 30, tilt), word('CAKE', 0, 0, tilt)]
            self.assertEqual(lines(words), ['CAKE 16,500', 'TART 13,000'])

    def test_one_amount_in_many_spellings(self):
        self.assertEqual({number(text) for text in ('45.500', 'Rp 45,500', '@45500', '45,500.00', '45 500')}, {45500})
        self.assertIsNone(number('free'))

    def test_the_rules(self):
        self.assertEqual(read(RECEIPT), {'total': 70000, 'items': [{'name': 'Choco Devil', 'price': 63636}]})
        self.assertEqual(read(['A tea 5.000', 'Subtotal 5.000', 'TOTAL', '5.500', 'Cash 6.000'])['total'], 5500)

    def test_the_score_counts_what_is_made_up(self):
        truth = {'total': 70000, 'items': [{'name': 'Choco Devil', 'price': 63636}]}
        got = {'total': 70000, 'items': [{'name': 'CHOCO DEVIL', 'price': 63636}, {'name': 'Tea', 'price': 1}]}
        self.assertEqual(score(got, truth), {'total right': True, 'total wrong': False, 'total missing': False, 'right': 1, 'missed': 0, 'wrong': 1, 'whole': False})
        self.assertTrue(score({**got, 'total': None}, truth)['total missing'])
        self.assertTrue(score({**got, 'total': 1}, truth)['total wrong'])

    def test_a_made_up_answer_is_asked_again_and_then_goes_to_a_person(self):
        self.assertEqual(model.faults(GOOD, RECEIPT)[1], [])
        amount, name = GOOD.replace('70.000', '71.000'), GOOD.replace('Devil', 'Angel')
        for bad in (amount, name, 'no JSON', '{"items": 3}'):
            with mock.patch.object(model, 'ask', side_effect=[bad, GOOD]):
                got = model.read(RECEIPT, '1')
                self.assertEqual((got['tries'], got['person'], got['total']), (2, False, 70000))
            with mock.patch.object(model, 'ask', side_effect=[bad, bad]) as ask:
                self.assertTrue(model.read(RECEIPT, '1')['person'])
                self.assertEqual(ask.call_count, 2)

    def test_a_person_looks_when_the_two_disagree_or_the_check_complains(self):
        def got(total, whole, person=False, name='Tea'):
            return {'total': total, 'items': [{'name': name, 'price': 5}], 'person': person, 'score': {'whole': whole}}

        rules = [got(5, True), got(5, False), got(5, True), got(5, True), got(5, True)]
        other = [got(5, True, name='TEA'), got(5, False), got(6, False), got(5, True, person=True), got(5, False, name='Tee')]
        self.assertEqual(list(answer({'rules': rules, 'model': other}).values()), [5, 2, 1, 3, 3, 1])


if __name__ == '__main__':
    unittest.main()
