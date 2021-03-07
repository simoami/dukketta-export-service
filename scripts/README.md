# Export-Service
This is a stand-alone program to export report data to csv/xlsx files for use by other programs.

The goal of this project is:
- Generate CSV or XLSX files for a given dukketta project.
- No dependency on database access
- Direct internal authentication.

## Command Line Options

### Program Options
--env       Specify the environment to contact: prod (default), or dev<br>
--debug     Produce separate files for debugging.

### Source Options
--client        Specify the dukketta client code: dukketta (default)<br>
--project_id    Specify the Project Id (uuid4) [Required]

### Output Options
--csv   Produce a CSV output file
--xls   Produce a XLSX output file

--no_zero   Suppress zero value records from the output

### Authentication Options
--token     dukketta authentication token
#### or
--email Email to use for authentication

--password  Password to use for authentication will prompt if not supplied

## Running locally

1. Clone the repo, cd into its top-level directory, and create a virtual environment:
    ```bash
    virtualenv -p python3 .virtualenv
    ```

 1. Activate the virtual environment and make sure the requirements are up to date:
    ```bash
    source .virtualenv/bin/activate
    pip install -r requirements.txt
    ```

## Sample Command

```
python3 export_report.py --client dukketta --project_id <project-id> --xls --token <api-token>
````
