import logging
from datetime import datetime
from io import StringIO
from pyms.constants import LOGGER_NAME
import csv

logger = logging.getLogger(LOGGER_NAME)
indent = 4

row_types = {
    'category': 'Category',
    'section': 'Subcategory',
    'item': 'Account',
    'total': 'Total',
    'entity': 'Entity',
    'group': 'Group',
    'inflow': 'Flow',
    'outflow': 'Flow',
    'loan': 'Flow',
    # other weird cases
    'subcategory': 'Subcategory',
    'flow': 'Flow'
}

flow_types = {
    'inflow': 'Income',
    'outflow': 'Expense',
    'loan': 'Loan',
}

types_with_id = ['entity', 'group', 'inflow', 'outflow', 'loan']

periods = {
    'yearly': 'Yearly',
    'quarterly': 'Quarterly',
    'monthly': 'Monthly',
}


class CSVService:

    def get_report(self, json_data: dict, include_meta: bool):
        io = StringIO()
        rows = build_report(json_data, include_meta)
        writer = csv.writer(io, quoting=csv.QUOTE_NONNUMERIC)
        writer.writerows(rows)
        return io.getvalue()


def build_report(data: dict, include_meta: bool = True):
    report_data = data.get('report').get('data')
    csv_rows = []
    header = build_header(data)
    if include_meta:
        meta = build_meta(data)
        csv_rows.extend(meta)
    csv_rows.extend(header)
    for row in report_data:
        flatten_row(row, '', csv_rows)
    return csv_rows


def build_meta(data: dict):
    raw_date = data.get('report').get('date')
    date_formatted = datetime.fromisoformat(raw_date)
    period = data.get('report').get('period')
    project = data.get('report').get('name')
    report_name = data.get('report').get('reportName')
    data_labels = data.get('report').get('dataLabels')
    meta = [
        [''],
        ['Project Name', project],
        ['Report', report_name],
        ['Period', f"{periods.get(period, 'Monthly')} ({data_labels[0]} — {data_labels[-1]})"],
        ['Generated on', date_formatted.strftime('%B %d, %Y %I:%M:%S %p')],
        ['']
    ]
    return meta


def build_header(data):
    data_labels = data.get('report').get('dataLabels')
    headers = [
        'Account',
        'Category',
        'Type',
        'ID',
        'Flow Type'
    ]
    for label in data_labels:
        headers.append(label)
    return [headers]


def flatten_row(row: dict, category: str, csv_rows: list, depth: int = 0):
    category = category or row.get('title')
    title = row.get('title') or row.get('name')
    row_type = row.get('type')
    flow_type = row_type if row.get('groupId') else ''
    id = row.get('id') if row_type in types_with_id else ''
    total = row.get('total')
    total_label = row.get('totalLabel')
    items = row.get('flows') or row.get('items')
    totals_in_header = total and not total_label and row_type not in ['category', 'subcategory']
    totals_in_footer = total and not totals_in_header
    # add totals header
    if title:
        add_row(id, category, title, row_type, flow_type, total if totals_in_header else ['']*len(total), depth, csv_rows)
    # add items or flows
    if items:
        for item in items:
            flatten_row(item, category, csv_rows, depth + 1)
    # add totals footer
    if total_label:
        add_row('', category, total_label, 'total', '', total if totals_in_footer else ['']*len(total), depth, csv_rows)


def add_row(id: str, category: str, title: str, row_type: str, flow_type: str, values: list, depth: int, csv_rows: list):
    row = [(' ' * (indent*depth)) + title, category, row_types.get(row_type, row_type.capitalize()), id, flow_types.get(flow_type, flow_type.capitalize())]
    row.extend(values)
    csv_rows.append(row)
