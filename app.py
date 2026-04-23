import os
from flask import Flask, render_template, redirect, url_for, request, flash, jsonify
from flask_login import LoginManager, current_user, login_user, logout_user, login_required
from werkzeug.utils import secure_filename
from models import db, User, Garden, Produce, Reservation, Review
from datetime import datetime

app = Flask(__name__)

# For production on Render.com
DATABASE_URL = os.environ.get('DATABASE_URL')
if DATABASE_URL:
    if DATABASE_URL.startswith('postgres://'):
        DATABASE_URL = DATABASE_URL.replace('postgres://', 'postgresql://', 1)
    app.config['SQLALCHEMY_DATABASE_URI'] = DATABASE_URL
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///mygarden.db'

app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'mygarden-secret-key-change-in-production')
app.config['UPLOAD_FOLDER'] = os.environ.get('UPLOAD_FOLDER', '/var/data/uploads')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

db.init_app(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in {'png', 'jpg', 'jpeg', 'gif', 'webp'}


# ============ AUTH ROUTES ============

@app.route('/')
def index():
    gardens = Garden.query.filter_by(is_available=True).order_by(Garden.created_at.desc()).limit(12).all()
    return render_template('index.html', gardens=gardens)


@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))

    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        name = request.form.get('name')
        role = request.form.get('role', 'buyer')

        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'error')
            return redirect(url_for('register'))

        user = User(email=email, name=name, role=role)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()

        login_user(user)
        flash('Registration successful!', 'success')
        return redirect(url_for('index'))

    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))

    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user = User.query.filter_by(email=email).first()

        if user and user.check_password(password):
            login_user(user)
            flash('Logged in successfully!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page if next_page else url_for('index'))
        else:
            flash('Invalid email or password', 'error')

    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out successfully', 'success')
    return redirect(url_for('index'))


# ============ GARDEN ROUTES ============

@app.route('/gardens')
def gardens():
    search = request.args.get('search', '')
    category = request.args.get('category', '')

    query = Garden.query.filter_by(is_available=True)
    if search:
        query = query.filter(Garden.name.ilike(f'%{search}%') | Garden.location.ilike(f'%{search}%'))
    if category:
        gardens_list = query.all()
        gardens_list = [g for g in gardens_list if any(p.category == category for p in g.produce)]
    else:
        gardens_list = query.all()

    return render_template('gardens.html', gardens=gardens_list, search=search, category=category)


@app.route('/garden/<int:garden_id>')
def garden_detail(garden_id):
    garden = Garden.query.get_or_404(garden_id)
    return render_template('garden_detail.html', garden=garden)


@app.route('/garden/create', methods=['GET', 'POST'])
@login_required
def create_garden():
    if not current_user.is_gardener():
        flash('Only gardeners can create listings', 'error')
        return redirect(url_for('index'))

    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description')
        location = request.form.get('location')

        photo_url = ''
        if 'photo' in request.files:
            file = request.files['photo']
            if file and allowed_file(file.filename):
                filename = secure_filename(f"{datetime.now().timestamp()}_{file.filename}")
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                photo_url = filename

        garden = Garden(
            name=name,
            description=description,
            location=location,
            photo_url=photo_url,
            user_id=current_user.id
        )
        db.session.add(garden)
        db.session.commit()

        flash('Garden created! Now add your produce.', 'success')
        return redirect(url_for('add_produce', garden_id=garden.id))

    return render_template('create_garden.html')


@app.route('/garden/<int:garden_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_garden(garden_id):
    garden = Garden.query.get_or_404(garden_id)
    if garden.user_id != current_user.id:
        flash('Unauthorized', 'error')
        return redirect(url_for('index'))

    if request.method == 'POST':
        garden.name = request.form.get('name')
        garden.description = request.form.get('description')
        garden.location = request.form.get('location')
        garden.is_available = 'is_available' in request.form

        if 'photo' in request.files:
            file = request.files['photo']
            if file and allowed_file(file.filename):
                filename = secure_filename(f"{datetime.now().timestamp()}_{file.filename}")
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                garden.photo_url = filename

        db.session.commit()
        flash('Garden updated!', 'success')
        return redirect(url_for('garden_detail', garden_id=garden.id))

    return render_template('edit_garden.html', garden=garden)


@app.route('/garden/<int:garden_id>/delete', methods=['POST'])
@login_required
def delete_garden(garden_id):
    garden = Garden.query.get_or_404(garden_id)
    if garden.user_id != current_user.id:
        flash('Unauthorized', 'error')
        return redirect(url_for('index'))

    db.session.delete(garden)
    db.session.commit()
    flash('Garden deleted', 'success')
    return redirect(url_for('index'))


# ============ PRODUCE ROUTES ============

@app.route('/garden/<int:garden_id>/produce/add', methods=['GET', 'POST'])
@login_required
def add_produce(garden_id):
    garden = Garden.query.get_or_404(garden_id)
    if garden.user_id != current_user.id:
        flash('Unauthorized', 'error')
        return redirect(url_for('index'))

    if request.method == 'POST':
        produce = Produce(
            name=request.form.get('name'),
            category=request.form.get('category'),
            quantity=request.form.get('quantity'),
            price=float(request.form.get('price')),
            price_unit=request.form.get('price_unit', 'per unit'),
            harvest_date=request.form.get('harvest_date'),
            delivery_options=request.form.get('delivery_options', 'both'),
            garden_id=garden_id
        )
        db.session.add(produce)
        db.session.commit()
        flash('Produce added!', 'success')
        return redirect(url_for('garden_detail', garden_id=garden_id))

    return render_template('add_produce.html', garden=garden)


@app.route('/produce/<int:produce_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_produce(produce_id):
    produce = Produce.query.get_or_404(produce_id)
    garden = produce.garden
    if garden.user_id != current_user.id:
        flash('Unauthorized', 'error')
        return redirect(url_for('index'))

    if request.method == 'POST':
        produce.name = request.form.get('name')
        produce.category = request.form.get('category')
        produce.quantity = request.form.get('quantity')
        produce.price = float(request.form.get('price'))
        produce.price_unit = request.form.get('price_unit', 'per unit')
        produce.harvest_date = request.form.get('harvest_date')
        produce.delivery_options = request.form.get('delivery_options', 'both')
        produce.is_available = 'is_available' in request.form
        db.session.commit()
        flash('Produce updated!', 'success')
        return redirect(url_for('garden_detail', garden_id=garden.id))

    return render_template('edit_produce.html', produce=produce)


@app.route('/produce/<int:produce_id>/delete', methods=['POST'])
@login_required
def delete_produce(produce_id):
    produce = Produce.query.get_or_404(produce_id)
    garden = produce.garden
    if garden.user_id != current_user.id:
        flash('Unauthorized', 'error')
        return redirect(url_for('index'))

    db.session.delete(produce)
    db.session.commit()
    flash('Produce deleted', 'success')
    return redirect(url_for('garden_detail', garden_id=garden.id))


# ============ RESERVATION ROUTES ============

@app.route('/reserve/<int:produce_id>', methods=['GET', 'POST'])
@login_required
def make_reservation(produce_id):
    produce = Produce.query.get_or_404(produce_id)
    garden = produce.garden

    if request.method == 'POST':
        quantity = int(request.form.get('quantity', 1))
        delivery_option = request.form.get('delivery_option', 'pickup')
        delivery_address = request.form.get('delivery_address', '')
        notes = request.form.get('notes', '')

        reservation = Reservation(
            quantity=quantity,
            total_price=quantity * produce.price,
            delivery_option=delivery_option,
            delivery_address=delivery_address if delivery_option == 'delivery' else '',
            notes=notes,
            buyer_id=current_user.id,
            produce_id=produce_id
        )
        db.session.add(reservation)
        db.session.commit()

        flash('Reservation made successfully!', 'success')
        return redirect(url_for('my_reservations'))

    return render_template('reserve.html', produce=produce, garden=garden)


@app.route('/my-reservations')
@login_required
def my_reservations():
    reservations = Reservation.query.filter_by(buyer_id=current_user.id).order_by(Reservation.created_at.desc()).all()
    return render_template('my_reservations.html', reservations=reservations)


@app.route('/gardener/reservations')
@login_required
def gardener_reservations():
    if not current_user.is_gardener():
        flash('Only gardeners can view this', 'error')
        return redirect(url_for('index'))

    gardens = Garden.query.filter_by(user_id=current_user.id).all()
    garden_ids = [g.id for g in gardens]
    produce_ids = [p.id for g in gardens for p in g.produce]
    reservations = Reservation.query.filter(Reservation.produce_id.in_(produce_ids)).order_by(Reservation.created_at.desc()).all()
    return render_template('gardener_reservations.html', reservations=reservations)


@app.route('/reservation/<int:reservation_id>/update-status', methods=['POST'])
@login_required
def update_reservation_status(reservation_id):
    reservation = Reservation.query.get_or_404(reservation_id)
    produce = reservation.produce
    garden = produce.garden

    if garden.user_id != current_user.id:
        flash('Unauthorized', 'error')
        return redirect(url_for('index'))

    new_status = request.form.get('status')
    if new_status in ['confirmed', 'preparing', 'delivered', 'cancelled']:
        reservation.status = new_status
        db.session.commit()
        flash(f'Reservation updated to {new_status}', 'success')

    return redirect(url_for('gardener_reservations'))


@app.route('/reservation/<int:reservation_id>/confirm-delivery', methods=['POST'])
@login_required
def confirm_delivery(reservation_id):
    reservation = Reservation.query.get_or_404(reservation_id)
    if reservation.buyer_id != current_user.id:
        flash('Unauthorized', 'error')
        return redirect(url_for('index'))

    reservation.status = 'delivered'
    db.session.commit()
    flash('Delivery confirmed!', 'success')
    return redirect(url_for('my_reservations'))


# ============ REVIEW ROUTES ============

@app.route('/garden/<int:garden_id>/review', methods=['POST'])
@login_required
def add_review(garden_id):
    garden = Garden.query.get_or_404(garden_id)

    rating = int(request.form.get('rating', 5))
    comment = request.form.get('comment', '')

    review = Review(
        rating=rating,
        comment=comment,
        garden_id=garden_id,
        reviewer_id=current_user.id
    )
    db.session.add(review)
    db.session.commit()

    flash('Review submitted!', 'success')
    return redirect(url_for('garden_detail', garden_id=garden_id))


# ============ PROFILE ROUTES ============

@app.route('/profile')
@login_required
def profile():
    if current_user.is_gardener():
        my_gardens = Garden.query.filter_by(user_id=current_user.id).all()
    else:
        my_gardens = []
    return render_template('profile.html', user=current_user, gardens=my_gardens)


@app.route('/profile/edit', methods=['GET', 'POST'])
@login_required
def edit_profile():
    if request.method == 'POST':
        current_user.name = request.form.get('name')
        current_user.phone = request.form.get('phone')
        current_user.role = request.form.get('role', 'buyer')

        if 'profile_photo' in request.files:
            file = request.files['profile_photo']
            if file and allowed_file(file.filename):
                filename = secure_filename(f"{datetime.now().timestamp()}_{file.filename}")
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                current_user.profile_photo = filename

        db.session.commit()
        flash('Profile updated!', 'success')
        return redirect(url_for('profile'))

    return render_template('edit_profile.html', user=current_user)


# ============ API FOR MOBILE APP ============

@app.route('/api/gardens')
def api_gardens():
    gardens = Garden.query.filter_by(is_available=True).all()
    return jsonify([{
        'id': g.id,
        'name': g.name,
        'location': g.location,
        'photo_url': g.photo_url,
        'rating': g.average_rating,
        'produce': [{'id': p.id, 'name': p.name, 'price': p.price} for p in g.produce if p.is_available]
    } for g in gardens])


# ============ INIT DATABASE ============

def init_db():
    with app.app_context():
        db.create_all()


if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5000)