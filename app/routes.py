from flask import Blueprint, request, jsonify, render_template, redirect, session, current_app, make_response
from app import db
from app.models import Plan, PlanExercise, Record, RecordExercise
from datetime import datetime, date, timedelta
from sqlalchemy import extract
import calendar
import functools

bp = Blueprint('main', __name__)

def login_required(f):
    @functools.wraps(f)
    def wrapper(*args, **kwargs):
        if not session.get('logged_in'):
            return redirect('/login')
        return f(*args, **kwargs)
    return wrapper

def nocache(resp):
    resp = make_response(resp)
    resp.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
    resp.headers['Pragma'] = 'no-cache'
    resp.headers['Expires'] = '0'
    return resp

DAY_NAMES = ['', '周一', '周二', '周三', '周四', '周五', '周六', '周日']


def get_week_start(d=None):
    if d is None:
        d = date.today()
    return d - timedelta(days=d.weekday())


def get_week_dates(d=None):
    start = get_week_start(d)
    return [start + timedelta(days=i) for i in range(7)]


# ── Auth ──

@bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        pwd = request.form.get('password', '')
        if pwd == current_app.config['APP_PASSWORD']:
            session['logged_in'] = True
            session.permanent = True
            return redirect('/week')
        return render_template('login.html', error='密码错误')
    return render_template('login.html')


@bp.route('/logout')
def logout():
    session.clear()
    return redirect('/login')


@bp.before_request
def check_auth():
    if request.endpoint and request.endpoint.startswith('main.'):
        if request.endpoint in ('main.login', 'main.static'):
            return None
        if not session.get('logged_in'):
            return redirect('/login')


# ── Pages ──

@bp.route('/')
@login_required
def index():
    return redirect('/week')


@bp.route('/plans')
@login_required
def plans_page():
    resp = nocache(render_template('plans.html'))
    return resp


@bp.route('/week')
@login_required
def week_page():
    resp = nocache(render_template('week.html'))
    return resp


@bp.route('/checkin')
@login_required
def checkin_page():
    resp = nocache(render_template('checkin.html'))
    return resp


# ── Plan API ──

@bp.route('/api/plans', methods=['GET'])
def list_plans():
    plans = Plan.query.order_by(Plan.day_of_week).all()
    return jsonify([{
        'id': p.id,
        'day_of_week': p.day_of_week,
        'day_name': DAY_NAMES[p.day_of_week],
        'title': p.title,
        'exercises': [{
            'id': e.id,
            'name': e.name,
            'target_sets': e.target_sets,
            'target_reps': e.target_reps,
            'target_weight': e.target_weight,
            'rest_time': e.rest_time,
            'notes': e.notes,
            'sort_order': e.sort_order
        } for e in p.exercises]
    } for p in plans])


@bp.route('/api/plans', methods=['POST'])
def create_plans():
    """Auto-create 7 plans (Mon-Sun) if not exist."""
    existing = Plan.query.count()
    if existing >= 7:
        return jsonify({'error': 'Plans already exist'}), 400
    Plan.query.delete()
    for dow in range(1, 8):
        p = Plan(day_of_week=dow, title=DAY_NAMES[dow])
        db.session.add(p)
    db.session.commit()
    return list_plans()


@bp.route('/api/plans/<int:plan_id>', methods=['PUT'])
def update_plan(plan_id):
    plan = Plan.query.get_or_404(plan_id)
    data = request.get_json()
    if 'title' in data:
        plan.title = data['title']
    db.session.commit()
    return jsonify({'ok': True})


@bp.route('/api/plans/swap', methods=['POST'])
def swap_plans():
    data = request.get_json()
    day1 = data.get('day1')
    day2 = data.get('day2')
    if not day1 or not day2:
        return jsonify({'error': 'day1 and day2 required'}), 400
    p1 = Plan.query.filter_by(day_of_week=day1).first_or_404()
    p2 = Plan.query.filter_by(day_of_week=day2).first_or_404()
    p1.day_of_week, p2.day_of_week = p2.day_of_week, p1.day_of_week
    db.session.commit()
    return list_plans()


