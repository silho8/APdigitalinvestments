from functools import wraps
import jwt
from flask import request, jsonify, current_app
from app.models.user import User
from app.models.account import Account
from . import api_bp

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None
        if 'x-access-token' in request.headers:
            token = request.headers['x-access-token']

        if not token:
            return jsonify({'message': 'Token is missing!'}), 401

        try:
            data = jwt.decode(token, current_app.config['SECRET_KEY'], algorithms=['HS256'])
            current_user = User.query.get(data['sub'])
        except:
            return jsonify({'message': 'Token is invalid!'}), 401

        return f(current_user, *args, **kwargs)

    return decorated

def admin_required(f):
    @wraps(f)
    @token_required
    def decorated(current_user, *args, **kwargs):
        if current_user.role != 'admin':
            return jsonify({'message': 'Admin access required'}), 403
        return f(current_user, *args, **kwargs)
    return decorated

@api_bp.route('/account', methods=['GET'])
@token_required
def get_account(current_user):
    account = Account.query.filter_by(user_id=current_user.id).first()
    if not account:
        return jsonify({'message': 'Account not found'}), 404

    return jsonify({
        'username': current_user.username,
        'email': current_user.email,
        'balance': account.balance,
        'btc_address': account.btc_address,
        'eth_address': account.eth_address,
        'ltc_address': account.ltc_address
    })