"""
Doctor Routes – Dashboard, Appointments, Patients, Records, Availability
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import db, Appointment, MedicalRecord, Prescription, PatientProfile, User
from forms import DoctorAvailabilityForm, MedicalRecordForm, PrescriptionForm
from functools import wraps
from datetime import date

doctor_bp = Blueprint('doctor', __name__, url_prefix='/doctor')


def doctor_required(f):
    """Decorator: only doctors can access."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if current_user.role != 'doctor':
            flash('Access denied.', 'danger')
            return redirect(url_for('auth.index'))
        return f(*args, **kwargs)
    return decorated


@doctor_bp.route('/dashboard')
@login_required
@doctor_required
def dashboard():
    """Doctor dashboard – today's appointments, stats."""
    profile = current_user.doctor_profile
    today_appts = Appointment.query.filter_by(doctor_id=profile.id, date=date.today())\
        .order_by(Appointment.time.asc()).all()
    pending_count = Appointment.query.filter_by(doctor_id=profile.id, status='pending').count()
    total_patients = db.session.query(Appointment.patient_id)\
        .filter_by(doctor_id=profile.id).distinct().count()
    total_records = MedicalRecord.query.filter_by(doctor_id=profile.id).count()

    return render_template('doctor/dashboard.html',
                           today_appts=today_appts,
                           pending_count=pending_count,
                           total_patients=total_patients,
                           total_records=total_records)


@doctor_bp.route('/appointments')
@login_required
@doctor_required
def appointments():
    """View and manage all appointments."""
    profile = current_user.doctor_profile
    status_filter = request.args.get('status', 'all')
    page = request.args.get('page', 1, type=int)

    query = Appointment.query.filter_by(doctor_id=profile.id)
    if status_filter != 'all':
        query = query.filter_by(status=status_filter)

    appts = query.order_by(Appointment.date.desc())\
        .paginate(page=page, per_page=10, error_out=False)

    return render_template('doctor/appointments.html',
                           appointments=appts, status_filter=status_filter)


@doctor_bp.route('/appointment/<int:appt_id>/approve')
@login_required
@doctor_required
def approve_appointment(appt_id):
    """Approve a pending appointment."""
    appt = Appointment.query.get_or_404(appt_id)
    if appt.doctor_id != current_user.doctor_profile.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('doctor.appointments'))
    appt.status = 'approved'
    db.session.commit()
    flash('Appointment approved.', 'success')
    return redirect(url_for('doctor.appointments'))


@doctor_bp.route('/appointment/<int:appt_id>/reject')
@login_required
@doctor_required
def reject_appointment(appt_id):
    """Reject / cancel a pending appointment."""
    appt = Appointment.query.get_or_404(appt_id)
    if appt.doctor_id != current_user.doctor_profile.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('doctor.appointments'))
    appt.status = 'cancelled'
    db.session.commit()
    flash('Appointment cancelled.', 'info')
    return redirect(url_for('doctor.appointments'))


@doctor_bp.route('/appointment/<int:appt_id>/complete')
@login_required
@doctor_required
def complete_appointment(appt_id):
    """Mark an appointment as completed."""
    appt = Appointment.query.get_or_404(appt_id)
    if appt.doctor_id != current_user.doctor_profile.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('doctor.appointments'))
    appt.status = 'completed'
    db.session.commit()
    flash('Appointment marked as completed.', 'success')
    return redirect(url_for('doctor.appointments'))


@doctor_bp.route('/patients')
@login_required
@doctor_required
def patients():
    """View all patients who have had appointments with this doctor."""
    profile = current_user.doctor_profile
    patient_ids = db.session.query(Appointment.patient_id)\
        .filter_by(doctor_id=profile.id).distinct().all()
    patient_ids = [pid[0] for pid in patient_ids]
    patient_list = PatientProfile.query.filter(PatientProfile.id.in_(patient_ids)).all()
    return render_template('doctor/patients.html', patients=patient_list)


@doctor_bp.route('/records/add/<int:patient_id>', methods=['GET', 'POST'])
@login_required
@doctor_required
def add_record(patient_id):
    """Add a medical record for a patient."""
    patient = PatientProfile.query.get_or_404(patient_id)
    form = MedicalRecordForm()

    if form.validate_on_submit():
        record = MedicalRecord(
            patient_id=patient.id,
            doctor_id=current_user.doctor_profile.id,
            diagnosis=form.diagnosis.data,
            notes=form.notes.data
        )
        db.session.add(record)
        db.session.commit()
        flash('Medical record added. You can now add prescriptions.', 'success')
        return redirect(url_for('doctor.add_prescription', record_id=record.id))

    return render_template('doctor/add_record.html', form=form, patient=patient)


@doctor_bp.route('/prescription/add/<int:record_id>', methods=['GET', 'POST'])
@login_required
@doctor_required
def add_prescription(record_id):
    """Add prescriptions to a medical record."""
    record = MedicalRecord.query.get_or_404(record_id)
    if record.doctor_id != current_user.doctor_profile.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('doctor.dashboard'))

    form = PrescriptionForm()
    if form.validate_on_submit():
        rx = Prescription(
            record_id=record.id,
            medicine_name=form.medicine_name.data,
            dosage=form.dosage.data,
            duration=form.duration.data
        )
        db.session.add(rx)
        db.session.commit()
        flash('Prescription added.', 'success')
        return redirect(url_for('doctor.add_prescription', record_id=record.id))

    prescriptions = Prescription.query.filter_by(record_id=record.id).all()
    return render_template('doctor/add_prescription.html',
                           form=form, record=record, prescriptions=prescriptions)


@doctor_bp.route('/availability', methods=['GET', 'POST'])
@login_required
@doctor_required
def availability():
    """Set doctor availability schedule."""
    profile = current_user.doctor_profile
    form = DoctorAvailabilityForm()

    if form.validate_on_submit():
        profile.available_days = form.available_days.data
        profile.available_from = form.available_from.data
        profile.available_to = form.available_to.data
        db.session.commit()
        flash('Availability updated.', 'success')
        return redirect(url_for('doctor.availability'))

    elif request.method == 'GET':
        form.available_days.data = profile.available_days or ''
        form.available_from.data = profile.available_from or '09:00'
        form.available_to.data = profile.available_to or '17:00'

    return render_template('doctor/availability.html', form=form)
