"""
MediTrack – Patient Appointment & Record Management System
-----------------------------------------------------------
Main application entry point.
Run:  python app.py
"""
from flask import Flask
from flask_login import LoginManager
from config import Config
from models import db, User, DoctorProfile

login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message_category = 'info'


def create_app():
    """Application factory."""
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialise extensions
    db.init_app(app)
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    # Register blueprints
    from routes.auth import auth_bp
    from routes.patient import patient_bp
    from routes.doctor import doctor_bp
    from routes.admin import admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(patient_bp)
    app.register_blueprint(doctor_bp)
    app.register_blueprint(admin_bp)

    # Create tables & seed default admin on first run
    with app.app_context():
        db.create_all()
        _seed_admin()

    return app


def _seed_admin():
    """Create a default admin account if none exists."""
    if not User.query.filter_by(role='admin').first():
        admin = User(name='Admin', email='admin@meditrack.com', role='admin')
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()
        print(' * Default admin created  →  admin@meditrack.com / admin123')


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000)
