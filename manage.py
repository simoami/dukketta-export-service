# encoding: utf-8
import os
from flask_script import Manager, Server
from src.app import create_app


app = create_app()
port = int(os.getenv('PORT', app.config.get('PORT', 8080)))

manager = Manager(app)
manager.add_command("runserver", Server(host="0.0.0.0", port=port))

if __name__ == '__main__':
    manager.run()
