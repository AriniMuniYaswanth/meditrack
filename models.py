"""
MediTrack Database Models
-------------------------
SQLAlchemy models for Users, Profiles, Appointments, Medical Records & Prescriptions.
"""
from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


# ── User ──────────────────────────────────────────────────────────────────────
class User(UserMixin, db.Model):
    """Base user model with role-based access (admin / doctor / patient)."""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='patient')  # admin, doctor, patient
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    doctor_profile = db.relationship('DoctorProfile', backref='user', uselist=False,
                                     cascade='all, delete-orphan')
    patient_profile = db.relationship('PatientProfile', backref='user', uselist=False,
                                      cascade='all, delete-orphan')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.name} ({self.role})>'


# ── Doctor Profile ────────────────────────────────────────────────────────────
class DoctorProfile(db.Model):
    """Extended profile for doctors: specialization, contact, availability."""
    __tablename__ = 'doctor_profiles'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    specialization = db.Column(db.String(100), default='General Physician')
    phone = db.Column(db.String(20))
    bio = db.Column(db.Text)
    available_days = db.Column(db.String(200))   # e.g. "Mon,Tue,Wed,Thu,Fri"
    available_from = db.Column(db.String(10))     # e.g. "09:00"
    available_to = db.Column(db.String(10))       # e.g. "17:00"

    # Relationships
    appointments = db.relationship('Appointment', backref='doctor_profile',
                                   foreign_keys='Appointment.doctor_id')

    def __repr__(self):
        return f'<DoctorProfile {self.user.name}>'


# ── Patient Profile ──────────────────────────────────────────────────────────
class PatientProfile(db.Model):
    """Extended profile for patients: personal & medical basics."""
    __tablename__ = 'patient_profiles'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    date_of_birth = db.Column(db.Date)
    gender = db.Column(db.String(10))
    phone = db.Column(db.String(20))
    address = db.Column(db.Text)
    blood_group = db.Column(db.String(5))

    # Relationships
    appointments = db.relationship('Appointment', backref='patient_profile',
                                   foreign_keys='Appointment.patient_id')
    medical_records = db.relationship('MedicalRecord', backref='patient_profile',
                                      foreign_keys='MedicalRecord.patient_id')

    def __repr__(self):
        return f'<PatientProfile {self.user.name}>'


# ── Appointment ──────────────────────────────────────────────────────────────
class Appointment(db.Model):
    """Appointment between a patient and a doctor."""
    __tablename__ = 'appointments'

    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient_profiles.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctor_profiles.id'), nullable=False)
    date = db.Column(db.Date, nullable=False)
    time = db.Column(db.String(10), nullable=False)          # e.g. "10:30"
    status = db.Column(db.String(20), default='pending')     # pending / approved / cancelled / completed
    reason = db.Column(db.Text)
    notes = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Appointment {self.id} – {self.status}>'


# ── Medical Record ───────────────────────────────────────────────────────────
class MedicalRecord(db.Model):
    """Electronic medical record tied to a patient visit."""
    __tablename__ = 'medical_records'

    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey('patient_profiles.id'), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey('doctor_profiles.id'), nullable=False)
    diagnosis = db.Column(db.Text, nullable=False)
    notes = db.Column(db.Text)
    date = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    prescriptions = db.relationship('Prescription', backref='medical_record',
                                    cascade='all, delete-orphan')
    doctor = db.relationship('DoctorProfile', backref='medical_records')

    def __repr__(self):
        return f'<MedicalRecord {self.id}>'


# ── Prescription ─────────────────────────────────────────────────────────────
class Prescription(db.Model):
    """Individual medicine entry within a medical record."""
    __tablename__ = 'prescriptions'

    id = db.Column(db.Integer, primary_key=True)
    record_id = db.Column(db.Integer, db.ForeignKey('medical_records.id'), nullable=False)
    medicine_name = db.Column(db.String(200), nullable=False)
    dosage = db.Column(db.String(100))
    duration = db.Column(db.String(100))

    def __repr__(self):
        return f'<Prescription {self.medicine_name}>'
