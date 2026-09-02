from app import db
from datetime import datetime, timezone


class Plan(db.Model):
    __tablename__ = 'plans'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    day_of_week = db.Column(db.Integer, nullable=False)
    title = db.Column(db.String(100), default='')
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc),
                           onupdate=lambda: datetime.now(timezone.utc))

    exercises = db.relationship('PlanExercise', backref='plan', lazy='dynamic',
                                cascade='all, delete-orphan',
                                order_by='PlanExercise.sort_order')


class PlanExercise(db.Model):
    __tablename__ = 'plan_exercises'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    plan_id = db.Column(db.Integer, db.ForeignKey('plans.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    target_sets = db.Column(db.Integer, default=0)
    target_reps = db.Column(db.String(50), default='')
    target_weight = db.Column(db.String(50), default='')
    rest_time = db.Column(db.String(20), default='')
    notes = db.Column(db.Text, default='')
    sort_order = db.Column(db.Integer, default=0)
    exercise_id = db.Column(db.String(4), nullable=True)


class Record(db.Model):
    __tablename__ = 'records'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    plan_id = db.Column(db.Integer, db.ForeignKey('plans.id'), nullable=False)
    record_date = db.Column(db.Date, nullable=False)
    day_of_week = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(20), default='pending')
    notes = db.Column(db.Text, default='')
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc),
                           onupdate=lambda: datetime.now(timezone.utc))

    exercises = db.relationship('RecordExercise', backref='record', lazy='dynamic',
                                cascade='all, delete-orphan',
                                order_by='RecordExercise.sort_order')

    __table_args__ = (db.UniqueConstraint('plan_id', 'record_date', name='uq_plan_date'),)


class RecordExercise(db.Model):
    __tablename__ = 'record_exercises'
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    record_id = db.Column(db.Integer, db.ForeignKey('records.id'), nullable=False)
    exercise_name = db.Column(db.String(100), nullable=False)
    actual_sets = db.Column(db.Integer, default=0)
    actual_reps = db.Column(db.String(50), default='')
    actual_weight = db.Column(db.String(50), default='')
    completed = db.Column(db.Integer, default=0)
    sort_order = db.Column(db.Integer, default=0)
    distance_km = db.Column(db.Numeric(5, 2), nullable=True)
    duration_minutes = db.Column(db.Integer, nullable=True)
    heart_rate = db.Column(db.Integer, nullable=True)
    pace = db.Column(db.Numeric(4, 1), nullable=True)
    score = db.Column(db.Integer, nullable=True)
