from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime
import hashlib

db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20))
    profile_photo = db.Column(db.String(200))
    role = db.Column(db.String(20), default='buyer')  # 'gardener', 'buyer', or 'both'
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    gardens = db.relationship('Garden', backref='owner', lazy=True, cascade='all, delete-orphan')
    reservations = db.relationship('Reservation', backref='buyer', lazy=True, cascade='all, delete-orphan')

    def set_password(self, password):
        self.password_hash = hashlib.sha256(password.encode()).hexdigest()

    def check_password(self, password):
        return self.password_hash == hashlib.sha256(password.encode()).hexdigest()

    def is_gardener(self):
        return self.role in ['gardener', 'both']


class Garden(db.Model):
    __tablename__ = 'gardens'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    location = db.Column(db.String(100), nullable=False)
    photo_url = db.Column(db.String(500))
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    is_available = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    produce = db.relationship('Produce', backref='garden', lazy=True, cascade='all, delete-orphan')
    reviews = db.relationship('Review', backref='garden', lazy=True, cascade='all, delete-orphan')

    @property
    def average_rating(self):
        if not self.reviews:
            return 0
        return sum(r.rating for r in self.reviews) / len(self.reviews)


class Produce(db.Model):
    __tablename__ = 'produce'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50))  # vegetable, fruit, herb
    quantity = db.Column(db.String(50))  # e.g., "50 kg", "100 pieces"
    price = db.Column(db.Float, nullable=False)
    price_unit = db.Column(db.String(20), default='per unit')
    harvest_date = db.Column(db.String(100))  # estimated harvest
    delivery_options = db.Column(db.String(50), default='both')  # pickup, delivery, both
    is_available = db.Column(db.Boolean, default=True)
    garden_id = db.Column(db.Integer, db.ForeignKey('gardens.id'), nullable=False)

    reservations = db.relationship('Reservation', backref='produce', lazy=True)


class Reservation(db.Model):
    __tablename__ = 'reservations'

    id = db.Column(db.Integer, primary_key=True)
    quantity = db.Column(db.Integer, nullable=False)
    total_price = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending, confirmed, preparing, delivered, cancelled
    delivery_option = db.Column(db.String(20))  # pickup, delivery
    delivery_address = db.Column(db.String(200))
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    buyer_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    produce_id = db.Column(db.Integer, db.ForeignKey('produce.id'), nullable=False)


class Review(db.Model):
    __tablename__ = 'reviews'

    id = db.Column(db.Integer, primary_key=True)
    rating = db.Column(db.Integer, nullable=False)  # 1-5
    comment = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    garden_id = db.Column(db.Integer, db.ForeignKey('gardens.id'), nullable=False)
    reviewer_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    reviewer = db.relationship('User', foreign_keys=[reviewer_id])