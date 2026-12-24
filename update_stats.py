#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""Update database stats

Script to read the database tarball and extract number of game transcripts
per game and drop them into JSON files for usage in endpoint badges.
"""
import argparse
import json
import tarfile
from collections import Counter
from pathlib import Path

from check_database import TRANSCRIPT

ROOT = Path(__file__).resolve().parent


def count_transcripts(database):
    """Return the number of transcripts per game."""
    counts = Counter()
    with tarfile.open(database, 'r:gz') as tf:
        for member in tf:
            match = TRANSCRIPT.fullmatch(member.name)
            if member.isfile() and match:
                counts[match['game']] += 1
    return counts


def write_badges(counts, folder):
    """Write one badge per game and remove badges of games without any."""
    if not counts:
        raise SystemExit('No transcripts found, badges left unchanged.')
    for file in folder.glob('*.json'):
        if file.stem not in counts:
            file.unlink()
    for game, num in counts.items():
        badge_data = {
            'schemaVersion': 1,
            'label': f'{game} transcripts',
            'message': str(num),
            'color': 'blue'
        }
        with open(folder / f'{game}.json', 'w', encoding='utf-8') as f:
            json.dump(badge_data, f, indent=2)


def main():
    parser = argparse.ArgumentParser(description='Update the badge counts.')
    parser.add_argument('database', nargs='?',
                        default=ROOT / 'database.tar.gz')
    args = parser.parse_args()
    write_badges(count_transcripts(args.database), ROOT / 'badges')


if __name__ == '__main__':
    main()