# ── Plan Exercises API ──

@bp.route('/api/plans/<int:plan_id>/exercises', methods=['POST'])
def add_exercise(plan_id):
    plan = Plan.query.get_or_404(plan_id)
    data = request.get_json()
    max_order = db.session.query(db.func.max(PlanExercise.sort_order)).filter(
        PlanExercise.plan_id == plan_id).scalar() or 0
    ex = PlanExercise(
        plan_id=plan_id,
        name=data.get('name', ''),
        target_sets=data.get('target_sets', 0),
        target_reps=data.get('target_reps', ''),
        target_weight=data.get('target_weight', ''),
        rest_time=data.get('rest_time', ''),
        notes=data.get('notes', ''),
        sort_order=max_order + 1
    )
    db.session.add(ex)
    db.session.commit()
    return jsonify({'id': ex.id, 'sort_order': ex.sort_order})


@bp.route('/api/exercises/<int:ex_id>', methods=['PUT'])
def update_exercise(ex_id):
    ex = PlanExercise.query.get_or_404(ex_id)
    data = request.get_json()
    for field in ('name', 'target_sets', 'target_reps', 'target_weight', 'rest_time', 'notes', 'sort_order'):
        if field in data:
            setattr(ex, field, data[field])
    db.session.commit()
    return jsonify({'ok': True})


@bp.route('/api/exercises/<int:ex_id>', methods=['DELETE'])
def delete_exercise(ex_id):
    ex = PlanExercise.query.get_or_404(ex_id)
    db.session.delete(ex)
    db.session.commit()
    return jsonify({'ok': True})


# ── Record API ──

@bp.route('/api/records/<date_str>', methods=['GET'])
def get_record(date_str):
    try:
        d = datetime.strptime(date_str, '%Y-%m-%d').date()
    except ValueError:
        return jsonify({'error': 'bad date'}), 400

    dow = d.isoweekday()
    plan = Plan.query.filter_by(day_of_week=dow).first()
    if not plan:
        return jsonify({'error': 'no plan for this day'}), 404

    record = Record.query.filter_by(record_date=d).first()
    if not record:
        record = Record(plan_id=plan.id, record_date=d, day_of_week=dow, status='started')
        db.session.add(record)
        db.session.commit()
        for pe in plan.exercises:
            re = RecordExercise(
                record_id=record.id,
                exercise_name=pe.name,
                actual_sets=pe.target_sets,
                actual_reps=pe.target_reps,
                actual_weight=pe.target_weight,
                sort_order=pe.sort_order
            )
            db.session.add(re)
        db.session.commit()

    return jsonify({
        'id': record.id,
        'plan_id': record.plan_id,
        'record_date': record.record_date.strftime('%Y-%m-%d'),
        'day_of_week': record.day_of_week,
        'day_name': DAY_NAMES[record.day_of_week],
        'status': record.status,
        'notes': record.notes,
        'plan_title': plan.title,
        'exercises': [{
            'id': e.id,
            'exercise_name': e.exercise_name,
            'actual_sets': e.actual_sets,
            'actual_reps': e.actual_reps,
            'actual_weight': e.actual_weight,
            'completed': e.completed,
            'sort_order': e.sort_order
        } for e in record.exercises]
    })


@bp.route('/api/records/<int:record_id>', methods=['PUT'])
def update_record(record_id):
    record = Record.query.get_or_404(record_id)
    data = request.get_json()
    if 'status' in data:
        record.status = data['status']
    if 'notes' in data:
        record.notes = data['notes']
    db.session.commit()
    return jsonify({'ok': True})


