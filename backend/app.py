from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, session
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from flask_cors import CORS
from werkzeug.utils import secure_filename
import os
from datetime import datetime, date
import json

from models import db, User, Startup, TeamMember, Investment, JobPosting, JobApplication, Connection

import os

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'your-secret-key-here-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///startuphub.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'static/uploads'

# Initialize extensions
db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
CORS(app)

# Create upload directory if it doesn't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        data = request.get_json() if request.is_json else request.form
        
        # Check if user already exists
        if User.query.filter_by(email=data['email']).first():
            return jsonify({'error': 'Email already registered'}), 400
        
        if User.query.filter_by(username=data['username']).first():
            return jsonify({'error': 'Username already taken'}), 400
        
        # Create new user
        user = User(
            username=data['username'],
            email=data['email'],
            first_name=data['first_name'],
            last_name=data['last_name'],
            user_type=data['user_type'],
            bio=data.get('bio', ''),
            location=data.get('location', ''),
            linkedin_url=data.get('linkedin_url', ''),
            github_url=data.get('github_url', ''),
            website_url=data.get('website_url', '')
        )
        user.set_password(data['password'])
        
        db.session.add(user)
        db.session.commit()
        
        login_user(user)
        return jsonify({'message': 'Registration successful', 'user': user.to_dict()}), 201
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        data = request.get_json() if request.is_json else request.form
        
        user = User.query.filter_by(email=data['email']).first()
        
        if user and user.check_password(data['password']):
            login_user(user)
            return jsonify({'message': 'Login successful', 'user': user.to_dict()}), 200
        else:
            return jsonify({'error': 'Invalid email or password'}), 401
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return jsonify({'message': 'Logged out successfully'}), 200

@app.route('/dashboard')
@login_required
def dashboard():
    if current_user.user_type == 'founder':
        return render_template('founder_dashboard.html')
    elif current_user.user_type == 'investor':
        return render_template('investor_dashboard.html')
    elif current_user.user_type == 'team_member':
        return render_template('team_dashboard.html')
    else:
        return redirect(url_for('index'))

# API Routes for Startups
@app.route('/api/startups', methods=['GET', 'POST'])
def startups():
    if request.method == 'POST':
        if not current_user.is_authenticated:
            return jsonify({'error': 'Authentication required'}), 401
        
        data = request.get_json()
        
        startup = Startup(
            name=data['name'],
            tagline=data.get('tagline', ''),
            description=data['description'],
            industry=data['industry'],
            stage=data['stage'],
            funding_goal=data.get('funding_goal'),
            equity_offered=data.get('equity_offered'),
            location=data.get('location', ''),
            website_url=data.get('website_url', ''),
            founded_date=datetime.strptime(data['founded_date'], '%Y-%m-%d').date() if data.get('founded_date') else None,
            looking_for_cofounders=data.get('looking_for_cofounders', False),
            looking_for_team=data.get('looking_for_team', False),
            looking_for_investment=data.get('looking_for_investment', False),
            founder_id=current_user.id
        )
        
        db.session.add(startup)
        db.session.commit()
        
        return jsonify({'message': 'Startup created successfully', 'startup': startup.to_dict()}), 201
    
    # GET request - fetch startups with filters
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    industry = request.args.get('industry')
    stage = request.args.get('stage')
    looking_for = request.args.get('looking_for')
    
    query = Startup.query.filter_by(is_active=True)
    
    if industry:
        query = query.filter_by(industry=industry)
    if stage:
        query = query.filter_by(stage=stage)
    if looking_for == 'investment':
        query = query.filter_by(looking_for_investment=True)
    elif looking_for == 'cofounders':
        query = query.filter_by(looking_for_cofounders=True)
    elif looking_for == 'team':
        query = query.filter_by(looking_for_team=True)
    
    startups = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'startups': [startup.to_dict() for startup in startups.items],
        'total': startups.total,
        'pages': startups.pages,
        'current_page': page
    })

@app.route('/api/startups/<int:startup_id>')
def get_startup(startup_id):
    startup = Startup.query.get_or_404(startup_id)
    return jsonify(startup.to_dict())

@app.route('/api/my-startups')
@login_required
def my_startups():
    startups = Startup.query.filter_by(founder_id=current_user.id).all()
    return jsonify([startup.to_dict() for startup in startups])

# API Routes for Investments
@app.route('/api/investments', methods=['GET', 'POST'])
@login_required
def investments():
    if request.method == 'POST':
        data = request.get_json()
        
        investment = Investment(
            amount=data['amount'],
            investment_type=data['investment_type'],
            equity_percentage=data.get('equity_percentage'),
            notes=data.get('notes', ''),
            investor_id=current_user.id,
            startup_id=data['startup_id']
        )
        
        db.session.add(investment)
        db.session.commit()
        
        return jsonify({'message': 'Investment proposal submitted', 'investment': investment.to_dict()}), 201
    
    # GET request
    if current_user.user_type == 'investor':
        investments = Investment.query.filter_by(investor_id=current_user.id).all()
    else:
        # For founders, show investments in their startups
        startup_ids = [s.id for s in current_user.founded_startups]
        investments = Investment.query.filter(Investment.startup_id.in_(startup_ids)).all()
    
    return jsonify([investment.to_dict() for investment in investments])

