import logging
from io import StringIO
from pyms.constants import LOGGER_NAME
import csv

logger = logging.getLogger(LOGGER_NAME)


class CSVService:

    def get_report(self, json_data: dict):
        io = StringIO()
        rows = flatten_data(json_data)
        writer = csv.writer(io)
        writer.writerows(rows)
        return io.getvalue()


def flatten_data(data):
    report_data = data.get('report').get('data')
    headers = build_headers(data)
    rows = [headers]
    for row in report_data:
        flatten_row(row, None, rows)
    return rows


def build_headers(data):
    data_labels = data.get('report').get('dataLabels')
    headers = [
        'Category',
        'Account'
    ]
    for label in data_labels:
        headers.append(label)
    return headers


def flatten_row(row: dict, category: str, rows: list):
    category = category or row.get('title')
    title = row.get('title') or row.get('name')
    total = row.get('total')
    total_label = row.get('totalLabel')
    items = row.get('flows') or row.get('items')
    totals_in_header = total and not total_label and total
    totals_in_footer = total and not totals_in_header
    # add totals header
    if totals_in_header:
        add_row(category, title, total, rows)
    # add items or flows
    if items:
        for item in items:
            flatten_row(item, category, rows)
    # add totals footer
    if totals_in_footer:
        add_row(category, total_label, total, rows)


def add_row(category: str, title: str, values: list, rows: list):
    row = [category, title]
    row.extend(values)
    rows.append(row)
