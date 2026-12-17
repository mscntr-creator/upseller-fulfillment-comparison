import csv
import sys
from collections import defaultdict


def read(path):
    totals = defaultdict(int)
    keys = set()
    with open(path, encoding='utf-8-sig', newline='') as f:
        rows = csv.DictReader(f, delimiter=';')
        if rows.fieldnames != ['box', 'sku', 'quantity']:
            raise ValueError(f'{path}: ожидаются колонки box;sku;quantity')
        for line, row in enumerate(rows, 2):
            if None in row or not all(row.values()):
                raise ValueError(f'{path}:{line}: неполная строка')
            box, sku = row['box'].strip(), row['sku'].strip()
            q = row['quantity'].strip()
            if not box or not sku or not q.isascii() or not q.isdigit() or int(q) <= 0:
                raise ValueError(f'{path}:{line}: неверный идентификатор или количество')
            if (box, sku) in keys:
                raise ValueError(f'{path}:{line}: дубль пары короб/товар {box}/{sku}')
            keys.add((box, sku))
            totals[sku] += int(q)
    if not keys:
        raise ValueError(f'{path}: нет строк')
    return totals


def compare(before, after):
    return {sku: after.get(sku, 0) - before.get(sku, 0)
            for sku in sorted(before.keys() | after.keys())}


def main(args):
    if len(args) != 2:
        print('Использование: python3 check.py before.csv after.csv', file=sys.stderr)
        return 2
    try:
        before, after = map(read, args)
    except (OSError, UnicodeError, csv.Error, ValueError) as exc:
        print(f'Ошибка: {exc}', file=sys.stderr)
        return 2
    diff = compare(before, after)
    for sku, delta in diff.items():
        print(f'{sku}: до {before.get(sku, 0)}, после {after.get(sku, 0)}, разница {delta:+d}')
    print(f'Всего: до {sum(before.values())}, после {sum(after.values())}')
    print('Расхождения: проверьте состав и повторно пересчитайте.' if any(diff.values()) else 'Количества по товарам совпадают.')
    return int(any(diff.values()))


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
