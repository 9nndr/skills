"""Compare date predicates and their SQLite plans in a fictional in-memory fixture."""

import argparse
from contextlib import closing
from datetime import date, timedelta
import json
import sqlite3


FIRST_DAY = date(2025, 1, 1)
TARGET_DAY = date(2025, 1, 9)
DAYS = 30
EVENTS_PER_DAY = 100
INDEX = 'event_created_idx'


def timestamp(day, minute=0):
    return f'{day.isoformat()}T{minute // 60:02d}:{minute % 60:02d}:00Z'


def fixture(connection):
    connection.execute('CREATE TABLE event (id INTEGER PRIMARY KEY, created_at TEXT NOT NULL)')
    connection.executemany('INSERT INTO event (created_at) VALUES (?)', [
        (timestamp(FIRST_DAY + timedelta(days=day), minute),)
        for day in range(DAYS) for minute in range(EVENTS_PER_DAY)
    ])


def observe(connection, sql, parameters, expected_access):
    ids = sorted(row[0] for row in connection.execute(sql, parameters))
    plan = [row[3] for row in connection.execute('EXPLAIN QUERY PLAN ' + sql, parameters)]
    if len(plan) != 1 or not plan[0].startswith(f'{expected_access} '):
        raise RuntimeError(f'expected {expected_access} for this SQLite fixture, observed {plan}')
    if expected_access == 'SEARCH' and INDEX not in plan[0].split():
        raise RuntimeError(f'expected plan to use {INDEX}, observed {plan}')
    return ids, {'access': expected_access, 'plan': plan, 'selected_rows': len(ids)}


def compare(connection):
    date_function = 'SELECT id FROM event WHERE date(created_at) = ?'
    interval = 'SELECT id FROM event WHERE created_at >= ? AND created_at < ?'
    date_args = (TARGET_DAY.isoformat(),)
    interval_args = (timestamp(TARGET_DAY), timestamp(TARGET_DAY + timedelta(days=1)))
    first = (TARGET_DAY - FIRST_DAY).days * EVENTS_PER_DAY + 1
    expected_ids = list(range(first, first + EVENTS_PER_DAY))
    results = {}
    for phase in ('without_index', 'with_index'):
        if phase == 'with_index':
            connection.execute(f'CREATE INDEX {INDEX} ON event (created_at)')
        interval_access = 'SEARCH' if phase == 'with_index' else 'SCAN'
        date_ids, date_report = observe(connection, date_function, date_args, 'SCAN')
        interval_ids, interval_report = observe(connection, interval, interval_args, interval_access)
        if date_ids != expected_ids or interval_ids != expected_ids:
            raise RuntimeError(f'result IDs differ from the expected target day in {phase}')
        results[phase] = {'date_function': date_report, 'half_open_interval': interval_report}
    return results


def run_example():
    with closing(sqlite3.connect(':memory:')) as connection:
        fixture(connection)
        results = compare(connection)
    return {
        'sqlite_version': sqlite3.sqlite_version,
        'fixture_rows': DAYS * EVENTS_PER_DAY,
        'target_date': TARGET_DAY.isoformat(),
        'same_result_ids': True,
        **results,
    }


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    print(json.dumps(run_example(), indent=2))


if __name__ == '__main__':
    main()
