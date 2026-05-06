"""
MediTrack Forms
---------------
Flask-WTF form classes for registration, login, profiles, appointments, and records.
"""
from flask_wtf import FlaskForm
from wtforms import (StringField, PasswordField, SubmitField, TextAreaField,
                     SelectField, DateField, TimeField, HiddenField)
from wtforms.validators import DataRequired, Email, EqualTo, Length, Optional


# ── Auth Forms ────────────────────────────────────────────────────────────────
class RegistrationForm(FlaskForm):
    """Patient self-registration form."""
    name = StringField('Full Name', validators=[DataRequired(), Length(min=2, max=120)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirm Password',
                                     validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Register')


class LoginForm(FlaskForm):
    """Login form for all roles."""
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')


# ── Patient Forms ─────────────────────────────────────────────────────────────
class PatientProfileForm(FlaskForm):
    """Edit patient personal details."""
    name = StringField('Full Name', validators=[DataRequired(), Length(min=2, max=120)])
    phone = StringField('Phone', validators=[Optional(), Length(max=20)])
    date_of_birth = DateField('Date of Birth', validators=[Optional()])
    gender = SelectField('Gender', choices=[('', 'Select'), ('Male', 'Male'),
                                            ('Female', 'Female'), ('Other', 'Other')],
                         validators=[Optional()])
    blood_group = SelectField('Blood Group',
                              choices=[('', 'Select'), ('A+', 'A+'), ('A-', 'A-'),
                                       ('B+', 'B+'), ('B-', 'B-'), ('AB+', 'AB+'),
                                       ('AB-', 'AB-'), ('O+', 'O+'), ('O-', 'O-')],
                              validators=[Optional()])
    address = TextAreaField('Address', validators=[Optional(), Length(max=300)])
    submit = SubmitField('Save Changes')


class AppointmentForm(FlaskForm):
    """Book an appointment with a doctor."""
    doctor_id = SelectField('Select Doctor', coerce=int, validators=[DataRequired()])
    date = DateField('Preferred Date', validators=[DataRequired()])
    time = SelectField('Preferred Time',
                       choices=[('09:00', '09:00 AM'), ('09:30', '09:30 AM'),
                                ('10:00', '10:00 AM'), ('10:30', '10:30 AM'),
                                ('11:00', '11:00 AM'), ('11:30', '11:30 AM'),
                                ('12:00', '12:00 PM'), ('14:00', '02:00 PM'),
                                ('14:30', '02:30 PM'), ('15:00', '03:00 PM'),
                                ('15:30', '03:30 PM'), ('16:00', '04:00 PM'),
                                ('16:30', '04:30 PM')],
                       validators=[DataRequired()])
    reason = TextAreaField('Reason for Visit', validators=[Optional(), Length(max=500)])
    submit = SubmitField('Book Appointment')


# ── Doctor Forms ──────────────────────────────────────────────────────────────
class DoctorAvailabilityForm(FlaskForm):
    """Set doctor availability schedule."""
    available_days = StringField('Available Days (e.g. Mon,Tue,Wed)',
                                validators=[DataRequired()])
    available_from = StringField('Available From (e.g. 09:00)',
                                validators=[DataRequired()])
    available_to = StringField('Available To (e.g. 17:00)',
                               validators=[DataRequired()])
    submit = SubmitField('Update Schedule')


class MedicalRecordForm(FlaskForm):
    """Add a medical record for a patient."""
    diagnosis = TextAreaField('Diagnosis', validators=[DataRequired()])
    notes = TextAreaField('Clinical Notes', validators=[Optional()])
    submit = SubmitField('Save Record')


class PrescriptionForm(FlaskForm):
    """Add a prescription to a medical record."""
    medicine_name = StringField('Medicine Name', validators=[DataRequired(), Length(max=200)])
    dosage = StringField('Dosage', validators=[Optional(), Length(max=100)])
    duration = StringField('Duration', validators=[Optional(), Length(max=100)])
    submit = SubmitField('Add Prescription')


# ── Admin Forms ───────────────────────────────────────────────────────────────
class AddDoctorForm(FlaskForm):
    """Admin form to register a new doctor."""
    name = StringField('Full Name', validators=[DataRequired(), Length(min=2, max=120)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    specialization = StringField('Specialization', validators=[DataRequired(), Length(max=100)])
    phone = StringField('Phone', validators=[Optional(), Length(max=20)])
    submit = SubmitField('Add Doctor')
