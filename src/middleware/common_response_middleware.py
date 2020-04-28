import logging
from flask import request, Response, json

logger = logging.getLogger('middleware.common_response_middleware')

class CommonResponseMiddleware(object):
    """
    Simple WSGI middleware
    """

    def __init__(self, app):
        self.app = app

        @app.after_request
        def middleware_handler(resp: Response):
            # req_id = request.headers.get('X-Request-ID', str(uuid.uuid4()))
            # resp.headers["X-Request-ID"] = req_id
            d = json.loads(resp.get_data())

            return resp


    # def __call__(self, environ, start_response):
    #     print('something you want done in every http request')
    #     return self.app(environ, start_response)