# API Routes for Job Postings
@app.route('/api/jobs', methods=['GET', 'POST'])
def jobs():
    if request.method == 'POST':
        if not current_user.is_authenticated:
            return jsonify({'error': 'Authentication required'}), 401
        
        data = request.get_json()
        
        job = JobPosting(
            title=data['title'],
            description=data['description'],
            requirements=data.get('requirements', ''),
            role_type=data['role_type'],
            experience_level=data.get('experience_level'),
            salary_min=data.get('salary_min'),
            salary_max=data.get('salary_max'),
            equity_offered=data.get('equity_offered'),
            location=data.get('location', ''),
            remote_allowed=data.get('remote_allowed', False),
            skills_required=data.get('skills_required', ''),
            startup_id=data['startup_id']
        )
        
        db.session.add(job)
        db.session.commit()
        
        return jsonify({'message': 'Job posting created', 'job': job.to_dict()}), 201
    
    # GET request
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    role_type = request.args.get('role_type')
    experience_level = request.args.get('experience_level')
    remote_only = request.args.get('remote_only', type=bool)
    
    query = JobPosting.query.filter_by(is_active=True)
    
    if role_type:
        query = query.filter_by(role_type=role_type)
    if experience_level:
        query = query.filter_by(experience_level=experience_level)
    if remote_only:
        query = query.filter_by(remote_allowed=True)
    
    jobs = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'jobs': [job.to_dict() for job in jobs.items],
        'total': jobs.total,
        'pages': jobs.pages,
        'current_page': page
    })

@app.route('/api/jobs/<int:job_id>/apply', methods=['POST'])
@login_required
def apply_job(job_id):
    data = request.get_json()
    
    # Check if already applied
    existing_application = JobApplication.query.filter_by(
        user_id=current_user.id,
        job_posting_id=job_id
    ).first()
    
    if existing_application:
        return jsonify({'error': 'Already applied to this job'}), 400
    
    application = JobApplication(
        cover_letter=data.get('cover_letter', ''),
        resume_url=data.get('resume_url', ''),
        user_id=current_user.id,
        job_posting_id=job_id
    )
    
    db.session.add(application)
    db.session.commit()
    
    return jsonify({'message': 'Application submitted successfully', 'application': application.to_dict()}), 201

# API Routes for Connections
@app.route('/api/connections', methods=['GET', 'POST'])
@login_required
def connections():
    if request.method == 'POST':
        data = request.get_json()
        
        # Check if connection already exists
        existing_connection = Connection.query.filter(
            ((Connection.requester_id == current_user.id) & (Connection.recipient_id == data['recipient_id'])) |
            ((Connection.requester_id == data['recipient_id']) & (Connection.recipient_id == current_user.id))
        ).first()
        
        if existing_connection:
            return jsonify({'error': 'Connection already exists'}), 400
        
        connection = Connection(
            message=data.get('message', ''),
            requester_id=current_user.id,
            recipient_id=data['recipient_id']
        )
        
        db.session.add(connection)
        db.session.commit()
        
        return jsonify({'message': 'Connection request sent', 'connection': connection.to_dict()}), 201
    
    # GET request
    sent_connections = Connection.query.filter_by(requester_id=current_user.id).all()
    received_connections = Connection.query.filter_by(recipient_id=current_user.id).all()
    
    return jsonify({
        'sent': [conn.to_dict() for conn in sent_connections],
        'received': [conn.to_dict() for conn in received_connections]
    })

@app.route('/api/connections/<int:connection_id>/respond', methods=['POST'])
@login_required
def respond_connection(connection_id):
    data = request.get_json()
    connection = Connection.query.get_or_404(connection_id)
    
    if connection.recipient_id != current_user.id:
        return jsonify({'error': 'Unauthorized'}), 403
    
    connection.status = data['status']  # 'accepted' or 'rejected'
    db.session.commit()
    
    return jsonify({'message': f'Connection {data["status"]}', 'connection': connection.to_dict()})

# API Routes for Users
@app.route('/api/users')
def users():
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    user_type = request.args.get('user_type')
    location = request.args.get('location')
    
    query = User.query.filter_by(is_active=True)
    
    if user_type:
        query = query.filter_by(user_type=user_type)
    if location:
        query = query.filter(User.location.contains(location))
    
    users = query.paginate(page=page, per_page=per_page, error_out=False)
    
    return jsonify({
        'users': [user.to_dict() for user in users.items],
        'total': users.total,
        'pages': users.pages,
        'current_page': page
    })

@app.route('/api/users/<int:user_id>')
def get_user(user_id):
    user = User.query.get_or_404(user_id)
    return jsonify(user.to_dict())

# Missing API endpoint for auth status
@app.route('/api/auth/status')
def auth_status():
    if current_user.is_authenticated:
        return jsonify(current_user.to_dict())
    else:
        return jsonify({'error': 'Not authenticated'}), 401

# Missing static pages routes
@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/startups')
def startups_page():
    return render_template('startups.html')

@app.route('/jobs')
def jobs_page():
    return render_template('jobs.html')

@app.route('/investors')
def investors_page():
    return render_template('investors.html')

@app.route('/cofounders')
def cofounders_page():
    return render_template('cofounders.html')

@app.route('/network')
def network_page():
    return render_template('network.html')

@app.route('/analytics')
def analytics_page():
    return render_template('analytics.html')

@app.route('/profile')
@login_required
def profile():
    return render_template('profile.html')

@app.route('/settings')
@login_required
def settings():
    return render_template('settings.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=False, host='0.0.0.0', port=port)