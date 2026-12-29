"""Run with python -m unittest from the project root."""
import csv
import unittest
from pathlib import Path

from bom_queue import group


class QueueTests(unittest.TestCase):
    def test_replay(self):
        reports = Path(__file__).parent / 'practical' / 'results'
        with (reports / 'Positions.csv').open(encoding='utf8', newline='') as f:
            rows = group(csv.DictReader(f))
        self.assertEqual(sum(row['quantity'] for row in rows), 292)
        self.assertTrue(all(row['release'] == 'BLOCKED' for row in rows))
        with (reports / 'Queue.csv').open(encoding='utf8', newline='') as f:
            self.assertEqual(list(csv.DictReader(f)), [
                dict(row, quantity=str(row['quantity'])) for row in rows
            ])

    def test_duplicate_reference(self):
        row = dict(board='board', ref='TP1', status='EXCLUDE')
        with self.assertRaises(ValueError):
            group([row, row])

    def test_same_part_and_missing_source(self):
        row = dict(board='board', ref='R1', status='SCREEN', original='ABC',
                   candidate='abc', reason='Check power', source='',
                   footprint='0603', value='1k')
        self.assertEqual(group([row])[0]['status'], 'SEARCH')
        self.assertEqual(group([dict(row, candidate='XYZ')])[0]['status'], 'REVIEW')
