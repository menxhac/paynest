from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import json
import os
from datetime import datetime, timedelta
import hashlib
import secrets
import random
from flask_mail import Mail, Message

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)

# Configuration
app.config['JSON_AS_ASCII'] = False

# ========================================
# Flask-Mail Configuration
# ========================================
# UPDATE THESE WITH YOUR EMAIL & APP PASSWORD
# IMPORTANT: Use environment variables instead of hardcoding!
app.config['MAIL_SERVER'] = 'smtp-relay.brevo.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USE_SSL'] = False
app.config['MAIL_USERNAME'] = 'a94fee001@smtp-brevo.com'  # Your sender email
app.config['MAIL_PASSWORD'] = 'IGH4Wh6ZsSBRLTY7'   # Your Gmail App Password

mail = Mail(app)

# ========================================
# Email Templates (HTML - Clean & Professional)
# ========================================

def get_verify_email_html(name, code):
    """HTML template for email verification"""
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <style>
            body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #f4f7f6; margin: 0; padding: 0; }}
            .container {{ max-width: 600px; margin: 40px auto; background: #ffffff; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
            .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
            .header h1 {{ color: #ffffff; margin: 0; font-size: 28px; }}
            .content {{ padding: 40px; text-align: center; }}
            .code-box {{ background: #f8f9fa; border: 2px dashed #667eea; padding: 20px; margin: 20px 0; border-radius: 8px; }}
            .code {{ font-size: 36px; font-weight: bold; color: #667eea; letter-spacing: 5px; }}
            .button {{ display: inline-block; background: #667eea; color: #ffffff; padding: 12px 30px; text-decoration: none; border-radius: 25px; margin-top: 20px; font-weight: 500; }}
            .footer {{ padding: 20px; text-align: center; color: #999; font-size: 12px; border-top: 1px solid #eee; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🔐 PayNest</h1>
            </div>
            <div class="content">
                <h2>Hello, {name}!</h2>
                <p>Welcome to PayNest! Please verify your email address to get started.</p>
                <div class="code-box">
                    <p style="margin: 0 0 10px 0; color: #666;">Your verification code:</p>
                    <div class="code">{code}</div>
                </div>
                <p style="color: #666; font-size: 14px;">This code expires in 30 minutes.</p>
                <p style="color: #999; font-size: 12px;">If you didn't create this account, please ignore this email.</p>
            </div>
            <div class="footer">
                <p>© 2024 PayNest. All rights reserved.</p>
            </div>
        </div>
    </body>
    </html>
    """

def get_welcome_email_html(name):
    """HTML template for welcome email (after verification)"""
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <style>
            body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #f4f7f6; margin: 0; padding: 0; }}
            .container {{ max-width: 600px; margin: 40px auto; background: #ffffff; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
            .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
            .header h1 {{ color: #ffffff; margin: 0; font-size: 28px; }}
            .content {{ padding: 40px; text-align: center; }}
            .icon {{ font-size: 60px; margin-bottom: 20px; }}
            .button {{ display: inline-block; background: #667eea; color: #ffffff; padding: 12px 30px; text-decoration: none; border-radius: 25px; margin-top: 20px; font-weight: 500; }}
            .footer {{ padding: 20px; text-align: center; color: #999; font-size: 12px; border-top: 1px solid #eee; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🎉 PayNest</h1>
            </div>
            <div class="content">
                <div class="icon">✅</div>
                <h2>Welcome aboard, {name}!</h2>
                <p>Your PayNest account has been verified successfully.</p>
                <p>You can now:</p>
                <ul style="text-align: left; color: #666;">
                    <li>Browse and apply for jobs</li>
                    <li>Save your favorite listings</li>
                    <li>Update your profile</li>
                    <li>And much more!</li>
                </ul>
                <a href="https://paynest.earn@gmail.com" class="button">Start Exploring</a>
            </div>
            <div class="footer">
                <p>© 2024 PayNest. All rights reserved.</p>
            </div>
        </div>
    </body>
    </html>
    """

def get_password_reset_email_html(name, code):
    """HTML template for password reset"""
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <style>
            body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #f4f7f6; margin: 0; padding: 0; }}
            .container {{ max-width: 600px; margin: 40px auto; background: #ffffff; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
            .header {{ background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
            .header h1 {{ color: #ffffff; margin: 0; font-size: 28px; }}
            .content {{ padding: 40px; text-align: center; }}
            .code-box {{ background: #f8f9fa; border: 2px dashed #f5576c; padding: 20px; margin: 20px 0; border-radius: 8px; }}
            .code {{ font-size: 36px; font-weight: bold; color: #f5576c; letter-spacing: 5px; }}
            .warning {{ background: #fff3cd; border-left: 4px solid #ffc107; padding: 15px; margin: 20px 0; text-align: left; border-radius: 4px; }}
            .footer {{ padding: 20px; text-align: center; color: #999; font-size: 12px; border-top: 1px solid #eee; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🔓 PayNest</h1>
            </div>
            <div class="content">
                <h2>Hello, {name}!</h2>
                <p>We received a request to reset your PayNest password.</p>
                <div class="code-box">
                    <p style="margin: 0 0 10px 0; color: #666;">Your reset code:</p>
                    <div class="code">{code}</div>
                </div>
                <p style="color: #666; font-size: 14px;">This code expires in 30 minutes.</p>
                <div class="warning">
                    <strong>⚠️ Security Notice:</strong>
                    <ul style="margin: 10px 0 0 0; padding-left: 20px;">
                        <li>Never share this code with anyone</li>
                        <li>PayNest will never ask for your password</li>
                        <li>If you didn't request this, please ignore this email</li>
                    </ul>
                </div>
            </div>
            <div class="footer">
                <p>© 2024 PayNest. All rights reserved.</p>
            </div>
        </div>
    </body>
    </html>
    """

def get_password_changed_email_html(name):
    """HTML template for password changed confirmation"""
    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <style>
            body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #f4f7f6; margin: 0; padding: 0; }}
            .container {{ max-width: 600px; margin: 40px auto; background: #ffffff; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
            .header {{ background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
            .header h1 {{ color: #ffffff; margin: 0; font-size: 28px; }}
            .content {{ padding: 40px; text-align: center; }}
            .icon {{ font-size: 60px; margin-bottom: 20px; }}
            .info-box {{ background: #e8f5e9; border-left: 4px solid #4caf50; padding: 15px; margin: 20px 0; text-align: left; border-radius: 4px; }}
            .footer {{ padding: 20px; text-align: center; color: #999; font-size: 12px; border-top: 1px solid #eee; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🔐 PayNest</h1>
            </div>
            <div class="content">
                <div class="icon">🔒</div>
                <h2>Password Changed Successfully!</h2>
                <p>Hello, {name}! Your password has been updated successfully.</p>
                <div class="info-box">
                    <strong>✓ What changed:</strong>
                    <ul style="margin: 10px 0 0 0; padding-left: 20px;">
                        <li>Your password was just updated</li>
                        <li>If this wasn't you, reset your password immediately</li>
                    </ul>
                </div>
                <p style="color: #999; font-size: 12px;">If you did change your password, no further action is needed.</p>
            </div>
            <div class="footer">
                <p>© 2024 PayNest. All rights reserved.</p>
            </div>
        </div>
    </body>
    </html>
    """

# ========================================
# Email Sending Functions
# ========================================

def send_verification_email(email, code, name="User"):
    """Send verification email with HTML template"""
    try:
        msg = Message(
            subject="🔐 Verify your PayNest account",
            sender=app.config['MAIL_USERNAME'],
            recipients=[email],
            html=get_verify_email_html(name, code)
        )
        mail.send(msg)
        return True
    except Exception as e:
        print(f"Email send error: {e}")
        return False

def send_welcome_email(email, name):
    """Send welcome email after successful verification"""
    try:
        msg = Message(
            subject="🎉 Welcome to PayNest!",
            sender=app.config['MAIL_USERNAME'],
            recipients=[email],
            html=get_welcome_email_html(name)
        )
        mail.send(msg)
        return True
    except Exception as e:
        print(f"Welcome email error: {e}")
        return False

def send_password_reset_email(email, code, name="User"):
    """Send password reset email with HTML template"""
    try:
        msg = Message(
            subject="🔓 Reset your PayNest password",
            sender=app.config['MAIL_USERNAME'],
            recipients=[email],
            html=get_password_reset_email_html(name, code)
        )
        mail.send(msg)
        return True
    except Exception as e:
        print(f"Password reset email error: {e}")
        return False

def send_password_changed_email(email, name):
    """Send password changed confirmation email"""
    try:
        msg = Message(
            subject="🔐 PayNest Password Changed",
            sender=app.config['MAIL_USERNAME'],
            recipients=[email],
            html=get_password_changed_email_html(name)
        )
        mail.send(msg)
        return True
    except Exception as e:
        print(f"Password changed email error: {e}")
        return False

def generate_verification_code():
    """Generate 6-digit verification code"""
    return str(random.randint(100000, 999999))

# ========================================
# Data file paths
# ========================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
JOBS_FILE = os.path.join(BASE_DIR, 'jobs.json')
PENDING_FILE = os.path.join(BASE_DIR, 'pending_jobs.json')
USERS_FILE = os.path.join(BASE_DIR, 'users.json')
PENDING_USERS_FILE = os.path.join(BASE_DIR, 'pending_users.json')

# ========================================
# Helper Functions
# ========================================

def load_json(filepath, default_data=None):
    """Load JSON file or return default"""
    if default_data is None:
        default_data = []
    if os.path.exists(filepath):
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return default_data
    return default_data

def save_json(filepath, data):
    """Save data to JSON file"""
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4, ensure_ascii=False)

def hash_password(password):
    """Hash password using SHA256"""
    return hashlib.sha256(password.encode()).hexdigest()

def get_current_user():
    """Get current logged in user from session"""
    if 'user_id' in session:
        users = load_json(USERS_FILE)
        for user in users:
            if user.get('id') == session['user_id']:
                return user
    return None

def is_admin():
    """Check if current user is admin"""
    user = get_current_user()
    return user and user.get('role') == 'admin'

def update_user(user_id, updates):
    """Update user data"""
    users = load_json(USERS_FILE)
    for user in users:
        if user.get('id') == user_id:
            user.update(updates)
            break
    save_json(USERS_FILE, users)
    return True

def find_user_by_email(email):
    """Find user by email address"""
    users = load_json(USERS_FILE)
    for user in users:
        if user.get('email') == email:
            return user
    return None

# ========================================
# Routes
# ========================================

@app.route('/')
def gate():
    """Welcome gate page"""
    return render_template('gate.html')

@app.route('/terms')
def terms():
    """Terms and Conditions page"""
    return render_template('terms.html')

@app.route('/home')
@app.route('/index')
def index():
    """Home page with job categories overview"""
    jobs_data = load_json(JOBS_FILE)
    # Group jobs by category
    categories = {}
    for job in jobs_data:
        cat = job.get('category', 'Other')
        if cat not in categories:
            categories[cat] = []
        categories[cat].append(job)
    return render_template('index.html', categories=categories, jobs=jobs_data)

@app.route('/jobs')
def jobs():
    """Jobs page with all categories and search"""
    jobs_data = load_json(JOBS_FILE)
    
    # Get filter from query params
    category_filter = request.args.get('category', 'all')
    search_query = request.args.get('search', '').strip()
    
    # Start with all jobs
    filtered_jobs = jobs_data
    
    # Apply category filter
    if category_filter != 'all':
        filtered_jobs = [j for j in filtered_jobs if j.get('category') == category_filter]
    
    # Apply search filter (search in title, company, description, category)
    if search_query:
        search_lower = search_query.lower()
        filtered_jobs = [
            j for j in filtered_jobs 
            if search_lower in j.get('title', '').lower() 
            or search_lower in j.get('company', '').lower()
            or search_lower in j.get('description', '').lower()
            or search_lower in j.get('category', '').lower()
            or search_lower in j.get('earnings', '').lower()
        ]
    
    # Get saved job IDs for current user
    saved_job_ids = []
    user = get_current_user()
    if user:
        saved_job_ids = user.get('saved_jobs', [])
    
    return render_template('jobs.html', jobs=filtered_jobs, current_category=category_filter, saved_job_ids=saved_job_ids, search_query=search_query)

@app.route('/job/<job_id>')
def job_detail(job_id):
    """Single job detail page"""
    # Check if user is logged in - if not, redirect to login
    user = get_current_user()
    if not user:
        return redirect(url_for('login') + '?next=' + request.path)
    
    jobs_data = load_json(JOBS_FILE)
    job = None
    for j in jobs_data:
        if str(j.get('id')) == str(job_id):
            job = j
            break
    # Get saved job IDs for current user
    saved_job_ids = user.get('saved_jobs', [])
    if not job:
        return render_template('job_detail.html', job=None, error="Job not found", saved_job_ids=saved_job_ids)
    return render_template('job_detail.html', job=job, saved_job_ids=saved_job_ids)

@app.route('/apply-job/<job_id>', methods=['POST'])
def apply_job(job_id):
    """Apply for a job - requires login"""
    user = get_current_user()
    if not user:
        return redirect(url_for('login'))
    # Check if email is verified
    if not user.get('verified', False):
        return redirect(url_for('verify_email'))
    # Add job to user's applied jobs list
    jobs_applied = user.get('jobs_applied', [])
    if job_id not in jobs_applied:
        jobs_applied.append(job_id)
        update_user(user['id'], {'jobs_applied': jobs_applied})
    return redirect(url_for('job_detail', job_id=job_id))

@app.route('/toggle-save/<job_id>', methods=['POST'])
def toggle_save(job_id):
    """Toggle save/unsave a job"""
    user = get_current_user()
    if not user:
        # Redirect to login page with return URL
        return redirect(url_for('login') + '?next=' + request.path)
    saved_jobs = user.get('saved_jobs', [])
    is_saved = job_id in saved_jobs
    if is_saved:
        saved_jobs.remove(job_id)
        saved = False
        message = 'Job removed from saved'
    else:
        saved_jobs.append(job_id)
        saved = True
        message = 'Job saved successfully'
    update_user(user['id'], {'saved_jobs': saved_jobs})
    return jsonify({'success': True, 'message': message, 'saved': saved})

@app.route('/upload', methods=['GET', 'POST'])
def upload_job():
    """Submit a new job (public)"""
    if request.method == 'POST':
        data = request.form
        new_job = {
            'id': str(datetime.now().timestamp()),
            'title': data.get('title', ''),
            'company': data.get('company', ''),
            'category': data.get('category', 'Side Hustles'),
            'description': data.get('description', ''),
            'requirements': data.get('requirements', ''),
            'earnings': data.get('earnings', ''),
            # NEW APPLICATION FIELDS
            'apply_email': data.get('apply_email', ''),
            'apply_whatsapp': data.get('apply_whatsapp', ''),
            'apply_telegram': data.get('apply_telegram', ''),
            'apply_link': data.get('apply_link', ''),
            'how_to_apply': data.get('how_to_apply', ''),
            'created_at': datetime.now().isoformat(),
            'status': 'pending'
        }
        # Save to pending
        pending_jobs = load_json(PENDING_FILE)
        pending_jobs.append(new_job)
        save_json(PENDING_FILE, pending_jobs)
        return render_template('upload.html', success=True)
    return render_template('upload.html')

# ========================================
# Admin Routes
# ========================================

@app.route('/admin')
def admin_panel():
    """Admin approval panel"""
    if not is_admin():
        return redirect(url_for('login'))
    pending_jobs = load_json(PENDING_FILE)
    approved_jobs = load_json(JOBS_FILE)
    users = load_json(USERS_FILE)
    # Calculate stats
    stats = {
        'total_jobs': len(approved_jobs),
        'pending_jobs': len(pending_jobs),
        'total_users': len(users),
        'admin_users': len([u for u in users if u.get('role') == 'admin'])
    }
    return render_template('admin.html', pending=pending_jobs, approved=approved_jobs, stats=stats)

@app.route('/admin/approve/<job_id>', methods=['POST'])
def approve_job(job_id):
    """Approve a pending job"""
    if not is_admin():
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    pending_jobs = load_json(PENDING_FILE)
    approved_jobs = load_json(JOBS_FILE)
    for job in pending_jobs:
        if str(job.get('id')) == str(job_id):
            job['status'] = 'approved'
            job['approved_at'] = datetime.now().isoformat()
            approved_jobs.append(job)
            pending_jobs.remove(job)
            break
    save_json(PENDING_FILE, pending_jobs)
    save_json(JOBS_FILE, approved_jobs)
    return jsonify({'success': True, 'message': 'Job approved successfully!'})

@app.route('/admin/reject/<job_id>', methods=['POST'])
def reject_job(job_id):
    """Reject a pending job"""
    if not is_admin():
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    pending_jobs = load_json(PENDING_FILE)
    for job in pending_jobs:
        if str(job.get('id')) == str(job_id):
            pending_jobs.remove(job)
            break
    save_json(PENDING_FILE, pending_jobs)
    return jsonify({'success': True, 'message': 'Job rejected!'})

@app.route('/admin/delete/<job_id>', methods=['POST'])
def delete_job(job_id):
    """Delete an approved job"""
    if not is_admin():
        return jsonify({'success': False, 'message': 'Unauthorized'}), 401
    jobs = load_json(JOBS_FILE)
    jobs = [j for j in jobs if str(j.get('id')) != str(job_id)]
    save_json(JOBS_FILE, jobs)
    return jsonify({'success': True, 'message': 'Job deleted successfully!'})

@app.route('/admin/edit/<job_id>', methods=['GET', 'POST'])
def edit_job(job_id):
    """Edit an approved job"""
    if not is_admin():
        return redirect(url_for('login'))
    jobs = load_json(JOBS_FILE)
    job = None
    for j in jobs:
        if str(j.get('id')) == str(job_id):
            job = j
            break
    if not job:
        return redirect(url_for('admin_panel'))
    if request.method == 'POST':
        data = request.form
        for j in jobs:
            if str(j.get('id')) == str(job_id):
                j['title'] = data.get('title', j.get('title', ''))
                j['company'] = data.get('company', j.get('company', ''))
                j['category'] = data.get('category', j.get('category', 'Side Hustles'))
                j['description'] = data.get('description', j.get('description', ''))
                j['requirements'] = data.get('requirements', j.get('requirements', ''))
                j['earnings'] = data.get('earnings', j.get('earnings', ''))
                # NEW APPLICATION FIELDS
                j['apply_email'] = data.get('apply_email', j.get('apply_email', ''))
                j['apply_whatsapp'] = data.get('apply_whatsapp', j.get('apply_whatsapp', ''))
                j['apply_telegram'] = data.get('apply_telegram', j.get('apply_telegram', ''))
                j['apply_link'] = data.get('apply_link', j.get('apply_link', ''))
                j['how_to_apply'] = data.get('how_to_apply', j.get('how_to_apply', ''))
                j['updated_at'] = datetime.now().isoformat()
                break
        save_json(JOBS_FILE, jobs)
        return redirect(url_for('admin_panel'))
    return render_template('edit_job.html', job=job)

# ========================================
# Auth Routes
# ========================================

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Login page"""
    if request.method == 'POST':
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'message': 'Invalid request data'}), 400
        
        email = data.get('email', '').strip()
        password = data.get('password', '').strip()
        
        # Validate inputs
        if not email or not password:
            return jsonify({
                'success': False, 
                'message': 'Please enter both email and password'
            }), 400
        
        users = load_json(USERS_FILE)
        user = None
        
        # Find user
        for u in users:
            if u.get('email') == email:
                user = u
                break
        
        # UPDATED: Check if user doesn't exist
        if not user:
            return jsonify({
                'success': False, 
                'message': 'User not found'
            }), 401
        
        # Check password
        if user.get('password') != hash_password(password):
            return jsonify({
                'success': False, 
                'message': 'Invalid email or password'
            }), 401
        
        # Check if email is verified
        if not user.get('verified', False):
            session['pending_verification_email'] = email
            return jsonify({
                'success': False,
                'message': 'Please verify your email first',
                'redirect': url_for('verify_email')
            }), 401
        
        # Login successful
        session['user_id'] = user.get('id')
        session['user_name'] = user.get('name')
        session['user_role'] = user.get('role', 'user')
        
        if user.get('role') == 'admin':
            return jsonify({
                'success': True,
                'message': 'Welcome Admin!',
                'redirect': url_for('account')
            })
        else:
            return jsonify({
                'success': True,
                'message': 'Login successful!',
                'redirect': url_for('index')
            })
    
    return render_template('login.html')


@app.route('/signup', methods=['GET', 'POST'])
def signup():
    """Signup page"""
    if request.method == 'POST':
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'message': 'Invalid request data'}), 400
        
        name = data.get('name', '').strip()
        email = data.get('email', '').strip()
        password = data.get('password', '')
        
        # Validate inputs
        if not name or not email or not password:
            return jsonify({
                'success': False, 
                'message': 'Please fill in all fields'
            }), 400
        
        # UPDATED: Password must be at least 8 characters (was 6)
        if len(password) < 8:
            return jsonify({
                'success': False, 
                'message': 'Password must be at least 8 characters'
            }), 400
        
        users = load_json(USERS_FILE)
        
        # Check if email already exists (including verified users)
        for user in users:
            if user.get('email') == email:
                if user.get('verified', False):
                    # UPDATED: Return specific message for existing verified user
                    return jsonify({
                        'success': False, 
                        'message': 'Account already verified'
                    }), 400
                else:
                    # User exists but not verified - can resend code
                    return jsonify({
                        'success': False, 
                        'message': 'Email already registered'
                    }), 400
        
        # Generate verification code
        verification_code = generate_verification_code()
        
        # Create new user (not verified yet)
        new_user = {
            'id': str(datetime.now().timestamp()),
            'name': name,
            'email': email,
            'password': hash_password(password),
            'role': 'user',
            'created_at': datetime.now().isoformat(),
            'bio': '',
            'phone': '',
            'location': '',
            'skills': [],
            'jobs_applied': [],
            'saved_jobs': [],
            'verified': False,
            'verification_code': verification_code
        }
        
        # Try to send verification email BEFORE creating the user
        email_sent = send_verification_email(email, verification_code, name)
        
        if not email_sent:
            return jsonify({
                'success': False, 
                'message': 'Unable to send verification email. Please check your email address and try again.'
            }), 500
        
        # Email sent successfully - create the user account
        users.append(new_user)
        save_json(USERS_FILE, users)
        
        # Store user ID in session for verification page
        session['pending_verification_id'] = new_user['id']
        session['pending_verification_email'] = email
        
        return jsonify({
            'success': True, 
            'message': 'Account created! Please check your email for verification code.',
            'redirect': url_for('verify_email')
        })
    
    return render_template('signup.html')

@app.route('/verify-email', methods=['GET', 'POST'])
def verify_email():
    """Email verification page"""
    if request.method == 'POST':
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'message': 'Invalid request data'}), 400
        
        code = data.get('code', '').strip()
        email = session.get('pending_verification_email')
        
        if not email:
            return jsonify({
                'success': False, 
                'message': 'Session expired. Please try again.'
            }), 400
        
        if not code:
            return jsonify({
                'success': False, 
                'message': 'Please enter the verification code'
            }), 400
        
        users = load_json(USERS_FILE)
        for user in users:
            if user.get('email') == email and user.get('verification_code') == code:
                # Mark user as verified
                update_user(user['id'], {'verified': True, 'verification_code': None})
                
                # Send welcome email
                send_welcome_email(email, user.get('name', 'User'))
                
                # Log in the user
                session['user_id'] = user.get('id')
                session['user_name'] = user.get('name')
                session['user_role'] = user.get('role', 'user')
                
                # Clear pending verification
                session.pop('pending_verification_email', None)
                session.pop('pending_verification_id', None)
                
                return jsonify({
                    'success': True, 
                    'message': 'Email verified successfully!',
                    'redirect': url_for('index')
                })
        
        return jsonify({
            'success': False, 
            'message': 'Invalid verification code'
        }), 400
    
    # Get email from session or query parameter
    email = session.get('pending_verification_email') or request.args.get('email', '')
    return render_template('verify_email.html', email=email)

@app.route('/resend-verification', methods=['POST'])
def resend_verification():
    """Resend verification code"""
    email = session.get('pending_verification_email')
    
    if not email:
        return jsonify({'success': False, 'message': 'No pending verification'}), 400
    
    users = load_json(USERS_FILE)
    for user in users:
        if user.get('email') == email and not user.get('verified', False):
            # Generate new code
            new_code = generate_verification_code()
            update_user(user['id'], {'verification_code': new_code})
            
            # Send email
            email_sent = send_verification_email(email, new_code, user.get('name', 'User'))
            
            if email_sent:
                return jsonify({
                    'success': True, 
                    'message': 'Verification code resent!'
                })
            else:
                return jsonify({
                    'success': False, 
                    'message': 'Failed to send email. Please try again.'
                }), 500
    
    return jsonify({'success': False, 'message': 'User not found'}), 404

# ========================================
# Forgot Password Routes (NEW)
# ========================================

@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    """
    Forgot Password Flow:
    1. GET: Show forgot password page
    2. POST (step 1): User enters email → send reset code
    3. POST (step 2): User enters code → verify → redirect to reset page
    """
    if request.method == 'POST':
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'message': 'Invalid request data'}), 400
        
        step = data.get('step', 1)
        
        # Step 1: Send reset code to email
        if step == 1:
            email = data.get('email', '').strip()
            
            if not email:
                return jsonify({
                    'success': False, 
                    'message': 'Please enter your email address'
                }), 400
            
            # Find user (must exist and be verified)
            user = find_user_by_email(email)
            
            if not user:
                # Don't reveal if email exists or not for security
                return jsonify({
                    'success': True, 
                    'message': 'If that email exists, we sent a reset code.',
                    'step': 1
                })
            
            if not user.get('verified', False):
                return jsonify({
                    'success': False, 
                    'message': 'This account is not verified. Please sign up first.'
                }), 400
            
            # Generate reset code
            reset_code = generate_verification_code()
            
            # Store in session for verification
            session['password_reset_email'] = email
            session['password_reset_code'] = reset_code
            session['password_reset_expire'] = (datetime.now() + timedelta(minutes=30)).isoformat()
            
            # Send reset email
            email_sent = send_password_reset_email(email, reset_code, user.get('name', 'User'))
            
            if not email_sent:
                return jsonify({
                    'success': False, 
                    'message': 'Failed to send email. Please try again.'
                }), 500
            
            return jsonify({
                'success': True, 
                'message': 'Reset code sent! Please check your email.',
                'step': 1,
                'show_code_input': True
            })
        
        # Step 2: Verify reset code
        elif step == 2:
            code = data.get('code', '').strip()
            
            stored_email = session.get('password_reset_email')
            stored_code = session.get('password_reset_code')
            expire_time = session.get('password_reset_expire')
            
            if not stored_email or not stored_code:
                return jsonify({
                    'success': False, 
                    'message': 'Session expired. Please start over.'
                }), 400
            
            # Check expiration
            if datetime.now() > datetime.fromisoformat(expire_time):
                session.pop('password_reset_email', None)
                session.pop('password_reset_code', None)
                session.pop('password_reset_expire', None)
                return jsonify({
                    'success': False, 
                    'message': 'Code expired. Please request a new one.'
                }), 400
            
            if code != stored_code:
                return jsonify({
                    'success': False, 
                    'message': 'Invalid verification code'
                }), 400
            
            # Code verified - generate a one-time token for password reset
            reset_token = secrets.token_urlsafe(32)
            session['password_reset_token'] = reset_token
            session.pop('password_reset_code', None)
            
            return jsonify({
                'success': True, 
                'message': 'Code verified! Redirecting...',
                'step': 2,
                'redirect': url_for('reset_password')
            })
    
    return render_template('forgot_password.html')

@app.route('/reset-password', methods=['GET', 'POST'])
def reset_password():
    """
    Reset Password Page:
    1. GET: Show reset password form (only if token valid)
    2. POST: Update password
    """
    # Check if user has valid reset token
    if not session.get('password_reset_token'):
        return redirect(url_for('forgot_password'))
    
    if request.method == 'POST':
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'message': 'Invalid request data'}), 400
        
        new_password = data.get('newPassword', '')
        confirm_password = data.get('confirmPassword', '')
        
        # Validate passwords
        if not new_password or not confirm_password:
            return jsonify({
                'success': False, 
                'message': 'Please fill in both password fields'
            }), 400
        
        if new_password != confirm_password:
            return jsonify({
                'success': False, 
                'message': 'Passwords do not match'
            }), 400
        
        if len(new_password) < 6:
            return jsonify({
                'success': False, 
                'message': 'Password must be at least 6 characters'
            }), 400
        
        # Get email from session
        email = session.get('password_reset_email')
        
        if not email:
            return jsonify({
                'success': False, 
                'message': 'Session expired. Please start over.'
            }), 400
        
        # Update password
        user = find_user_by_email(email)
        if user:
            update_user(user['id'], {'password': hash_password(new_password)})
            
            # Send confirmation email
            send_password_changed_email(email, user.get('name', 'User'))
        
        # Clear all password reset sessions
        session.pop('password_reset_email', None)
        session.pop('password_reset_token', None)
        session.pop('password_reset_expire', None)
        
        # If user was logged in, update their session too
        if 'user_id' in session:
            # Re-fetch user to update session
            user = find_user_by_email(email)
            if user:
                session['user_id'] = user.get('id')
                session['user_name'] = user.get('name')
        
        return jsonify({
            'success': True, 
            'message': 'Password reset successful!',
            'redirect': url_for('login')
        })
    
    return render_template('reset_password.html')

@app.route('/resend-password-reset', methods=['POST'])
def resend_password_reset():
    """Resend password reset code"""
    email = session.get('password_reset_email')
    
    if not email:
        return jsonify({'success': False, 'message': 'No pending password reset'}), 400
    
    user = find_user_by_email(email)
    if not user:
        return jsonify({'success': False, 'message': 'User not found'}), 404
    
    # Generate new code
    reset_code = generate_verification_code()
    
    # Update session
    session['password_reset_code'] = reset_code
    session['password_reset_expire'] = (datetime.now() + timedelta(minutes=30)).isoformat()
    
    # Send email
    email_sent = send_password_reset_email(email, reset_code, user.get('name', 'User'))
    
    if email_sent:
        return jsonify({
            'success': True, 
            'message': 'Reset code resent!'
        })
    else:
        return jsonify({
            'success': False, 
            'message': 'Failed to send email. Please try again.'
        }), 500

# ========================================
# Change Password Routes (UPDATED)
# ========================================

@app.route('/account/change-password', methods=['POST'])
def change_password():
    """
    Change Password Flow (with email verification):
    1. User submits old + new password
    2. System sends verification code to email
    3. User enters code on verify page
    4. If correct → update password
    """
    user = get_current_user()
    if not user:
        return jsonify({'success': False, 'message': 'Not logged in'}), 401
    
    data = request.get_json()
    current_password = data.get('currentPassword', '')
    new_password = data.get('newPassword', '')
    confirm_password = data.get('confirmPassword', '')
    
    # Validate inputs
    if not current_password or not new_password or not confirm_password:
        return jsonify({
            'success': False, 
            'message': 'Please fill in all password fields'
        }), 400
    
    # Verify current password
    if hash_password(current_password) != user.get('password'):
        return jsonify({
            'success': False, 
            'message': 'Current password is incorrect'
        }), 400
    
    # Check new password match
    if new_password != confirm_password:
        return jsonify({
            'success': False, 
            'message': 'New passwords do not match'
        }), 400
    
    # Check password length
    if len(new_password) < 6:
        return jsonify({
            'success': False, 
            'message': 'Password must be at least 6 characters'
        }), 400
    
    # Generate verification code
    verification_code = generate_verification_code()
    
    # Store pending password change in session
    session['pending_password_change'] = {
        'new_password': hash_password(new_password),
        'code': verification_code,
        'expire': (datetime.now() + timedelta(minutes=30)).isoformat()
    }
    
    # Send verification code to user's email
    email_sent = send_password_reset_email(user.get('email'), verification_code, user.get('name', 'User'))
    
    if not email_sent:
        return jsonify({
            'success': False, 
            'message': 'Failed to send verification email. Please try again.'
        }), 500
    
    return jsonify({
        'success': True, 
        'message': 'Verification code sent to your email!',
        'redirect': url_for('verify_password_change')
    })

@app.route('/verify-password-change', methods=['GET', 'POST'])
def verify_password_change():
    """
    Verify password change with code sent to email
    """
    # Check if there's a pending password change
    pending = session.get('pending_password_change')
    
    if not pending:
        return redirect(url_for('account'))
    
    if request.method == 'POST':
        data = request.get_json()
        if not data:
            return jsonify({'success': False, 'message': 'Invalid request data'}), 400
        
        code = data.get('code', '').strip()
        
        # Check expiration
        if datetime.now() > datetime.fromisoformat(pending.get('expire')):
            session.pop('pending_password_change', None)
            return jsonify({
                'success': False, 
                'message': 'Code expired. Please try changing password again.'
            }), 400
        
        # Verify code
        if code != pending.get('code'):
            return jsonify({
                'success': False, 
                'message': 'Invalid verification code'
            }), 400
        
        # Code verified - update password
        user = get_current_user()
        if user:
            update_user(user['id'], {'password': pending.get('new_password')})
            
            # Send confirmation email
            send_password_changed_email(user.get('email'), user.get('name', 'User'))
        
        # Clear pending change
        session.pop('pending_password_change', None)
        
        return jsonify({
            'success': True, 
            'message': 'Password changed successfully!',
            'redirect': url_for('account')
        })
    
    user = get_current_user()
    email = user.get('email') if user else ''
    # Mask email for display (e.g., j***@gmail.com)
    if '@' in email:
        parts = email.split('@')
        masked = parts[0][0] + '***' + '@' + parts[1]
    else:
        masked = '***@***.***'
    
    return render_template('verify_password_change.html', email=masked)

@app.route('/cancel-password-change', methods=['POST'])
def cancel_password_change():
    """Cancel pending password change"""
    session.pop('pending_password_change', None)
    return jsonify({
        'success': True, 
        'message': 'Password change cancelled',
        'redirect': url_for('account')
    })

# ========================================
# Logout
# ========================================

@app.route('/logout')
def logout():
    """Logout user"""
    session.clear()
    return redirect(url_for('gate'))

# ========================================
# User Account Routes
# ========================================

@app.route('/account')
def account():
    """User account/ profile page"""
    user = get_current_user()
    if not user:
        return redirect(url_for('login'))
    
    # Check if email is verified
    if not user.get('verified', False):
        session['pending_verification_email'] = user.get('email')
        return redirect(url_for('verify_email'))
    
    # Get saved jobs details
    saved_jobs = []
    if user.get('saved_jobs'):
        all_jobs = load_json(JOBS_FILE)
        for job_id in user.get('saved_jobs', []):
            for job in all_jobs:
                if str(job.get('id')) == str(job_id):
                    saved_jobs.append(job)
                    break
    
    # Check user role - admin sees admin_account.html, regular users see account.html
    if user.get('role') == 'admin':
        pending_jobs = load_json(PENDING_FILE)
        approved_jobs = load_json(JOBS_FILE)
        users = load_json(USERS_FILE)
        stats = {
            'total_jobs': len(approved_jobs),
            'pending_jobs': len(pending_jobs),
            'total_users': len(users),
            'admin_users': len([u for u in users if u.get('role') == 'admin'])
        }
        return render_template('admin_account.html', user=user, saved_jobs=saved_jobs, pending=pending_jobs, approved=approved_jobs, stats=stats)
    
    return render_template('account.html', user=user, saved_jobs=saved_jobs)

@app.route('/account/update-profile', methods=['POST'])
def update_profile():
    """Update user profile"""
    user = get_current_user()
    if not user:
        return jsonify({'success': False, 'message': 'Not logged in'}), 401
    
    data = request.get_json()
    updates = {
        'name': data.get('name', user.get('name', '')),
        'bio': data.get('bio', user.get('bio', '')),
        'phone': data.get('phone', user.get('phone', '')),
        'location': data.get('location', user.get('location', '')),
        'skills': data.get('skills', user.get('skills', []))
    }
    update_user(user['id'], updates)
    
    # Update session
    session['user_name'] = updates['name']
    
    return jsonify({'success': True, 'message': 'Profile updated successfully!'})

@app.route('/account/save-job/<job_id>', methods=['POST'])
def save_job(job_id):
    """Save/unsave a job"""
    user = get_current_user()
    if not user:
        return jsonify({'success': False, 'message': 'Not logged in'}), 401
    
    saved_jobs = user.get('saved_jobs', [])
    if job_id in saved_jobs:
        saved_jobs.remove(job_id)
        message = 'Job removed from saved'
    else:
        saved_jobs.append(job_id)
        message = 'Job saved successfully'
    
    update_user(user['id'], {'saved_jobs': saved_jobs})
    return jsonify({'success': True, 'message': message})

@app.route('/account/delete-account', methods=['POST'])
def delete_account():
    """Delete user account"""
    user = get_current_user()
    if not user:
        return jsonify({'success': False, 'message': 'Not logged in'}), 401
    
    data = request.get_json()
    password = data.get('password', '')
    
    # Verify password
    if hash_password(password) != user.get('password'):
        return jsonify({'success': False, 'message': 'Password is incorrect'}), 400
    
    # Delete user
    users = load_json(USERS_FILE)
    users = [u for u in users if u.get('id') != user['id']]
    save_json(USERS_FILE, users)
    
    # Clear session
    session.clear()
    
    return jsonify({'success': True, 'message': 'Account deleted', 'redirect': url_for('gate')})

# ========================================
# Future Pages (Coming Soon)
# ========================================

@app.route('/tasks')
def tasks():
    """Task dashboard - Coming Soon"""
    return render_template('tasks.html')

@app.route('/task/<task_id>')
def task_detail(task_id):
    """Single task page - Coming Soon"""
    return render_template('task_detail.html', task_id=task_id)

@app.route('/dashboard')
def dashboard():
    """User dashboard - Coming Soon"""
    user = get_current_user()
    if not user:
        return redirect(url_for('login'))
    return render_template('dashboard.html', user=user)

# ========================================
# Error Handlers
# ========================================

@app.errorhandler(404)
def not_found(e):
    return render_template('gate.html'), 404

@app.errorhandler(500)
def server_error(e):
    return render_template('gate.html'), 500

# ========================================
# Initialize Data Files
# ========================================

def initialize_data():
    """Initialize empty data files if they don't exist"""
    if not os.path.exists(JOBS_FILE):
        save_json(JOBS_FILE, [])
    if not os.path.exists(PENDING_FILE):
        save_json(PENDING_FILE, [])
    if not os.path.exists(USERS_FILE):
        # Create default admin user (verified by default)
        admin_user = {
            'id': 'admin001',
            'name': 'Admin',
            'email': 'admin@paynest.com',
            'password': hash_password('admin123'),
            'role': 'admin',
            'created_at': datetime.now().isoformat(),
            'bio': 'Platform Administrator',
            'phone': '',
            'location': '',
            'skills': [],
            'jobs_applied': [],
            'saved_jobs': [],
            'verified': True
        }
        save_json(USERS_FILE, [admin_user])

# ========================================
# Move verify_email.html to templates folder
# ========================================

def setup_templates():
    """Ensure verify_email.html is in templates folder"""
    templates_dir = os.path.join(BASE_DIR, 'templates')
    verify_email_src = os.path.join(BASE_DIR, 'verify_email.html')
    verify_email_dest = os.path.join(templates_dir, 'verify_email.html')
    
    # Ensure templates directory exists
    if not os.path.exists(templates_dir):
        os.makedirs(templates_dir)
    
    # Copy file if it exists in root but not in templates
    if os.path.exists(verify_email_src) and not os.path.exists(verify_email_dest):
        import shutil
        shutil.copy(verify_email_src, verify_email_dest)

if __name__ == '__main__':
    initialize_data()
    setup_templates()
    app.run(host="0.0.0.0", port=5000, debug=True)