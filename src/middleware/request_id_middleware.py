import logging
import uuid
from flask import request, g
from pyms.flask.services.tracer import inject_span_in_headers

logger = logging.getLogger('middleware.request_id_middleware')

class RequestIdMiddleware(object):
    """
    Request Id middleware
    """

    def __init__(self, app):
        self.app = app

        @app.after_request
        def middleware_handler(resp):
            try:
                headers = inject_span_in_headers({})
                # log_record["span"] = headers.get('X-B3-SpanId', "")
                # log_record["parent"] = headers.get('X-B3-ParentSpanId', "")
                # logger.info(headers)
                resp.headers["X-B3-TraceId"] = headers.get('X-B3-TraceId', "")
                resp.headers["X-B3-SpanId"] = headers.get('X-B3-SpanId', "")
                resp.headers["X-B3-ParentSpanId"] = headers.get('X-B3-ParentSpanId', "")

            except Exception as ex:  # pragma: no cover
                logger.debug("Tracer error {}".format(ex))
            return resp


    # def __call__(self, environ, start_response):
    #     print('something you want done in every http request')
    #     return self.app(environ, start_response)

