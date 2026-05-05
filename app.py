import os
from flask import Flask, render_template, redirect, url_for, flash, request, jsonify
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from models import db, User, BucketList, BucketItem
from forms import RegistrationForm, LoginForm, BucketListForm, BucketItemForm
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'bucket-list-secret-key-2024-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message = 'Please log in to access this page.'
login_manager.login_message_category = 'warning'

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

with app.app_context():
    db.create_all()


# ─── Auth Routes ──────────────────────────────────────────────
@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return render_template('index.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data)
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash(f'Welcome, {user.username}! Your account is ready.', 'success')
        login_user(user)
        return redirect(url_for('dashboard'))
    return render_template('auth/register.html', form=form)


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            next_page = request.args.get('next')
            flash(f'Welcome back, {user.username}!', 'success')
            return redirect(next_page or url_for('dashboard'))
        flash('Invalid email or password.', 'danger')
    return render_template('auth/login.html', form=form)


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))


# ─── Dashboard ────────────────────────────────────────────────
@app.route('/dashboard')
@login_required
def dashboard():
    search = request.args.get('search', '').strip()
    sort = request.args.get('sort', 'newest')
    category_filter = request.args.get('category', '')

    query = BucketList.query.filter_by(user_id=current_user.id)
    if search:
        query = query.filter(BucketList.title.ilike(f'%{search}%'))
    if category_filter:
        query = query.filter_by(category=category_filter)
    if sort == 'oldest':
        query = query.order_by(BucketList.created_at.asc())
    elif sort == 'title':
        query = query.order_by(BucketList.title.asc())
    else:
        query = query.order_by(BucketList.created_at.desc())

    bucket_lists = query.all()
    total_items = sum(bl.total_items for bl in bucket_lists)
    completed_items = sum(bl.completed_items for bl in bucket_lists)
    categories = ['Travel', 'Adventure', 'Health', 'Learning', 'Career', 'Family', 'Creative', 'Financial', 'Social', 'General']

    return render_template('dashboard.html',
                           bucket_lists=bucket_lists,
                           total_items=total_items,
                           completed_items=completed_items,
                           search=search,
                           sort=sort,
                           category_filter=category_filter,
                           categories=categories)


# ─── Bucket List Routes ────────────────────────────────────────
@app.route('/list/new', methods=['GET', 'POST'])
@login_required
def new_bucket_list():
    form = BucketListForm()
    if form.validate_on_submit():
        bl = BucketList(
            user_id=current_user.id,
            title=form.title.data,
            description=form.description.data,
            category=form.category.data,
            color=form.color.data
        )
        db.session.add(bl)
        db.session.commit()
        flash(f'"{bl.title}" created!', 'success')
        return redirect(url_for('view_bucket_list', list_id=bl.id))
    return render_template('lists/form.html', form=form, title='New Bucket List', action='Create')


@app.route('/list/<int:list_id>')
@login_required
def view_bucket_list(list_id):
    bl = BucketList.query.filter_by(id=list_id, user_id=current_user.id).first_or_404()
    sort = request.args.get('sort', 'newest')
    status_filter = request.args.get('status', '')

    items = bl.items
    if status_filter:
        items = [i for i in items if i.status == status_filter]
    if sort == 'deadline':
        items = sorted(items, key=lambda x: (x.deadline is None, x.deadline))
    elif sort == 'priority':
        priority_order = {'high': 0, 'medium': 1, 'low': 2}
        items = sorted(items, key=lambda x: priority_order.get(x.priority, 1))
    elif sort == 'oldest':
        items = sorted(items, key=lambda x: x.created_at)
    else:
        items = sorted(items, key=lambda x: x.created_at, reverse=True)

    return render_template('lists/view.html', bl=bl, items=items, sort=sort, status_filter=status_filter)


@app.route('/list/<int:list_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_bucket_list(list_id):
    bl = BucketList.query.filter_by(id=list_id, user_id=current_user.id).first_or_404()
    form = BucketListForm(obj=bl)
    if form.validate_on_submit():
        bl.title = form.title.data
        bl.description = form.description.data
        bl.category = form.category.data
        bl.color = form.color.data
        db.session.commit()
        flash('Bucket list updated!', 'success')
        return redirect(url_for('view_bucket_list', list_id=bl.id))
    return render_template('lists/form.html', form=form, title='Edit Bucket List', action='Update', bl=bl)


@app.route('/list/<int:list_id>/delete', methods=['POST'])
@login_required
def delete_bucket_list(list_id):
    bl = BucketList.query.filter_by(id=list_id, user_id=current_user.id).first_or_404()
    db.session.delete(bl)
    db.session.commit()
    flash(f'"{bl.title}" has been deleted.', 'info')
    return redirect(url_for('dashboard'))


# ─── Item Routes ───────────────────────────────────────────────
@app.route('/list/<int:list_id>/item/new', methods=['GET', 'POST'])
@login_required
def new_item(list_id):
    bl = BucketList.query.filter_by(id=list_id, user_id=current_user.id).first_or_404()
    form = BucketItemForm()
    if form.validate_on_submit():
        item = BucketItem(
            bucket_id=bl.id,
            title=form.title.data,
            description=form.description.data,
            deadline=form.deadline.data,
            status=form.status.data,
            priority=form.priority.data
        )
        db.session.add(item)
        db.session.commit()
        flash(f'"{item.title}" added to your list!', 'success')
        return redirect(url_for('view_bucket_list', list_id=bl.id))
    return render_template('items/form.html', form=form, bl=bl, title='Add Item', action='Add')


@app.route('/list/<int:list_id>/item/<int:item_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_item(list_id, item_id):
    bl = BucketList.query.filter_by(id=list_id, user_id=current_user.id).first_or_404()
    item = BucketItem.query.filter_by(id=item_id, bucket_id=bl.id).first_or_404()
    form = BucketItemForm(obj=item)
    if form.validate_on_submit():
        item.title = form.title.data
        item.description = form.description.data
        item.deadline = form.deadline.data
        item.status = form.status.data
        item.priority = form.priority.data
        db.session.commit()
        flash('Item updated!', 'success')
        return redirect(url_for('view_bucket_list', list_id=bl.id))
    return render_template('items/form.html', form=form, bl=bl, item=item, title='Edit Item', action='Update')


@app.route('/list/<int:list_id>/item/<int:item_id>/toggle', methods=['POST'])
@login_required
def toggle_item(list_id, item_id):
    bl = BucketList.query.filter_by(id=list_id, user_id=current_user.id).first_or_404()
    item = BucketItem.query.filter_by(id=item_id, bucket_id=bl.id).first_or_404()
    item.status = 'completed' if item.status == 'pending' else 'pending'
    db.session.commit()
    return jsonify({'status': item.status, 'progress': bl.progress, 'completed': bl.completed_items, 'total': bl.total_items})


@app.route('/list/<int:list_id>/item/<int:item_id>/delete', methods=['POST'])
@login_required
def delete_item(list_id, item_id):
    bl = BucketList.query.filter_by(id=list_id, user_id=current_user.id).first_or_404()
    item = BucketItem.query.filter_by(id=item_id, bucket_id=bl.id).first_or_404()
    db.session.delete(item)
    db.session.commit()
    flash(f'"{item.title}" removed.', 'info')
    return redirect(url_for('view_bucket_list', list_id=bl.id))


# ─── Context Processor ────────────────────────────────────────
@app.context_processor
def inject_now():
    return {'now': datetime.utcnow()}


if __name__ == '__main__':
    app.run(debug=True, port=5000)