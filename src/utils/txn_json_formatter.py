import uuid

from pythonjsonlogger import jsonlogger
from flask import request, g


class TxnJsonFormatter(jsonlogger.JsonFormatter):

    def add_fields(self, log_record, record, message_dict):
        record.type = 'TxnError' if record.levelname == 'ERROR' else 'TxnLog'
        if request:
            request_id = request.headers.get('X-Request-ID', str(uuid.uuid4()))
            g.req_id = request_id
            record.transaction_id = request_id

        _super = super(TxnJsonFormatter, self)
        return _super.add_fields(log_record, record, message_dict)
