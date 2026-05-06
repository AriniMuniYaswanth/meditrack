"""
Admin Routes – Dashboard, Manage Doctors, Patients, Appointments, Users
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import db, User, DoctorProfile, PatientProfile, Appointment, MedicalRecord
from forms import AddDoctorForm
from functools import wraps

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')


def admin_required(f):
    """Decorator: only admins can access."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if current_user.role != 'admin':
            flash('Access denied.', 'danger')
            return redirect(url_for('auth.index'))
        return f(*args, **kwargs)
    return decorated


@admin_bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    """Admin dashboard with system-wide statistics."""
    stats = {
        'total_users': User.query.count(),
        'total_doctors': User.query.filter_by(role='doctor').count(),
        'total_patients': User.query.filter_by(role='patient').count(),
        'total_appointments': Appointment.query.count(),
        'pending_appointments': Appointment.query.filter_by(status='pending').count(),
        'completed_appointments': Appointment.query.filter_by(status='completed').count(),
        'total_records': MedicalRecord.query.count(),
    }
    recent_appts = Appointment.query.order_by(Appointment.created_at.desc()).limit(5).all()
    return render_template('admin/dashboard.html', stats=stats, recent_appts=recent_appts)


@admin_bp.route('/doctors')
@login_required
@admin_required
def doctors():
    """List all doctors."""
    doctor_list = User.query.filter_by(role='doctor').all()
    return render_template('admin/doctors.html', doctors=doctor_list)


@admin_bp.route('/doctors/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_doctor():
    """Register a new doctor."""
    form = AddDoctorForm()
    if form.validate_on_submit():
        if User.query.filter_by(email=form.email.data).first():
            flash('Email already registered.', 'warning')
        else:
            user = User(name=form.name.data, email=form.email.data, role='doctor')
            user.set_password(form.password.data)
            db.session.add(user)
            db.session.flush()

            profile = DoctorProfile(
                user_id=user.id,
                specialization=form.specialization.data,
                phone=form.phone.data
            )
            db.session.add(profile)
            db.session.commit()
            flash(f'Doctor {user.name} added successfully.', 'success')
            return redirect(url_for('admin.doctors'))

    return render_template('admin/add_doctor.html', form=form)


@admin_bp.route('/doctors/delete/<int:user_id>')
@login_required
@admin_required
def delete_doctor(user_id):
    """Remove a doctor from the system."""
    user = User.query.get_or_404(user_id)
    if user.role != 'doctor':
        flash('Invalid operation.', 'danger')
        return redirect(url_for('admin.doctors'))
    db.session.delete(user)
    db.session.commit()
    flash('Doctor removed.', 'info')
    return redirect(url_for('admin.doctors'))


@admin_bp.route('/patients')
@login_required
@admin_required
def patients():
    """List all patients."""
    page = request.args.get('page', 1, type=int)
    patient_list = User.query.filter_by(role='patient')\
        .paginate(page=page, per_page=15, error_out=False)
    return render_template('admin/patients.html', patients=patient_list)


@admin_bp.route('/appointments')
@login_required
@admin_required
def appointments():
    """View all appointments system-wide."""
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', 'all')

    query = Appointment.query
    if status_filter != 'all':
        query = query.filter_by(status=status_filter)

    appts = query.order_by(Appointment.date.desc())\
        .paginate(page=page, per_page=15, error_out=False)
    return render_template('admin/appointments.html',
                           appointments=appts, status_filter=status_filter)


@admin_bp.route('/users')
@login_required
@admin_required
def users():
    """Manage all users."""
    page = request.args.get('page', 1, type=int)
    user_list = User.query.order_by(User.created_at.desc())\
        .paginate(page=page, per_page=15, error_out=False)
    return render_template('admin/users.html', users=user_list)


@admin_bp.route('/users/delete/<int:user_id>')
@login_required
@admin_required
def delete_user(user_id):
    """Delete a user (cannot delete self)."""
    if user_id == current_user.id:
        flash('You cannot delete your own account.', 'danger')
        return redirect(url_for('admin.users'))
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    flash(f'User {user.name} deleted.', 'info')
    return redirect(url_for('admin.users'))
