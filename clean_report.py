"""Run: python clean_report.py cleaning-sample.csv --output reports"""
import argparse
import csv
import re
from datetime import date, datetime, timezone
from decimal import Decimal
from pathlib import Path
from html import escape

def clean_report(source, output):
    accepted, audit, seen = [], [], set()
    counts = dict(input=0, rejected=0, duplicates=0, normalized=0)
    with open(source, encoding='utf-8-sig', newline='') as stream:
        reader = csv.DictReader(stream)
        required = ['order_id', 'date', 'category', 'revenue']
        if not set(required).issubset(reader.fieldnames or []):
            raise ValueError('Required headers: ' + ','.join(required))
        for line, row in enumerate(reader, 2):
            counts['input'] += 1
            original = [row.get(k) or '' for k in required]
            identifier, raw_date, category, amount = [v.strip() for v in original]
            cleaned_date = raw_date.replace('/', '-')
            category = ' '.join(category.lower().split()) or 'unspecified'
            amount = re.sub(r'^\$', '', amount).replace(',', '')
            issues = []
            if not identifier:
                issues.append('Missing order ID')
            try:
                if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', cleaned_date):
                    raise ValueError()
                date.fromisoformat(cleaned_date)
            except ValueError:
                issues.append('Invalid or missing date')
            if not re.fullmatch(r'\d+(\.\d{1,2})?', amount):
                issues.append('Invalid or missing revenue')
            if issues:
                counts['rejected'] += 1
                audit.append((line, 'Rejected', '; '.join(issues)))
                continue
            key = (identifier, cleaned_date, category, Decimal(amount))
            if key in seen:
                counts['duplicates'] += 1
                audit.append((line, 'Duplicate removed', 'Exact match after normalization'))
                continue
            seen.add(key)
            accepted.append(key)
            if [identifier, cleaned_date, category, amount] != original:
                counts['normalized'] += 1
                audit.append((line, 'Normalized', 'Whitespace, category, date or amount standardized'))
    accepted.sort(key=lambda r: r[1])
    destination = Path(output)
    destination.mkdir(parents=True, exist_ok=True)
    with (destination / 'cleaned.csv').open('w', encoding='utf-8', newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(required)
        for row in accepted:
            writer.writerow([("'" + str(v)) if str(v).startswith(('=', '+', '-', '@')) else v for v in row])
    totals = {}
    for _, _, category, amount in accepted:
        totals[category] = totals.get(category, Decimal(0)) + amount
    maximum = max([Decimal(1), *totals.values()])
    bars = ''.join(f'<p>{escape(k)}: ${v:.2f}</p><div style="background:#a8efc5;height:18px;width:{float(v/maximum)*100:.2f}%"></div>' for k,v in sorted(totals.items()))
    trail = ''.join(f'<p>Row {line}: {escape(action)} — {escape(detail)}</p>' for line,action,detail in audit)
    html = f'<!doctype html><html><head><meta charset="utf-8"><title>THRINEX Cleaning Report</title><style>body{{font:16px system-ui;max-width:1000px;margin:40px auto;padding:20px}}</style></head><body><h1>THRINEX Cleaning Report</h1><p>{escape(str(source))} · {datetime.now(timezone.utc).isoformat()}</p><p>{escape(str(counts))}; accepted: {len(accepted)}</p><h2>Revenue by category</h2>{bars}<h2>Audit trail</h2>{trail}</body></html>'
    (destination / 'report.html').write_text(html, encoding='utf-8')
    return counts, len(accepted)

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Clean sales data and generate an HTML report')
    parser.add_argument('csv')
    parser.add_argument('--output', default='reports')
    args = parser.parse_args()
    print(clean_report(args.csv, args.output))
