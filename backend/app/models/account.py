from app import db
from .user import User

class Account(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    balance = db.Column(db.Float, default=0.0)
    btc_address = db.Column(db.String(34), unique=True)
    eth_address = db.Column(db.String(42), unique=True)
    ltc_address = db.Column(db.String(34), unique=True)

    user = db.relationship('User', backref=db.backref('account', uselist=False))

    def __repr__(self):
        return f'<Account {self.user.username}>'

class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    account_id = db.Column(db.Integer, db.ForeignKey('account.id'))
    type = db.Column(db.String(10))  # 'credit' or 'debit'
    amount = db.Column(db.Float)
    timestamp = db.Column(db.DateTime, server_default=db.func.now())
    description = db.Column(db.String(255))

    account = db.relationship('Account', backref=db.backref('transactions', lazy=True))

    def __repr__(self):
        return f'<Transaction {self.id}>'