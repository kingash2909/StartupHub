from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(120), nullable=False)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    user_type = db.Column(db.String(20), nullable=False)  # 'founder', 'investor', 'team_member'
    profile_picture = db.Column(db.String(200), default='default.jpg')
    bio = db.Column(db.Text)
    location = db.Column(db.String(100))
    linkedin_url = db.Column(db.String(200))
    github_url = db.Column(db.String(200))
    website_url = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships
    founded_startups = db.relationship('Startup', backref='founder', lazy=True)
    investments = db.relationship('Investment', backref='investor', lazy=True)
    team_memberships = db.relationship('TeamMember', backref='user', lazy=True)
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'user_type': self.user_type,
            'bio': self.bio,
            'location': self.location,
            'linkedin_url': self.linkedin_url,
            'github_url': self.github_url,
            'website_url': self.website_url,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class Startup(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    tagline = db.Column(db.String(200))
    description = db.Column(db.Text, nullable=False)
    industry = db.Column(db.String(50), nullable=False)
    stage = db.Column(db.String(30), nullable=False)  # 'idea', 'mvp', 'early', 'growth', 'scale'
    funding_goal = db.Column(db.Float)
    funding_raised = db.Column(db.Float, default=0)
    equity_offered = db.Column(db.Float)
    location = db.Column(db.String(100))
    website_url = db.Column(db.String(200))
    logo_url = db.Column(db.String(200), default='default_startup.jpg')
    pitch_deck_url = db.Column(db.String(200))
    demo_url = db.Column(db.String(200))
    founded_date = db.Column(db.Date)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    looking_for_cofounders = db.Column(db.Boolean, default=False)
    looking_for_team = db.Column(db.Boolean, default=False)
    looking_for_investment = db.Column(db.Boolean, default=False)
    
    # Foreign Keys
    founder_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # Relationships
    team_members = db.relationship('TeamMember', backref='startup', lazy=True, cascade='all, delete-orphan')
    investments = db.relationship('Investment', backref='startup', lazy=True, cascade='all, delete-orphan')
    job_postings = db.relationship('JobPosting', backref='startup', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'tagline': self.tagline,
            'description': self.description,
            'industry': self.industry,
            'stage': self.stage,
            'funding_goal': self.funding_goal,
            'funding_raised': self.funding_raised,
            'equity_offered': self.equity_offered,
            'location': self.location,
            'website_url': self.website_url,
            'logo_url': self.logo_url,
            'founded_date': self.founded_date.isoformat() if self.founded_date else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'looking_for_cofounders': self.looking_for_cofounders,
            'looking_for_team': self.looking_for_team,
            'looking_for_investment': self.looking_for_investment,
            'founder': self.founder.to_dict() if self.founder else None
        }

class TeamMember(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    role = db.Column(db.String(50), nullable=False)
    equity_percentage = db.Column(db.Float)
    salary = db.Column(db.Float)
    is_cofounder = db.Column(db.Boolean, default=False)
    joined_date = db.Column(db.Date, default=datetime.utcnow)
    status = db.Column(db.String(20), default='active')  # 'active', 'inactive', 'left'
    
    # Foreign Keys
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    startup_id = db.Column(db.Integer, db.ForeignKey('startup.id'), nullable=False)
    
    def to_dict(self):
        return {
            'id': self.id,
            'role': self.role,
            'equity_percentage': self.equity_percentage,
            'salary': self.salary,
            'is_cofounder': self.is_cofounder,
            'joined_date': self.joined_date.isoformat() if self.joined_date else None,
            'status': self.status,
            'user': self.user.to_dict() if self.user else None,
            'startup': self.startup.to_dict() if self.startup else None
        }

class Investment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    amount = db.Column(db.Float, nullable=False)
    investment_type = db.Column(db.String(30), nullable=False)  # 'seed', 'series_a', 'series_b', 'angel'
    equity_percentage = db.Column(db.Float)
    investment_date = db.Column(db.Date, default=datetime.utcnow)
    status = db.Column(db.String(20), default='pending')  # 'pending', 'approved', 'completed', 'rejected'
    notes = db.Column(db.Text)
    
    # Foreign Keys
    investor_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    startup_id = db.Column(db.Integer, db.ForeignKey('startup.id'), nullable=False)
    
    def to_dict(self):
        return {
            'id': self.id,
            'amount': self.amount,
            'investment_type': self.investment_type,
            'equity_percentage': self.equity_percentage,
            'investment_date': self.investment_date.isoformat() if self.investment_date else None,
            'status': self.status,
            'notes': self.notes,
            'investor': self.investor.to_dict() if self.investor else None,
            'startup': self.startup.to_dict() if self.startup else None
        }

class JobPosting(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    requirements = db.Column(db.Text)
    role_type = db.Column(db.String(30), nullable=False)  # 'full_time', 'part_time', 'contract', 'cofounder'
    experience_level = db.Column(db.String(20))  # 'entry', 'mid', 'senior', 'lead'
    salary_min = db.Column(db.Float)
    salary_max = db.Column(db.Float)
    equity_offered = db.Column(db.Float)
    location = db.Column(db.String(100))
    remote_allowed = db.Column(db.Boolean, default=False)
    skills_required = db.Column(db.Text)  # JSON string of skills
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    
    # Foreign Keys
    startup_id = db.Column(db.Integer, db.ForeignKey('startup.id'), nullable=False)
    
    # Relationships
    applications = db.relationship('JobApplication', backref='job_posting', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'requirements': self.requirements,
            'role_type': self.role_type,
            'experience_level': self.experience_level,
            'salary_min': self.salary_min,
            'salary_max': self.salary_max,
            'equity_offered': self.equity_offered,
            'location': self.location,
            'remote_allowed': self.remote_allowed,
            'skills_required': self.skills_required,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'is_active': self.is_active,
            'startup': self.startup.to_dict() if self.startup else None
        }

class JobApplication(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    cover_letter = db.Column(db.Text)
    resume_url = db.Column(db.String(200))
    status = db.Column(db.String(20), default='pending')  # 'pending', 'reviewed', 'interview', 'accepted', 'rejected'
    applied_date = db.Column(db.DateTime, default=datetime.utcnow)
    notes = db.Column(db.Text)
    
    # Foreign Keys
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    job_posting_id = db.Column(db.Integer, db.ForeignKey('job_posting.id'), nullable=False)
    
    # Relationships
    applicant = db.relationship('User', backref='job_applications')
    
    def to_dict(self):
        return {
            'id': self.id,
            'cover_letter': self.cover_letter,
            'resume_url': self.resume_url,
            'status': self.status,
            'applied_date': self.applied_date.isoformat() if self.applied_date else None,
            'notes': self.notes,
            'applicant': self.applicant.to_dict() if self.applicant else None,
            'job_posting': self.job_posting.to_dict() if self.job_posting else None
        }

class Connection(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    status = db.Column(db.String(20), default='pending')  # 'pending', 'accepted', 'rejected'
    message = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Foreign Keys
    requester_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    recipient_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    
    # Relationships
    requester = db.relationship('User', foreign_keys=[requester_id], backref='sent_connections')
    recipient = db.relationship('User', foreign_keys=[recipient_id], backref='received_connections')
    
    def to_dict(self):
        return {
            'id': self.id,
            'status': self.status,
            'message': self.message,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'requester': self.requester.to_dict() if self.requester else None,
            'recipient': self.recipient.to_dict() if self.recipient else None
        }