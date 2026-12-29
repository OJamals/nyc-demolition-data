"""Refresh aggregate tables from Land More Work with the standard library."""
import csv
import io
import json
import math
import re
from datetime import date, timedelta
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parent
SOURCE = 'https://landmorework.com/nyc-demolition-data.json'
BOROUGHS = {'Brooklyn', 'Bronx', 'Queens', 'Manhattan', 'Staten Island'}


def require(condition):
    if not condition:
        raise ValueError('Unexpected aggregate data. Retaining the previous release.')


def calendar(value):
    require(isinstance(value, str) and re.fullmatch('[0-9]{4}-[0-9]{2}-[0-9]{2}', value))
    return date.fromisoformat(value)


def counts(row, keys):
    result = [row[k] for k in keys]
    require(all(type(x) is int and 0 <= x <= 5000 for x in result))
    return result


def tables(d):
    require(d['schema_version'] == 1 and d['publisher'] == 'Land More Work')
    period = d['period']
    start, end = calendar(period['start']), calendar(period['end'])
    require((end-start).days == 27)
    require(calendar(period['previous_end']) == start - timedelta(days=1))
    require(calendar(period['previous_start']) == start - timedelta(days=28))
    updated = calendar(d['source_updated'])
    require(abs((end - updated).days) <= 7)
    current = d['boroughs']
    require(len(current) == 5 and {r['borough'] for r in current} == BOROUGHS)
    fields = ['filings', 'approvals', 'previous_filings', 'previous_approvals',
              'awaiting_permit', 'approved_awaiting_permit', 'business_names']
    borough = [['period_start', 'period_end', 'source_updated', 'borough', *fields]]
    for r in current:
        values = counts(r, fields)
        require(values[5] <= values[4] and values[6] <= values[4])
        borough.append([start, end, updated, r['borough'], *values])
    weekly = [['week_start', 'week_end', 'filings', 'approvals']]
    require(len(d['full_weeks']) == 8)
    sunday = end - timedelta(days=end.weekday()+1)
    for i, w in enumerate(d['full_weeks']):
        first, last = calendar(w['from']), calendar(w['to'])
        require(last == sunday - timedelta(weeks=i) and (last-first).days == 6)
        weekly.append([first, last, *counts(w, ['filings', 'approvals'])])

    timing = d['first_permit']
    first, last = calendar(timing['filed_from']), calendar(timing['filed_through'])
    require((last-first).days == 179 and (min(updated,end)-last).days == 91)
    rows = timing['groups']
    require(len(rows) == 6 and {r['name'] for r in rows} == BOROUGHS | {'All NYC'})
    keys = ['filings', 'by_30', 'by_60', 'by_90']
    permits = [['filed_from', 'filed_through', 'area', *keys, 'median_days_within_90']]
    for r in rows:
        total, d30, d60, d90 = counts(r, keys)
        require(d30 <= d60 <= d90 <= total)
        median = r['median_days']
        if d90:
            require(type(median) in (int, float) and math.isfinite(median) and 0 <= median <= 90)
        else:
            require(median is None)
        permits.append([first, last, r['name'], total, d30, d60, d90, median])
    city = next(r for r in rows if r['name'] == 'All NYC')
    for key in keys:
        require(sum(r[key] for r in rows if r['name'] != 'All NYC') == city[key])
    return {'boroughs.csv': borough, 'weeks.csv': weekly, 'first-permit.csv': permits}


STAT = 'https://landmorework.com/nyc-demolition-statistics'


def monthly(body):
    items = list(csv.reader(io.StringIO(body)))
    header = 'month,bronx,brooklyn,manhattan,queens,staten_island,nyc,as_of,report'.split(',')
    require(len(items) == 25 and items[0] == header)
    edition = items[-1][0]
    end = calendar(edition+'-01')
    stamp = calendar(items[-1][-2])
    require(30 <= (stamp-end).days < 180)
    link = STAT+'?edition='+edition
    rows = [header]
    for i, row in enumerate(items[1:]):
        require(len(row) == len(header))
        month = calendar(row[0]+'-01')
        require((end.year-month.year)*12 + end.month-month.month == 23-i)
        require(row[-2:] == [stamp.isoformat(),link])
        require(all(re.fullmatch('[0-9]{1,5}', n) for n in row[1:7]))
        nums = [int(n) for n in row[1:7]]
        require(sum(nums[:5]) == nums[5] and nums[5] > 0)
        rows.append([month.strftime('%Y-%m'), *nums, stamp, link])
    current = ROOT/'monthly.csv'
    if current.exists():
        previous = list(csv.reader(current.read_text().splitlines()))
        require(previous[-1][0] < edition or previous == items)
    name = end.strftime('%B %Y')
    total, prior = rows[-1][6], rows[-13][6]
    low = sum(r[6] for r in rows[1:13])
    high = sum(r[6] for r in rows[13:])
    line = (f'The [{name} edition]({link}) counted {total:,} initial full demolition filings across NYC, '
            f'compared with {prior:,} in the same month a year earlier. The latest 12 months had {high:,} '
            f'filings, compared with {low:,} in the preceding 12 months. An application alone cannot establish that work began.')
    return rows, line


def publication(result):
    req = Request(STAT+'.csv', headers={'User-Agent':'LandMoreWork-Data/1.0 (+https://landmorework.com/nyc-demolition-statistics)'})
    with urlopen(req, timeout=25) as response:
        require(response.url == STAT+'.csv' and response.headers.get_content_type() == 'text/csv')
        result['monthly.csv'], line = monthly(response.read(16000).decode('utf-8'))
    text, matches = re.subn(r'<!--edition-->.*?<!--/edition-->', '<!--edition-->\n'+line+'\n<!--/edition-->',
                            (ROOT/'README.md').read_text(), flags=re.S)
    require(matches == 1)
    return text


def main():
    request = Request(SOURCE, headers={'User-Agent': 'LandMoreWork-Data/1.0 (+https://landmorework.com/nyc-demolition-report)'})
    with urlopen(request, timeout=25) as response:
        require(response.url == SOURCE and response.headers.get_content_type() == 'application/json')
        result = tables(json.loads(response.read(65000)))
    text = publication(result)
    current = ROOT / 'boroughs.csv'
    if current.exists():
        with current.open(encoding='utf-8') as f:
            require(calendar(next(csv.DictReader(f))['period_end']) <= result['boroughs.csv'][1][1])
    for filename, records in result.items():
        with (ROOT / filename).open('w', encoding='utf-8', newline='') as f:
            csv.writer(f, lineterminator='\n').writerows(records)
        print(filename, len(records)-1, 'aggregate rows')
    (ROOT/'README.md').write_text(text, encoding='utf-8')


if __name__ == '__main__':
    main()
