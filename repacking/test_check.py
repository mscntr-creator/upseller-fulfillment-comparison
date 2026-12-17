import tempfile
import unittest
from pathlib import Path
from check import read, compare


class RepackingTest(unittest.TestCase):
    def file(self, text):
        tmp = tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', delete=False)
        self.addCleanup(Path(tmp.name).unlink)
        with tmp:
            tmp.write('box;sku;quantity\n' + text)
        return tmp.name

    def test_example(self):
        root = Path(__file__).parent
        self.assertEqual(compare(read(root / 'before.csv'), read(root / 'after.csv')), {'A': 0, 'B': 0})

    def test_duplicate_rejected(self):
        with self.assertRaisesRegex(ValueError, 'дубль'):
            read(self.file('X;A;2\nX;A;2\n'))

    def test_loss(self):
        self.assertEqual(compare(read(self.file('X;A;3\n')), read(self.file('Y;A;2\n'))), {'A': -1})

    def test_equal_total_misgrading(self):
        before = read(self.file('X;A;8\nX;B;4\n'))
        after = read(self.file('Y;A;7\nY;B;5\n'))
        self.assertEqual(sum(before.values()), sum(after.values()))
        self.assertEqual(compare(before, after), {'A': -1, 'B': 1})

    def test_invalid_quantity(self):
        for value in ('0', '-1', '1.5', ''):
            with self.subTest(value=value), self.assertRaises(ValueError):
                read(self.file('X;A;' + value + '\n'))


if __name__ == '__main__':
    unittest.main()
