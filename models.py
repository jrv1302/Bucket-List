from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    bucket_lists = db.relationship('BucketList', backref='owner', lazy=True, cascade='all, delete-orphan')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'


class BucketList(db.Model):
    __tablename__ = 'bucket_lists'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, default='')
    category = db.Column(db.String(50), default='General')
    color = db.Column(db.String(20), default='#6366f1')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    items = db.relationship('BucketItem', backref='bucket_list', lazy=True, cascade='all, delete-orphan')

    @property
    def total_items(self):
        return len(self.items)

    @property
    def completed_items(self):
        return sum(1 for item in self.items if item.status == 'completed')

    @property
    def progress(self):
        if self.total_items == 0:
            return 0
        return int((self.completed_items / self.total_items) * 100)

    def __repr__(self):
        return f'<BucketList {self.title}>'


class BucketItem(db.Model):
    __tablename__ = 'bucket_items'
    id = db.Column(db.Integer, primary_key=True)
    bucket_id = db.Column(db.Integer, db.ForeignKey('bucket_lists.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, default='')
    deadline = db.Column(db.Date, nullable=True)
    status = db.Column(db.String(20), default='pending')  # pending / completed
    priority = db.Column(db.String(20), default='medium')  # low / medium / high
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    @property
    def is_overdue(self):
        if self.deadline and self.status == 'pending':
            return self.deadline < datetime.utcnow().date()
        return False

    def __repr__(self):
        return f'<BucketItem {self.title}>'