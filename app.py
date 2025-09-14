import os
from flask import Flask,render_template,request,redirect,url_for,flash,session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash , check_password_hash
from functools import wraps
import time

app = Flask(__name__)


app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('SQLALCHEMY_DATABASE_URI', 'sqlite:///data.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = os.getenv('SQLALCHEMY_TRACK_MODIFICATION', False)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'laarchatbe')

db = SQLAlchemy()

db.init_app(app)

class Student(db.Model):
    __tablename__ = 'students'
    id = db.Column(db.Integer, primary_key=True)
    enroll_no = db.Column(db.String , unique=True , nullable = False) 
    name = db.Column(db.String , unique=False , nullable = False)
    password =db.Column(db.String , nullable = False)
    is_teacher = db.Column(db.Boolean, default=False)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Assignment(db.Model):
    __tablename__ = 'assignments'
    id = db.Column(db.Integer, primary_key=True)
    assignment = db.Column(db.String , nullable = False)
    description = db.Column(db.String )
    status = db.Column(db.String, default="not_started") #not_started, completed, in_progress
    
    student_id = db.Column(db.Integer,db.ForeignKey('students.id'))
    
with app.app_context():
    # db.drop_all()
    # time.sleep(1)
    
    db.create_all()

    
with app.app_context():
    if not Student.query.filter_by(name='teacher').first():
        teacher = Student(name='teacher', password=generate_password_hash('teacher'),enroll_no='teacher' ,is_teacher=True)
        db.session.add(teacher)
        db.session.commit()
        
def student_required(func):
    @wraps(func)
    def inner(*args, **kwargs):
        if not session.get('student_id'):
            flash('Please log in to continue.')
            return redirect(url_for('login'))
        return func(*args, **kwargs)
    return inner

        
def teacher_required(func):
    @wraps(func)
    def inner(*args, **kwargs):
        if not session.get('student_id'):
            flash('Please log in to continue.')
            return redirect(url_for('login'))
        student = Student.query.get(session['student_id'])
        if not student.is_teacher:
            flash('You are not authorise to veiw this page.')
            return redirect(url_for('index'))
        return func(*args, **kwargs)
    return inner        


@app.route('/')
@student_required
def index():
    if not session.get('student_id'):
        return redirect(url_for('login'))
    students = Student.query.get(session['student_id'])
    if not students:
        session.pop('student_id', None)
        return redirect(url_for('login'))
    
    else:
        return render_template('index.html', student = students)


@app.route('/login')
def login():
    return render_template('login.html')


@app.route('/login', methods=['post'])
def login_post():
    enroll_no = request.form.get('enroll_no')
    password = request.form.get('password')
    
    if password == '' or enroll_no == '':
        flash('enroll_no or password can not be empty')
        return redirect(url_for('login'))
    
    student = Student.query.filter_by(enroll_no=enroll_no).first()

    if not student or not check_password_hash(student.password,password):
        flash('Invalid enrollment number or password')
        return redirect(url_for('login'))
    
    session['student_id'] = student.id
    
    if student.is_teacher:
        flash('Logged in as teacher')
        return redirect(url_for('teacher'))
    
    flash('Logged in successfully')
    return redirect(url_for('index'))


@app.route('/register')
def register():
    return render_template('register.html')

@app.route('/register',methods=['post'])
def register_post():
    name = request.form.get('name')
    enroll_no = request.form.get('enroll_no')
   
    password = request.form.get('password')
    if name == '' or enroll_no == '' or password == '':
        flash('enrollment,name and password can not be empty')
        return redirect(url_for('register'))
    if Student.query.filter_by(enroll_no = enroll_no).first():
        flash('student with this enroll_no already exist. Please choose any other enroll_no')
        return redirect(url_for('register'))
    hashed_password = generate_password_hash(password)
    student = Student(enroll_no=enroll_no, password=hashed_password, name=name)
    db.session.add(student)
    db.session.commit()
    flash('student has succesfully registered')
    return redirect(url_for('login'))

@app.route("/teacher")
@teacher_required
def teacher():
    teacher = Student.query.get(session.get('student_id'))
    students = Student.query.all()
    if not teacher.is_teacher:
        flash('you are not authorized to veiw this page.')
        return redirect(url_for('index'))
    else:
        return render_template('teacher.html' , teacher=teacher, students=students)
  
@app.route("/assign_assignment", methods=['post'])
@teacher_required
def assign():
    student_ids = request.form.getlist('student_ids')
    
    print(student_ids)
    assignment = request.form.get('assignment_name', "  ")
    description = request.form.get('assignment_desc', " ")

    for student_id in student_ids:
        new_assignment = Assignment(
            assignment=assignment,
            description=description,
            student_id=student_id
        )
        db.session.add(new_assignment)
    db.session.commit()
    return redirect('/teacher')
  
@app.route('/profile')
def profile():
    student = Student.query.get(session['student_id'])
    return render_template('profile.html',student = student)


@app.route("/edit_profile" , methods = ['post'])
def edit_profile():
    student = Student.query.get(session['student_id'])
    name = request.form.get('name')
    enroll_no = request.form.get('enroll_no')
    if name == '' or enroll_no == '':
        flash('name and enroll_no can not be empty')
        return redirect(url_for('profile'))
    if Student.query.filter_by(enroll_no = enroll_no).first() and student.enroll_no != enroll_no:
        flash('enroll_no has been already taken')
        return redirect(url_for('profile'))
    student.name = name
    student.enroll_no = enroll_no
    db.session.commit()
    flash('peofile updated successfully')
    return redirect(url_for('profile'))

@app.route("/Change_Password" , methods = ['post'])
def Change_Password():
    student = Student.query.get(session['student_id'])
    
    if not student:
        flash('student does not found')
        return redirect(url_for('profile'))
    
    old_password = request.form.get('old_password')
    new_password = request.form.get('new_password')
    
    if not old_password or not new_password:
        flash('Password fields cannot be empty.')
        return redirect(url_for('profile'))
    
    if not check_password_hash(student.password, old_password):
        flash('invalid old password')
        return redirect(url_for('profile'))
    hashed_password = generate_password_hash(new_password)
    student.password = hashed_password
    db.session.commit()
    flash('pasword updated successfully')
    return redirect(url_for('profile'))
    
@app.route("/logout")
def logout():
    session.pop('student_id')
    flash('you have logged out succesfully')
    return redirect(url_for('index'))
    
    
@app.route('/assignments')
def assignments():
    return redirect(url_for('student_dashboard'))
      

@app.route('/student_dashboard')
def student_dashboard():
    student = Student.query.get(session['student_id'])
    assignments = Assignment.query.filter_by(student_id=student.id)

    return render_template('index.html', student = student, assignments=assignments)

@app.route('/update_status')
def update_status():
    assignemnt_id = request.args.get('id')
    assignemnt_status = request.args.get('status')
    assignment = Assignment.query.get(assignemnt_id)
    if assignment:
        assignment.status = assignemnt_status
        db.session.add(assignment)
        db.session.commit()
        flash('your status has been updated')
    return redirect(url_for('student_dashboard'))

if __name__=='__main__':
    app.run(debug=True, port='5001')