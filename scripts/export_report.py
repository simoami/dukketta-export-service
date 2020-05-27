# Generate Report Data to CSV and Excel

# json
import objectpath
import json

# Data handling
import pandas as pd

# Api Access
import requests

# base
import re
import os
import sys
import argparse
import contextlib
import dateutil
import dateutil.parser
from dateutil.relativedelta import relativedelta


# Utility Functions
def save_json_to_file(report_type, json_data):
    save_file = report_type + '.json'

    with contextlib.suppress(FileNotFoundError):
        os.remove(save_file)

    with open(save_file, 'w') as resultFile:
        json.dump(json_data, resultFile)


def clean_string(input_string):
    if input_string is None:
        return input_string
    new_str = input_string.replace(u"\u2018", "'").replace(u"\u2019", "'")
    new_str = new_str.replace('\t', ' ').replace('\n', '')
    return new_str


def valid_email(email):
    regex = '^\w+([\.-]?\w+)*@\w+([\.-]?\w+)*(\.\w{2,3})+$'

    if re.search(regex, email):
            return True
    else:
            return False

        # API Functions


def get_auth_token(url_base, email, password):

    api_endpoint = f'{url_base}auth/login'
    token_request_json = json.dumps({'email': email, 'password': password})

    request_headers = {'Content-Type': 'application/json'}
    response = requests.post(url=api_endpoint, data=token_request_json, headers=request_headers)

    response_json = response.json()
    token_string = response_json["token"].encode("ascii", "ignore")

    return token_string.decode()


def get_project_structure(token, proj_id):
    global api_url_base

    request_headers = {'Authorization': 'Bearer {0}'.format(token)}
    api_url = '{0}projects/{1}?include=entities.groups.flows'.format(api_url_base, proj_id)

    print(api_url)

    json_data = json.loads('{}')
    response = requests.get(api_url, headers=request_headers)

    if response.status_code == 200:
        print("Got Valid Project Structure Response for {0}".format(proj_id))
        json_data = json.loads(response.content.decode('utf-8'))
    else:
        print("Error Getting Project Structure {0} Response: {1}".format(proj_id, response.status_code))

    return json_data


def project_report_request(token, report_type, project_id, resolution_period):
    global api_url_base

    request_headers = {'Authorization': 'Bearer {0}'.format(token)}
    api_url = '{0}reports/{1}/project/{2}/data?period={3}&scope={4}&minYears={5}'.format(api_url_base, report_type, project_id,
                                                                                    resolution_period, '', 0)

    response = requests.get(api_url, headers=request_headers)

    if response.status_code == 200:
        print("Got Valid {0} Response".format(report_type))
        json_data = json.loads(response.content.decode('utf-8'))
    else:
        json_data = json.loads('{}')
        print("Error {0} Response: {1}".format(report_type, response.status_code))

    return json_data


def get_project(project_json):

    tree = objectpath.Tree(project_json)
    the_project = tree.execute('$.project')

    project = {
        "projectId": the_project['id'],
        "organizationId": the_project['organizationId'],
        "name": the_project['name'],
        "description": the_project['description'],
        "startPeriod": the_project['startPeriod'],
        "currency": the_project['currency'],
        "forecastYears": the_project['forecastYears'],
        "fiscalStartMonth": the_project['fiscalStartMonth'],
        "createdAt": the_project['createdAt'],
        "updatedAt": the_project['updatedAt'],
        "sortOrder": the_project['sortOrder']
    }
    return project


def get_entities(project_json):

    entities = {}

    tree = objectpath.Tree(project_json)
    the_entities = tree.execute('$.project..entities')

    for e in the_entities:
        if len(e) == 0:
            continue

        eid = e['id']
        entity = {
            "id": eid,
            "name": e['name'],
            "description": e['description'],
            "createdAt": e['createdAt'],
            "updatedAt": e['updatedAt'],
            "sortOrder": e['sortOrder']
        }
        # print('Entity: ', entity)
        entities[eid] = entity

    return entities


def get_groups(project_json):

    groups = {}

    tree = objectpath.Tree(project_json)
    the_groups = tree.execute('$.project..groups')

    for g in the_groups:
        if len(g) == 0:
            continue

        gid = g['id']
        group = {
            "id": gid,
            "name": g['name'],
            "description": g['description'],
            "entityId": g['entityId']
        }
        # print('group: ', group)
        groups[gid] = group

    return groups


