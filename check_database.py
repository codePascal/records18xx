#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Check the database tarball before it is released

Exits with status 1 if the tarball must not be published, e.g., because of
unexpected files or email addresses in a transcript. Email addresses are only
detected, never printed or modified: masking them is up to the scraper.

Optionally writes an index with one row per transcript.
"""
import argparse
import csv
import re
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# <game>/<game>_<id>/<game>_<id>.txt, with or without leading "./"
TRANSCRIPT = re.compile(
    r'(?:\./)?(?P<game>[^/]+)/(?P<name>(?P=game)_(?P<id>\d+))/(?P=name)\.txt'
)
EMAIL = re.compile(r'[\w.+-]+@[\w-]+(?:\.[\w-]+)*\.[^\W\d_]{2,}')
DATE = re.compile(r'^-- (\d{4}-\d{2}-\d{2}) --', re.MULTILINE)
GAME_OVER = re.compile(r'-- Game over: (.*) --')
SCORE = re.compile(r' \([^\d()]*[\d,]+\)(?=, |$)')

INDEX_FIELDS = [
    'game', 'id', 'start_date', 'end_date', 'players', 'optional_rules',
    'ended_manually', 'game_over', 'bytes'
]


def describe(match, data, text):
    """Summarise a transcript as index row, without any player names."""
    dates = DATE.findall(text)
    result = GAME_OVER.search(text)
    return {
        'game': match['game'],
        'id': int(match['id']),
        'start_date': min(dates, default=''),
        'end_date': max(dates, default=''),
        'players': len(SCORE.findall(result[1])) if result else '',
        'optional_rules': int('Optional rules used in this game' in text),
        'ended_manually': int('Game ended manually by' in text),
        'game_over': int(result is not None),
        'bytes': len(data),
    }


def check(database):
    """Return index rows, errors and warnings for a tarball."""
    rows, errors, warnings = [], [], []
    seen = set()
    with tarfile.open(database, 'r:gz') as tf:
        for member in tf:
            if member.isdir():
                continue
            match = TRANSCRIPT.fullmatch(member.name)
            if not member.isfile() or not match:
                errors.append(f'{member.name}: unexpected entry')
                continue
            name = match['name']
            if name in seen:
                errors.append(f'{name}: duplicate transcript')
                continue
            seen.add(name)

            data = tf.extractfile(member).read()
            try:
                text = data.decode('utf-8')
            except UnicodeDecodeError:
                errors.append(f'{name}: not valid UTF-8')
                continue
            if not text.strip():
                errors.append(f'{name}: empty transcript')
                continue
            if EMAIL.search(text):
                errors.append(f'{name}: contains an email address')

            row = describe(match, data, text)
            if not row['game_over']:
                warnings.append(f'{name}: no "Game over" line')
            if not row['start_date']:
                warnings.append(f'{name}: no date')
            rows.append(row)

    if not seen:
        errors.append('no transcripts found')
    rows.sort(key=lambda r: (r['game'], r['id']))
    return rows, errors, warnings


def main():
    parser = argparse.ArgumentParser(description='Check the database tarball.')
    parser.add_argument('database', nargs='?',
                        default=ROOT / 'database.tar.gz')
    parser.add_argument('--index', help='write an index to this CSV file')
    args = parser.parse_args()

    rows, errors, warnings = check(args.database)
    for warning in warnings:
        print(f'warning: {warning}')
    for error in errors:
        print(f'error: {error}')
    print(f'{len(rows)} transcripts, {len(errors)} errors, '
          f'{len(warnings)} warnings')
    if errors:
        return 1

    if args.index:
        with open(args.index, 'w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, INDEX_FIELDS, lineterminator='\n')
            writer.writeheader()
            writer.writerows(rows)
    return 0


if __name__ == '__main__':
    sys.exit(main())
