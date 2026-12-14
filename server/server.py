import os

from flask import Flask, send_from_directory
from flask_restful import Resource, Api

from api.swen_344_db_utils import *
from api.club_api import *

# 2026: if the React client has been built (client/build), Flask also serves
# it, so the whole app runs from one process on one port.
CLIENT_BUILD = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'client', 'build'))

app = Flask(__name__, static_folder=CLIENT_BUILD, static_url_path='/') #create Flask instance

api = Api(app) #api router

api.add_resource(Clubs, '/clubs')
api.add_resource(UpdateClub, '/clubs/<int:id>')
api.add_resource(AddOccupancy, '/adding/<int:id>')
api.add_resource(SubtractOccupancy, '/subtracting/<int:id>')


@app.route('/')
def client():
    if not os.path.exists(os.path.join(CLIENT_BUILD, 'index.html')):
        return 'React client not built. Run "npm run build" in client/, or use "npm start" there.', 404
    return send_from_directory(CLIENT_BUILD, 'index.html')


if __name__ == '__main__':
    print("Loading db")
    exec_sql_file('club_schema.sql')
    print("Starting flask")
    app.run(port=int(os.environ.get('PORT', '5000')),
            debug=os.environ.get('FLASK_DEBUG') == '1') #starts Flask