@bp.route('/api/records/week', methods=['GET'])
def get_week():
    date_str = request.args.get('date')
    if date_str:
        d = datetime.strptime(date_str, '%Y-%m-%d').date()
    else:
        d = date.today()
    week_dates = get_week_dates(d)
    result = []
    for wd in week_dates:
        dow = wd.isoweekday()
        plan = Plan.query.filter_by(day_of_week=dow).first()
        record = Record.query.filter_by(record_date=wd).first()
        result.append({
            'date': wd.strftime('%Y-%m-%d'),
            'day_of_week': dow,
            'day_name': DAY_NAMES[dow],
            'is_today': wd == date.today(),
            'plan_title': plan.title if plan else '',
            'plan_id': plan.id if plan else None,
            'record_id': record.id if record else None,
            'status': record.status if record else 'none'
        })
    return jsonify(result)


@bp.route('/api/records/<int:record_id>/exercises/<int:re_id>', methods=['PUT'])
def update_record_exercise(record_id, re_id):
    re = RecordExercise.query.filter_by(id=re_id, record_id=record_id).first_or_404()
    data = request.get_json()
    for field in ('actual_sets', 'actual_reps', 'actual_weight', 'completed'):
        if field in data:
            setattr(re, field, data[field])
    db.session.commit()
    return jsonify({'ok': True})


@bp.route('/api/records/swap', methods=['POST'])
def swap_records():
    data = request.get_json()
    date1_str = data.get('date1')
    date2_str = data.get('date2')
    if not date1_str or not date2_str:
        return jsonify({'error': 'date1 and date2 required'}), 400

    d1 = datetime.strptime(date1_str, '%Y-%m-%d').date()
    d2 = datetime.strptime(date2_str, '%Y-%m-%d').date()

    dow1 = d1.isoweekday()
    dow2 = d2.isoweekday()

    p1 = Plan.query.filter_by(day_of_week=dow1).first_or_404()
    p2 = Plan.query.filter_by(day_of_week=dow2).first_or_404()

    # Swap the plans for these days (permanent change)
    p1.day_of_week, p2.day_of_week = p2.day_of_week, p1.day_of_week
    db.session.commit()
    return jsonify({'ok': True, 'message': f'已对换 {DAY_NAMES[dow1]} ↔ {DAY_NAMES[dow2]}'})


# ── Check-in API ──

@bp.route('/api/checkins/<int:year>/<int:month>', methods=['GET'])
def monthly_checkins(year, month):
    _, days_in_month = calendar.monthrange(year, month)
    records = Record.query.filter(
        extract('year', Record.record_date) == year,
        extract('month', Record.record_date) == month,
        Record.status == 'completed'
    ).all()
    completed_dates = {r.record_date.strftime('%Y-%m-%d') for r in records}
    all_dates = []
    for d in range(1, days_in_month + 1):
        dt = date(year, month, d)
        all_dates.append({
            'date': dt.strftime('%Y-%m-%d'),
            'day': d,
            'day_of_week': dt.isoweekday(),
            'checked': dt.strftime('%Y-%m-%d') in completed_dates
        })
    return jsonify({
        'year': year,
        'month': month,
        'days_in_month': days_in_month,
        'first_weekday': date(year, month, 1).weekday(),
        'dates': all_dates
    })


@bp.route('/api/checkins/<int:year>', methods=['GET'])
def yearly_checkins(year):
    records = Record.query.filter(
        extract('year', Record.record_date) == year,
        Record.status == 'completed'
    ).all()
    dates = {r.record_date.strftime('%Y-%m-%d') for r in records}
    # Group by month
    result = {}
    for m in range(1, 13):
        _, days = calendar.monthrange(year, m)
        month_dates = []
        for d in range(1, days + 1):
            dt = date(year, m, d)
            ds = dt.strftime('%Y-%m-%d')
            month_dates.append({
                'date': ds,
                'day': d,
                'day_of_week': dt.isoweekday(),
                'checked': ds in dates
            })
        result[m] = month_dates
    return jsonify({'year': year, 'months': result, 'total': len(dates)})

