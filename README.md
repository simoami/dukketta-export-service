# export-service
Export microservice to handle conversion of raw report inputs into exportable formats such as CSV, PDF and Excel.
This microservice stack is build on top of PyMS with internally uses Flask, connexion and Opentracing.
It also features the following:
- Externalized configuration
- Logging
- Health check
- Metrics
- Distributed tracing


## Installation

### Install with virtualenv
```bash
virtualenv --python=python[3.6|3.7|3.8] env
source env/bin/activate
pip install -r requirements.txt
```

### Install with pipenv
```bash
pip install pipenv
pipenv install
```

#### Advantages over plain pip and requirements.txt
[Pipenv](https://pipenv.readthedocs.io/en/latest/) generates two files: a `Pipfile`and a `Pipfile.lock`.
* `Pipfile`: Is a high level declaration of the dependencies of your project. It can contain "dev" dependencies (usually test related stuff) and "standard" dependencies which are the ones you'll need for your project to function
* `Pipfile.lock`: Is the "list" of all the dependencies your Pipfile has installed, along with their version and their hashes. This prevents two things: Conflicts between dependencies and installing a malicious module.

For a more in-depth explanation please refer to  the [official documentation](https://pipenv.readthedocs.io/en/latest/).

## Run the server
```bash
python manage.py runserver
```


## Check the result

Your default endpoints will be in this url:
```bash
http://127.0.0.1:8080/api/
```

This URL is set in your `config.yml`:

```yaml
pyms:
  config:
    DEBUG: false
    TESTING: false
    APP_NAME: export-service
    APPLICATION_ROOT : /api
```

You can acceded to a [swagger ui](https://swagger.io/tools/swagger-ui/) in the next url:
```bash
http://127.0.0.1:8080/api/doc/
```

This PATH is set in your `config.yml`:

```yaml
pyms:
  services:
    swagger:
      path: openapi
      file: api.spec.yaml
      url: /doc
```

Service scaffolding uses py-ms:
https://microservices-scaffold.readthedocs.io/en/latest/
Internal docs:


# Docker
You can dockerize this microservice wit this steps:
* Create and push the image

    docker build -t export-service -f Dockerfile .
* Run the image:

    docker run -d -p 8080:8080 export-service