def get_flows(project_json):

    flows = {}

    tree = objectpath.Tree(project_json)
    the_flows = tree.execute('$.project..flows')

    for f in the_flows:
        if len(f) == 0:
            continue

        fid = f["id"]

        flow = {
            "id": f['id'],
            "name": f['name'],  # Flow Name is modified by the reporting engine for principal/interest/load suffixes
            "description": f['description'],
            "type": f['type'],
            "startOffset": f['startOffset'],
            "disabled": f['disabled'],
            "groupId": f['groupId']
            # These are for the FLOW not the report and are probably not what you want.
            # "cashFlow": f['cashFlow'],
            # "profitLoss": f["profitLoss"],
            # "profitLossSubcategory": f["profitLossSubcategory"],
            # "balanceSheet": f["balanceSheet"],
            # "balanceSheetSubcategory": f["balanceSheetSubcategory"]
        }
        flows[fid] = flow

    return flows


def pivot_report_df(json_data, report_type, project_info, project_entities, project_groups, project_flows):

    result = []
    tree = objectpath.Tree(json_data)
    periods = tree.execute('$.report.dataLabels')

    # Project Level Info.
    project_name = project_info['name']
    project_start_date = dateutil.parser.parse(project_info['startPeriod'])
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

    # print("Begin Unified Pivot Report DF")

    # TODO: Pull out search string(s) to a variables to collapse the multiple "Ifs"
    if report_type == 'balanceSheet':
        categories = tree.execute('$..*[@.type is "category" and @.id is not "liabilities-equity"]')
    else:
        categories = tree.execute('$.report.data[@.type is "category"]')

    for c in categories:
        # print("Categories: ", c['id'], ' ', c['title'], ' ', c['type'])
        reporting_cat = c['id']

        if report_type == 'balanceSheet':
            sections = tree.execute(f'$..*[@.type is "category" and @.id is "{reporting_cat}"]..items[@.type is "item"]')
        else:
            sections = tree.execute(f'$.report.data[@.type is "category" and @.id is "{reporting_cat}"]..items[@.type is "item"]')

        for s in sections:
            # print("Section:", s['id'], ' ', s['title'], ' ', s['type'])
            reporting_sub = s['id']

            if report_type == 'balanceSheet':
                flows = tree.execute(
                    f'$..*[@.type is "category" and @.id is "{reporting_cat}"]..items[@.type is "item" and @.id is "{reporting_sub}"]..flows')
            else:
                flows = tree.execute(
                    f'$.report.data[@.type is "category" and @.id is "{reporting_cat}"]..items[@.type is "item" and @.id is "{reporting_sub}"]..flows')

            for f in flows:
                flow_id = f['id']
                flow_values = f['total']
                flow_type = f['type']
                this_flow_name = f['name']  # This one should be used instead of what is in project_flows!
                flow_name = clean_string(this_flow_name)

                # print(flow_id, ' ', this_flow_name, ' ', f['type'], ' ', reporting_cat, ' ', reporting_sub)

                # Needed from project_structure->flow: start_offset, groupId, Description
                flow_info = project_flows[flow_id]
                start_offset = flow_info['startOffset']
                group_id = flow_info['groupId']

                # TODO: Tag processing. (ncais, location, tenor) = extract_description(flow.description)
                flow_desc = clean_string(flow_info['description'])

                # Compute Start Date.
                flow_start_date = project_start_date + relativedelta(months=+ start_offset)

                group = project_groups[group_id]
                group_name = clean_string(group['name'])

                entity = project_entities[group['entityId']]
                entity_name = clean_string(entity['name'])

                p = 0
                for period in periods:
                    labels = period.split(" ", 2)
                    month_name = labels[0]
                    year = labels[1]
                    month_num = months.index(month_name) + 1
                    flow_val = flow_values[p]

                    record = {
                        "Type": report_type,
                        "Project": project_name,
                        "Entity": entity_name,
                        "Group": group_name,
                        "Flow_Name": flow_name,
                        "Flow_Description": flow_desc,
                        "Flow_Type": flow_type,
                        "Reporting_Category": reporting_cat,
                        "Reporting_SubCategory": reporting_sub,
                        "StartDate": str(flow_start_date),
                        "Month": month_name,
                        "Month_Num": month_num,
                        "Year": year,
                        "Amount": flow_val
                    }

                    result.append(record)
                    p += 1

        df = pd.DataFrame(result, columns=("Type", "Project", "Entity", "Group",
                                           "Flow_Name", "Flow_Description", "Flow_Type",
                                           "Reporting_Category", "Reporting_SubCategory",
                                           "StartDate", "Month", "Month_Num", "Year", "Amount"))

    return df


### Main Program ###

parser = argparse.ArgumentParser(description="Dukketta Data Export")
parser.add_argument("--env",
                    type=str,
                    choices=["prod", "dev"],
                    default='prod',
                    help="Specify Environment: prod (default), or dev")

parser.add_argument("--client",
                    type=str,
                    default='dukketta',
                    help="Specify Client: dukketta (default)")

parser.add_argument("--project_id",
                    type=str,
                    default=None,
                    required=True,
                    help="Specify Project Id")

