import connexion
from flask import jsonify, make_response
from src.services.csv_service import CSVService

csv_service = CSVService()


def get():
    if connexion.request.is_json:
        data = connexion.request.get_json()
        return jsonify(data)
    return jsonify({})


def post_pl_export(body, download: bool, include_meta: bool):
    filename = f'report-pl-project.csv'
    data = csv_service.get_report(body, include_meta)
    return get_output(filename, data, download)


def post_cf_export(body, download: bool, include_meta: bool):
    filename = f'report-cf-project.csv'
    data = csv_service.get_report(body, include_meta)
    return get_output(filename, data, download)


def post_bs_export(body, download: bool, include_meta: bool):
    filename = f'report-bs-project.csv'
    data = csv_service.get_report(body, include_meta)
    return get_output(filename, data, download)


def get_output(filename: str, data: str, download: bool):
    output = make_response(data)
    if download:
        output.headers["Content-Disposition"] = f"attachment; filename={filename}"
    output.headers["Content-type"] = "text/csv"
    return output
