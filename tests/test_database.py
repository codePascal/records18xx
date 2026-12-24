import io
import json
import tarfile
import tempfile
import unittest
from pathlib import Path

from check_database import check
from update_stats import count_transcripts, write_badges

GAME = ('-- 2025-01-01 --\r\n[10:00] Ann bids $5\r\n-- 2025-01-02 --\r\n'
        '[11:00] -- Game over: Ann ($1,200), Bob (x) ($-5) --')


class DatabaseTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)

    def build(self, *files):
        path = self.tmp / 'database.tar.gz'
        with tarfile.open(path, 'w:gz') as tf:
            for name, text in files:
                data = text if isinstance(text, bytes) else text.encode()
                info = tarfile.TarInfo(name)
                info.size = len(data)
                tf.addfile(info, io.BytesIO(data))
        return path

    def test_index_row(self):
        rows, errors, warnings = check(
            self.build(('./1830/1830_1/1830_1.txt', GAME)))
        self.assertEqual((errors, warnings), ([], []))
        self.assertEqual(rows, [{
            'game': '1830', 'id': 1, 'start_date': '2025-01-01',
            'end_date': '2025-01-02', 'players': 2, 'optional_rules': 0,
            'ended_manually': 0, 'game_over': 1, 'bytes': len(GAME)}])

    def test_errors(self):
        name = '1830/1830_1/1830_1.txt'
        cases = {
            'email address': [(name, GAME + ' ann@mail.example.com')],
            'UTF-8': [(name, b'\xff')],
            'empty': [(name, '\r\n')],
            'duplicate': [(name, GAME), ('./' + name, GAME)],
            'unexpected entry': [('1817/1830_1/1830_1.txt', GAME)],
            'no transcripts': [],
        }
        for expected, files in cases.items():
            with self.subTest(expected):
                errors = check(self.build(*files))[1]
                self.assertTrue(any(expected in e for e in errors), errors)
                self.assertNotIn('ann@', ' '.join(errors))

    def test_incomplete_game_is_only_a_warning(self):
        _, errors, warnings = check(
            self.build(('1830/1830_1/1830_1.txt', '[10:00] Ann passes')))
        self.assertEqual(errors, [])
        self.assertEqual(len(warnings), 2)

    def test_badges(self):
        (self.tmp / '1889.json').write_text('{}')
        for prefix in ('', './'):
            with self.subTest(prefix=prefix):
                counts = count_transcripts(self.build(
                    (f'{prefix}1830/1830_1/1830_1.txt', GAME),
                    (f'{prefix}1830/1830_2/1830_2.txt', GAME)))
                write_badges(counts, self.tmp)
                badges = list(self.tmp.glob('*.json'))
                self.assertEqual([b.name for b in badges], ['1830.json'])
                self.assertEqual(
                    json.loads(badges[0].read_text())['message'], '2')


if __name__ == '__main__':
    unittest.main()