parser.add_argument("--csv",
                    action='store_true',
                    help="Produce CSV output file")

parser.add_argument("--xls",
                    action='store_true',
                    help="Produce XLSX output file")

parser.add_argument("--no_zero",
                    action='store_true',
                    help="Produce output file")

parser.add_argument('--debug',
                    action='store_true',
                    help="Produce separate output files for debugging.")

arg_group = parser.add_mutually_exclusive_group()
arg_group.add_argument("--token",
                    type=str,
                    default='',
                    help="Supply authentication token")

arg_group.add_argument("--email",
                    type=str,
                    default=None,
                    help="Email to use for authentication")

parser.add_argument("--password",
                    type=str,
                    default='',
                    help="Password to use for authentication will prompt if not supplied.")

args = parser.parse_args()

# Output directory
outdir = './out/'

# Build Correct API Endpoint
if args.env == 'dev':
    url_domain = 'dev-dukketta.com'
else:
    url_domain = 'dukketta.com'

api_url_base = f'https://{args.client}.{url_domain}/api/v1/'

project_id = args.project_id


if len(args.token) > 200:
    auth_token = args.token
else:
    # No token provide, login and get one.
    if valid_email(args.email):
        login_email = args.email

    if len(args.password) > 0:
        login_password = args.password
    else:
        while True:
            try:
                login_password = input(f'Enter password for {login_email}:')
            except ValueError:
                print('Invalid Password. Try again.')
                continue
            else:
                break

    auth_token = get_auth_token(api_url_base, login_email, login_password)


# Get Project structure - Used for lookups and fields not in the report structure.
project_json = get_project_structure(auth_token, project_id)

# Extract Lookup Tables from project structure
project_info = get_project(project_json)
project_name = project_info['name'].replace(' ', '_')

project_entities = get_entities(project_json)
project_groups = get_groups(project_json)
project_flows = get_flows(project_json)

project_pl_data = project_report_request(auth_token, 'profitLoss', project_id, 'monthly')
if json.dumps(project_pl_data) == str('{}'):
    print('Unable to access project pl data')
    sys.exit()

pl_df = pivot_report_df(project_pl_data, 'profitLoss', project_info, project_entities, project_groups, project_flows)

project_cf_data = project_report_request(auth_token, 'cashFlow', project_id, 'monthly')
if json.dumps(project_cf_data) == str('{}'):
    print('Unable to access project cf data')
    sys.exit()

cf_df = pivot_report_df(project_cf_data, 'cashFlow', project_info, project_entities, project_groups, project_flows)

project_bs_data = project_report_request(auth_token, 'balanceSheet', project_id, 'monthly')
if json.dumps(project_bs_data) == str('{}'):
    print('Unable to access project bs data')
    sys.exit()

bs_df = pivot_report_df(project_bs_data, 'balanceSheet', project_info, project_entities, project_groups, project_flows)

# Generate Debug Files
if args.debug:
    if args.csv:
        # Generate separate CSV result files
        pl_df.to_csv(f'{outdir}{project_name}_pl.csv', index=False)
        cf_df.to_csv(f'{outdir}{project_name}_cf.csv', index=False)
        bs_df.to_csv(f'{outdir}{project_name}_bs.csv', index=False)

    if args.xls:
        # Generate data to separate sheets in a debug XLSX file
        debug_writer = pd.ExcelWriter(f'{outdir}{project_name}_debug.xlsx', engine='xlsxwriter')
        pl_df.to_excel(debug_writer, sheet_name='profitLoss', index=False)
        cf_df.to_excel(debug_writer, sheet_name='cashFlow', index=False)
        bs_df.to_excel(debug_writer, sheet_name='balanceSheet', index=False)
        debug_writer.save()

combined_data = pd.concat([pl_df, cf_df, bs_df], axis=0)

# Generate Export Files
if args.csv:
    csv_filename = f'{outdir}{project_name}.csv'
    with contextlib.suppress(FileNotFoundError):
        os.remove(csv_filename)

    combined_data.to_csv(csv_filename, index=False)

if args.xls:
    xls_filename = f'{outdir}{project_name}.xlsx'
    with contextlib.suppress(FileNotFoundError):
        os.remove(xls_filename)

    writer = pd.ExcelWriter(xls_filename, engine='xlsxwriter')
    combined_data.to_excel(writer, sheet_name='DukkettaData', index=False)
    writer.save()

    if args.no_zero:
        reduced_data = combined_data.copy(deep=True)
        reduced_data = reduced_data[reduced_data.Amount != 0]

        swriter = pd.ExcelWriter(f'{outdir}s_{xls_filename}', engine='xlsxwriter')
        reduced_data.to_excel(swriter, sheet_name='DukkettaData', index=False)
        swriter.save()

print('Report Export Complete')
