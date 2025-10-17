from flask import Blueprint

api_bp = Blueprint('api', __name__)

from . import auth, account, admin

@api_bp.route('/ping', methods=['GET'])
def ping():
    return {'message': 'pong'}