from flask import Flask, render_template, request, redirect, url_for, flash, session, g
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import os
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'change-me-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get(
    'DATABASE_URI',
    'mysql+mysqlconnector://root:@localhost/tpms_db'
)
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'student_login'

# Database Models
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(20), nullable=False)  # 'admin' or 'student'

class Student(db.Model):
    usn = db.Column(db.String(10), primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    branch = db.Column(db.String(50), nullable=False)
    cgpa = db.Column(db.Float, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    phone = db.Column(db.String(15), nullable=False)
    skills = db.Column(db.Text)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    placements = db.relationship('Placement', backref='student', lazy=True, passive_deletes=True)

class Company(db.Model):
    cid = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(100), nullable=False)
    package = db.Column(db.Float, nullable=False)
    criteria = db.Column(db.Text, nullable=False)
    visit_date = db.Column(db.Date, nullable=False)
    username = db.Column(db.String(80), unique=True)  # For company login
    password_hash = db.Column(db.String(120))         # For company login
    placements = db.relationship('Placement', backref='company', lazy=True)

class Training(db.Model):
    tid = db.Column(db.Integer, primary_key=True)
    topic = db.Column(db.String(200), nullable=False)
    trainer = db.Column(db.String(100), nullable=False)
    date = db.Column(db.Date, nullable=False)
    description = db.Column(db.Text)

class Placement(db.Model):
    pid = db.Column(db.Integer, primary_key=True)
    usn = db.Column(db.String(10), db.ForeignKey('student.usn'), nullable=False)
    cid = db.Column(db.Integer, db.ForeignKey('company.cid'), nullable=False)
    status = db.Column(db.String(20), nullable=False)  # 'Applied', 'Selected', 'Rejected'
    application_date = db.Column(db.Date, nullable=False, default=datetime.utcnow)

class TrainingEnrollment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    usn = db.Column(db.String(10), db.ForeignKey('student.usn'))
    tid = db.Column(db.Integer, db.ForeignKey('training.tid'))
    student = db.relationship('Student', backref='enrollments')
    training = db.relationship('Training', backref='enrollments')

class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    usn = db.Column(db.String(10), db.ForeignKey('student.usn'))
    message = db.Column(db.Text, nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/dashboard')
@login_required
def dashboard():
    if current_user.role == 'admin':
        students = Student.query.all()
        companies = Company.query.all()
        placements = Placement.query.all()
        trainings = Training.query.all()
        return render_template(
            'admin_dashboard.html',
            students=students,
            companies=companies,
            placements=placements,
            trainings=trainings
        )
    else:
        student = Student.query.filter_by(user_id=current_user.id).first()
        placements = Placement.query.filter_by(usn=student.usn).all()
        companies = Company.query.all()
        applied_companies = [p.cid for p in placements]
        trainings = Training.query.all()
        enrollments = TrainingEnrollment.query.filter_by(usn=student.usn).all()
        enrolled_tids = [e.tid for e in enrollments]
        notifications = Notification.query.filter_by(usn=student.usn).order_by(Notification.created_at.desc()).all()
        for notif in notifications:
            notif.is_read = True
        db.session.commit()
        return render_template(
            'student_dashboard.html',
            student=student,
            placements=placements,
            companies=companies,
            applied_companies=applied_companies,
            trainings=trainings,
            enrolled_tids=enrolled_tids,
            notifications=notifications
        )

@app.route('/students')
@login_required
def students():
    if current_user.role != 'admin':
        return redirect(url_for('dashboard'))
    students = Student.query.all()
    return render_template('students.html', students=students)

@app.route('/companies')
@login_required
def companies():
    companies = Company.query.all()
    return render_template('companies.html', companies=companies)

@app.route('/trainings')
@login_required
def trainings():
    trainings = Training.query.all()
    return render_template('trainings.html', trainings=trainings)

@app.route('/placements')
@login_required
def placements():
    if current_user.role == 'admin':
        placements = Placement.query.all()
    else:
        student = Student.query.filter_by(user_id=current_user.id).first()
        placements = Placement.query.filter_by(usn=student.usn).all()
    # Attach company_name to each placement
    placements_with_company = []
    for placement in placements:
        company_name = placement.company.name if placement.company else ''
        placements_with_company.append({
            'usn': placement.usn,
            'company_name': company_name,
            'status': placement.status,
            'application_date': placement.application_date
        })
    return render_template('placements.html', placements=placements_with_company)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        usn = request.form.get('usn')
        name = request.form.get('name')
        branch = request.form.get('branch')
        cgpa = request.form.get('cgpa')
        email = request.form.get('email')
        phone = request.form.get('phone')
        skills = request.form.get('skills')
        username = request.form.get('username')
        password = request.form.get('password')

        # Check if username or email or usn already exists
        if User.query.filter_by(username=username).first():
            flash('Username already exists!')
            return render_template('register.html')
        if Student.query.filter_by(usn=usn).first():
            flash('USN already registered!')
            return render_template('register.html')
        if Student.query.filter_by(email=email).first():
            flash('Email already registered!')
            return render_template('register.html')

        # Create user
        user = User(
            username=username,
            password_hash=generate_password_hash(password),
            role='student'
        )
        db.session.add(user)
        db.session.commit()

        # Create student
        student = Student(
            usn=usn,
            name=name,
            branch=branch,
            cgpa=float(cgpa),
            email=email,
            phone=phone,
            skills=skills,
            user_id=user.id
        )
        db.session.add(student)
        db.session.commit()
        flash('Registration successful! Please log in.')
        return redirect(url_for('student_login'))
    return render_template('register.html')

@app.route('/apply_company/<int:cid>')
@login_required
def apply_company(cid):
    if current_user.role != 'student':
        flash('Only students can apply for companies.')
        return redirect(url_for('dashboard'))
    student = Student.query.filter_by(user_id=current_user.id).first()
    # Check if already applied
    existing = Placement.query.filter_by(usn=student.usn, cid=cid).first()
    if existing:
        flash('You have already applied to this company.')
    else:
        placement = Placement(
            usn=student.usn,
            cid=cid,
            status='Applied',
            application_date=datetime.utcnow()
        )
        db.session.add(placement)
        db.session.commit()
        flash('Application submitted successfully!')
    return redirect(url_for('dashboard'))

@app.route('/students/add', methods=['GET', 'POST'])
@login_required
def add_student():
    if current_user.role != 'admin':
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        usn = request.form.get('usn')
        name = request.form.get('name')
        branch = request.form.get('branch')
        cgpa = request.form.get('cgpa')
        email = request.form.get('email')
        phone = request.form.get('phone')
        skills = request.form.get('skills')
        # Check for duplicates
        if Student.query.filter_by(usn=usn).first():
            flash('USN already exists!')
            return render_template('add_student.html')
        if Student.query.filter_by(email=email).first():
            flash('Email already exists!')
            return render_template('add_student.html')
        student = Student(
            usn=usn,
            name=name,
            branch=branch,
            cgpa=float(cgpa),
            email=email,
            phone=phone,
            skills=skills
        )
        db.session.add(student)
        db.session.commit()
        flash('Student added successfully!')
        return redirect(url_for('students'))
    return render_template('add_student.html')

@app.route('/students/edit/<usn>', methods=['GET', 'POST'])
@login_required
def edit_student(usn):
    if current_user.role != 'admin':
        return redirect(url_for('dashboard'))
    student = Student.query.get_or_404(usn)
    if request.method == 'POST':
        student.name = request.form.get('name')
        student.branch = request.form.get('branch')
        student.cgpa = request.form.get('cgpa')
        student.email = request.form.get('email')
        student.phone = request.form.get('phone')
        student.skills = request.form.get('skills')
        db.session.commit()
        flash('Student updated successfully!')
        return redirect(url_for('students'))
    return render_template('edit_student.html', student=student)

@app.route('/students/delete/<usn>', methods=['POST'])
@login_required
def delete_student(usn):
    if current_user.role != 'admin':
        return redirect(url_for('dashboard'))

    # Find the student
    student = Student.query.filter_by(usn=usn).first()
    if not student:
        flash('Student not found.', 'danger')
        return redirect(url_for('students'))

    # Delete related placements
    for placement in Placement.query.filter_by(usn=usn).all():
        db.session.delete(placement)
    # Delete related training enrollments
    for enrollment in TrainingEnrollment.query.filter_by(usn=usn).all():
        db.session.delete(enrollment)
    # Delete related notifications
    for notif in Notification.query.filter_by(usn=usn).all():
        db.session.delete(notif)

    # Now delete the student
    db.session.delete(student)
    db.session.commit()
    flash('Student and related records deleted successfully!', 'success')
    return redirect(url_for('students'))

@app.route('/companies/add', methods=['GET', 'POST'])
@login_required
def add_company():
    if current_user.role != 'admin':
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        name = request.form.get('name')
        role = request.form.get('role')
        package = request.form.get('package')
        criteria = request.form.get('criteria')
        visit_date = request.form.get('visit_date')
        company = Company(
            name=name,
            role=role,
            package=float(package),
            criteria=criteria,
            visit_date=visit_date
        )
        db.session.add(company)
        db.session.commit()
        flash('Company added successfully!')
        return redirect(url_for('companies'))
    return render_template('add_company.html')

@app.route('/companies/edit/<int:cid>', methods=['GET', 'POST'])
@login_required
def edit_company(cid):
    if current_user.role != 'admin':
        return redirect(url_for('dashboard'))
    company = Company.query.get_or_404(cid)
    if request.method == 'POST':
        company.name = request.form.get('name')
        company.role = request.form.get('role')
        company.package = request.form.get('package')
        company.criteria = request.form.get('criteria')
        company.visit_date = request.form.get('visit_date')
        db.session.commit()
        flash('Company updated successfully!')
        return redirect(url_for('companies'))
    return render_template('edit_company.html', company=company)

@app.route('/companies/delete/<int:cid>', methods=['POST'])
@login_required
def delete_company(cid):
    if current_user.role != 'admin':
        return redirect(url_for('dashboard'))
    company = Company.query.get_or_404(cid)
    db.session.delete(company)
    db.session.commit()
    flash('Company deleted successfully!')
    return redirect(url_for('companies'))

@app.route('/trainings/add', methods=['GET', 'POST'])
@login_required
def add_training():
    if current_user.role != 'admin':
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        topic = request.form.get('topic')
        trainer = request.form.get('trainer')
        date = request.form.get('date')
        description = request.form.get('description')
        training = Training(
            topic=topic,
            trainer=trainer,
            date=date,
            description=description
        )
        db.session.add(training)
        db.session.commit()
        flash('Training added successfully!')
        return redirect(url_for('trainings'))
    return render_template('add_training.html')

@app.route('/trainings/edit/<int:tid>', methods=['GET', 'POST'])
@login_required
def edit_training(tid):
    if current_user.role != 'admin':
        return redirect(url_for('dashboard'))
    training = Training.query.get_or_404(tid)
    if request.method == 'POST':
        training.topic = request.form.get('topic')
        training.trainer = request.form.get('trainer')
        training.date = request.form.get('date')
        training.description = request.form.get('description')
        db.session.commit()
        flash('Training updated successfully!')
        return redirect(url_for('trainings'))
    return render_template('edit_training.html', training=training)

@app.route('/trainings/delete/<int:tid>', methods=['POST'])
@login_required
def delete_training(tid):
    if current_user.role != 'admin':
        return redirect(url_for('dashboard'))
    training = Training.query.get_or_404(tid)
    db.session.delete(training)
    db.session.commit()
    flash('Training deleted successfully!')
    return redirect(url_for('trainings'))

# Company login/logout helpers
@app.route('/company_login', methods=['GET', 'POST'])
def company_login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        company = Company.query.filter_by(username=username).first()
        if company and company.password_hash and check_password_hash(company.password_hash, password):
            session['company_id'] = company.cid
            flash('Logged in as company!')
            return redirect(url_for('company_dashboard'))
        flash('Invalid company credentials!')
    return render_template('company_login.html')

@app.route('/company_logout')
def company_logout():
    session.pop('company_id', None)
    flash('Logged out successfully!')
    return redirect(url_for('index'))

# Company dashboard to view and manage applications
@app.route('/company_dashboard')
def company_dashboard():
    company_id = session.get('company_id')
    if not company_id:
        return redirect(url_for('company_login'))
    company = Company.query.get(company_id)
    # Get all applications for this company
    placements = Placement.query.filter_by(cid=company_id).all()
    return render_template('company_dashboard.html', company=company, placements=placements)

# Accept/Reject student application
@app.route('/company/decision/<int:pid>/<string:decision>')
def company_decision(pid, decision):
    company_id = session.get('company_id')
    if not company_id:
        return redirect(url_for('company_login'))
    placement = Placement.query.get_or_404(pid)
    if placement.cid != company_id:
        flash('Unauthorized action!')
        return redirect(url_for('company_dashboard'))
    if decision == 'accept':
        placement.status = 'Selected'
        notif_msg = f"You have been selected by {placement.company.name}!"
    elif decision == 'reject':
        placement.status = 'Rejected'
        notif_msg = f"Your application to {placement.company.name} was rejected."
    db.session.commit()

    # Add notification for the student
    notification = Notification(usn=placement.usn, message=notif_msg)
    db.session.add(notification)
    db.session.commit()

    flash(f'Application {decision}ed!')
    return redirect(url_for('company_dashboard'))

@app.route('/company_register', methods=['GET', 'POST'])
def company_register():
    if request.method == 'POST':
        name = request.form.get('name')
        role = request.form.get('role')
        package = request.form.get('package')
        criteria = request.form.get('criteria')
        visit_date = request.form.get('visit_date')
        username = request.form.get('username')
        password = request.form.get('password')

        # Check if username already exists
        if Company.query.filter_by(username=username).first():
            flash('Username already exists!')
            return render_template('company_register.html')

        company = Company(
            name=name,
            role=role,
            package=float(package),
            criteria=criteria,
            visit_date=visit_date,
            username=username,
            password_hash=generate_password_hash(password)
        )
        db.session.add(company)
        db.session.commit()
        flash('Company registered successfully! Please log in.')
        return redirect(url_for('company_login'))
    return render_template('company_register.html')

@app.route('/enroll_training/<int:tid>')
@login_required
def enroll_training(tid):
    if current_user.role != 'student':
        flash('Only students can enroll in trainings.')
        return redirect(url_for('dashboard'))
    student = Student.query.filter_by(user_id=current_user.id).first()
    existing = TrainingEnrollment.query.filter_by(usn=student.usn, tid=tid).first()
    if existing:
        flash('Already enrolled in this training.')
    else:
        enrollment = TrainingEnrollment(usn=student.usn, tid=tid)
        db.session.add(enrollment)
        db.session.commit()
        flash('Enrolled successfully!')
    return redirect(url_for('dashboard'))

@app.route('/unenroll_training/<int:tid>')
@login_required
def unenroll_training(tid):
    if current_user.role != 'student':
        flash('Only students can unenroll from trainings.')
        return redirect(url_for('dashboard'))
    student = Student.query.filter_by(user_id=current_user.id).first()
    enrollment = TrainingEnrollment.query.filter_by(usn=student.usn, tid=tid).first()
    if enrollment:
        db.session.delete(enrollment)
        db.session.commit()
        flash('Unenrolled successfully!')
    return redirect(url_for('dashboard'))

@app.route('/admin_login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username, role='admin').first()
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            return redirect(url_for('dashboard'))
        flash('Invalid admin credentials!', 'danger')
    return render_template('admin_login.html')

@app.route('/student_login', methods=['GET', 'POST'])
def student_login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username, role='student').first()
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            return redirect(url_for('dashboard'))
        flash('Invalid student credentials!', 'danger')
    return render_template('student_login.html')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True) 