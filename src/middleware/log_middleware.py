import logging
# from timeit import default_timer as timer
# from src.models import CommonResponse

logger = logging.getLogger('middleware.log_middleware')


class LogMiddleware(object):
    """
    Simple WSGI middleware
    """

    def __init__(self, app):
        self.app = app

        @app.after_request
        def add_security_headers(resp):
            resp.headers['Content-Security-Policy'] = 'default-src \'self\''
            return resp

    def __call__(self, environ, start_response):
        print('something you want done in every http request')
        # start = timer()
        # body_max_len = 128

        # logger.info({
        #     'type': 'TxnStart',
        #     # 'body': await request.text(),
        #     'cookies': dict(getattr(request, 'cookies', {})),
        #     'content-type': getattr(request, 'content_type'),
        #     'content-length': getattr(request, 'content_length'),
        #     'headers': dict(getattr(request, 'headers', {})),
        #     'method': getattr(request, 'method'),
        #     'query': dict(getattr(request, 'query', {})),
        #     'url': str(request.url)
        # })
        #
        # response = await handler(request)
        #
        # body = getattr(response, 'text', None)
        # body = (body[:body_max_len] + '...') if isinstance(body, str) and len(body) > body_max_len else body
        # end = timer()
        #
        # logger.info({'type': 'TxnEnd',
        #           'duration': round((end - start) * 1000),
        #           'body': body,
        #           'cookies': dict(getattr(response, 'cookies', {})),
        #           'content_type': response.content_type,
        #           'content_length': response.content_length,
        #           'headers': dict(getattr(response, 'headers', {})),
        #           'status_code': response.status
        #           })

        return self.app(environ, start_response)
