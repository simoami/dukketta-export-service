# Dukketta Export Service

Report export service for Dukketta.

Dukketta is a financial forecasting SaaS. Users build a project for a company, model revenue, costs, financing and cash flows, and get P&L, balance sheet and cash-flow statements by month, quarter and year, with Excel export. Each customer organization is a tenant with its own members, roles and subdomain.

This service converts report data into Excel workbooks. `scripts/` has a CLI for bulk exports.

Stack: Python 3.9, Flask with connexion (PyMS scaffold), OpenAPI, health checks, metrics and tracing.

## Run locally

```
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py runserver
```

The service listens on `PORT` (default 8080); the API is at http://127.0.0.1:8080/api/ and Swagger UI at http://127.0.0.1:8080/api/doc/. Settings are in `config.yml`. With Docker:

```
docker build -t export-service . && docker run -p 8080:8080 export-service
```

Tests: `pip install -r requirements-tests.txt`, then `tox` or `pytest`.

## Repositories

| Repo | Role |
| --- | --- |
| [dukketta-ui](https://github.com/simoami/dukketta-ui) | React front end: projects, model editors, report views |
| [dukketta-data-service](https://github.com/simoami/dukketta-data-service) | Core API (Node, TypeScript, Fastify, Postgres): tenants, auth, projects, statements |
| [dukketta-reporting-service](https://github.com/simoami/dukketta-reporting-service) | Python calculation engine that turns models into financial statements |
| [dukketta-export-service](https://github.com/simoami/dukketta-export-service) | Python service that exports reports to Excel |
| [dukketta-api-server](https://github.com/simoami/dukketta-api-server) | First-generation API (LoopBack, MongoDB), replaced by data-service |
| [dukketta-api-testing](https://github.com/simoami/dukketta-api-testing) | Postman/Newman API test suites for the calculation engine |

```
browser -> dukketta-ui -> data-service (Postgres, Redis) -> reporting-service
                                                         -> export-service
```

## License

MIT. See [LICENSE](LICENSE).
