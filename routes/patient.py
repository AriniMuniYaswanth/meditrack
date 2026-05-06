"""
Patient Routes – Dashboard, Appointments, Records, Profile
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import db, Appointment, MedicalRecord, DoctorProfile, User
from forms import AppointmentForm, PatientProfileForm
from functools import wraps
from datetime import date

patient_bp = Blueprint('patient', __name__, url_prefix='/patient')


def patient_required(f):
    """Decorator: only patients can access."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if current_user.role != 'patient':
            flash('Access denied.', 'danger')
            return redirect(url_for('auth.index'))
        return f(*args, **kwargs)
    return decorated


@patient_bp.route('/dashboard')
@login_required
@patient_required
def dashboard():
    """Patient dashboard – upcoming appointments & quick stats."""
    profile = current_user.patient_profile
    upcoming = Appointment.query.filter_by(patient_id=profile.id)\
        .filter(Appointment.date >= date.today())\
        .filter(Appointment.status.in_(['pending', 'approved']))\
        .order_by(Appointment.date.asc()).limit(5).all()
    total = Appointment.query.filter_by(patient_id=profile.id).count()
    records_count = MedicalRecord.query.filter_by(patient_id=profile.id).count()

    return render_template('patient/dashboard.html',
                           upcoming=upcoming, total=total,
                           records_count=records_count)


@patient_bp.route('/book', methods=['GET', 'POST'])
@login_required
@patient_required
def book_appointment():
    """Book an appointment with a doctor."""
    form = AppointmentForm()
    # Populate doctor choices
    doctors = DoctorProfile.query.all()
    form.doctor_id.choices = [(d.id, f"Dr. {d.user.name} – {d.specialization}") for d in doctors]

    if form.validate_on_submit():
        # Check for double booking
        existing = Appointment.query.filter_by(
            doctor_id=form.doctor_id.data,
            date=form.date.data,
            time=form.time.data
        ).filter(Appointment.status.in_(['pending', 'approved'])).first()

        if existing:
            flash('This time slot is already booked. Please choose another.', 'warning')
        else:
            appt = Appointment(
                patient_id=current_user.patient_profile.id,
                doctor_id=form.doctor_id.data,
                date=form.date.data,
                time=form.time.data,
                reason=form.reason.data,
                status='pending'
            )
            db.session.add(appt)
            db.session.commit()
            flash('Appointment booked successfully! Awaiting doctor approval.', 'success')
            return redirect(url_for('patient.appointments'))

    return render_template('patient/book_appointment.html', form=form)


@patient_bp.route('/appointments')
@login_required
@patient_required
def appointments():
    """View appointment history."""
    profile = current_user.patient_profile
    page = request.args.get('page', 1, type=int)
    appts = Appointment.query.filter_by(patient_id=profile.id)\
        .order_by(Appointment.date.desc())\
        .paginate(page=page, per_page=10, error_out=False)
    return render_template('patient/appointments.html', appointments=appts)


@patient_bp.route('/records')
@login_required
@patient_required
def records():
    """View medical records and prescriptions."""
    profile = current_user.patient_profile
    page = request.args.get('page', 1, type=int)
    recs = MedicalRecord.query.filter_by(patient_id=profile.id)\
        .order_by(MedicalRecord.date.desc())\
        .paginate(page=page, per_page=10, error_out=False)
    return render_template('patient/records.html', records=recs)


@patient_bp.route('/profile', methods=['GET', 'POST'])
@login_required
@patient_required
def profile():
    """Edit patient personal details."""
    form = PatientProfileForm()
    p = current_user.patient_profile

    if form.validate_on_submit():
        current_user.name = form.name.data
        p.phone = form.phone.data
        p.date_of_birth = form.date_of_birth.data
        p.gender = form.gender.data
        p.blood_group = form.blood_group.data
        p.address = form.address.data
        db.session.commit()
        flash('Profile updated successfully.', 'success')
        return redirect(url_for('patient.profile'))

    elif request.method == 'GET':
        form.name.data = current_user.name
        form.phone.data = p.phone
        form.date_of_birth.data = p.date_of_birth
        form.gender.data = p.gender
        form.blood_group.data = p.blood_group
        form.address.data = p.address

    return render_template('patient/profile.html', form=form)
