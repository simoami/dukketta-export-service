from pyms.flask.app import Microservice

from src.middleware import RequestIdMiddleware


class ExportService(Microservice):
    pass


def create_app():
    """Initialize the Flask app, register blueprints and intialize all libraries like Swagger, database, the trace system...
    return the app and the database objects.
    :return:
    """
    ms = ExportService(path=__file__)
    flask_app = ms.create_app()

    RequestIdMiddleware(flask_app)
    return flask_app
