# app.py - Complete Integrated Flask Application
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, send_from_directory
from werkzeug.utils import secure_filename
from functools import wraps
import sqlite3
import os
import hashlib
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'mastersolis_secret_key_2024_enhanced'
app.config['UPLOAD_FOLDER'] = 'uploads/resumes'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
app.config['ALLOWED_EXTENSIONS'] = {'pdf', 'doc', 'docx'}

# Create necessary folders
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs('static/css', exist_ok=True)
os.makedirs('static/js', exist_ok=True)

# ============================================================================
# DATABASE FUNCTIONS
# ============================================================================

def get_db():
    conn = sqlite3.connect('mastersolis.db')
    conn.row_factory = sqlite3.Row
    return conn

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

# ============================================================================
# DECORATORS
# ============================================================================

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to access this page', 'error')
            return redirect(url_for('user_login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_id' not in session:
            flash('Please login to access admin panel', 'error')
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated_function

# ============================================================================
# PUBLIC ROUTES
# ============================================================================

@app.route('/')
def index():
    conn = get_db()
    services = conn.execute('SELECT * FROM services LIMIT 6').fetchall()
    testimonials = conn.execute('SELECT * FROM testimonials WHERE status="active" LIMIT 3').fetchall()
    projects = conn.execute('SELECT * FROM projects ORDER BY created_at DESC LIMIT 3').fetchall()
    conn.close()
    return render_template('index.html', services=services, testimonials=testimonials, projects=projects)

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/services')
def services():
    conn = get_db()
    services = conn.execute('SELECT * FROM services').fetchall()
    conn.close()
    return render_template('services.html', services=services)

@app.route('/projects')
def projects():
    conn = get_db()
    tag = request.args.get('tag', 'all')
    if tag == 'all':
        projects = conn.execute('SELECT * FROM projects ORDER BY created_at DESC').fetchall()
    else:
        projects = conn.execute('SELECT * FROM projects WHERE tags LIKE ? ORDER BY created_at DESC', (f'%{tag}%',)).fetchall()
    conn.close()
    return render_template('projects.html', projects=projects)

@app.route('/blog')
def blog():
    conn = get_db()
    posts = conn.execute('SELECT * FROM blog_posts WHERE status="published" ORDER BY created_at DESC').fetchall()
    conn.close()
    return render_template('blog.html', posts=posts)

@app.route('/blog/<int:post_id>')
def blog_post(post_id):
    conn = get_db()
    post = conn.execute('SELECT * FROM blog_posts WHERE id=?', (post_id,)).fetchone()
    conn.close()
    if not post:
        return render_template('404.html'), 404
    return render_template('blog_post.html', post=post)

@app.route('/testimonials')
def testimonials():
    conn = get_db()
    testimonials = conn.execute('SELECT * FROM testimonials WHERE status="active" ORDER BY created_at DESC').fetchall()
    conn.close()
    return render_template('testimonials.html', testimonials=testimonials)

@app.route('/contact', methods=['GET', 'POST'])
def contact():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        phone = request.form.get('phone', '')
        message = request.form.get('message')
        
        conn = get_db()
        conn.execute('INSERT INTO contact_submissions (name, email, phone, message) VALUES (?, ?, ?, ?)',
                    (name, email, phone, message))
        conn.commit()
        conn.close()
        
        flash('Thank you for contacting us! We will get back to you soon.', 'success')
        return redirect(url_for('contact'))
    
    return render_template('contact.html')

@app.route('/careers')
def careers():
    conn = get_db()
    jobs = conn.execute('SELECT * FROM job_postings WHERE status="active" ORDER BY created_at DESC').fetchall()
    
    saved_job_ids = []
    if 'user_id' in session:
        saved_jobs = conn.execute('SELECT job_id FROM saved_jobs WHERE user_id=?', (session['user_id'],)).fetchall()
        saved_job_ids = [job['job_id'] for job in saved_jobs]
    
    conn.close()
    return render_template('careers.html', jobs=jobs, saved_job_ids=saved_job_ids)

@app.route('/selected-candidates')
def selected_candidates():
    conn = get_db()
    candidates = conn.execute('''
        SELECT ja.*, jp.title as job_title, jp.department
        FROM job_applications ja
        JOIN job_postings jp ON ja.job_id = jp.id
        WHERE ja.status = "selected"
        ORDER BY ja.updated_at DESC
    ''').fetchall()
    conn.close()
    return render_template('selected_candidates.html', candidates=candidates)

@app.route('/resume-builder')
def resume_builder():
    return render_template('resume_builder.html')

# ============================================================================
# USER AUTHENTICATION ROUTES
# ============================================================================

@app.route('/user/register', methods=['GET', 'POST'])
def user_register():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        confirm_password = request.form.get('confirm_password')
        full_name = request.form.get('full_name')
        phone = request.form.get('phone')
        
        if not all([email, password, confirm_password, full_name, phone]):
            flash('Please fill in all required fields', 'error')
            return redirect(url_for('user_register'))
        
        if password != confirm_password:
            flash('Passwords do not match', 'error')
            return redirect(url_for('user_register'))
        
        if len(password) < 6:
            flash('Password must be at least 6 characters', 'error')
            return redirect(url_for('user_register'))
        
        conn = get_db()
        try:
            cursor = conn.execute('INSERT INTO users (email, password, full_name, phone) VALUES (?, ?, ?, ?)',
                                (email, hash_password(password), full_name, phone))
            conn.commit()
            
            user_id = cursor.lastrowid
            conn.execute('INSERT INTO user_activity_log (user_id, activity_type, activity_description) VALUES (?, ?, ?)',
                        (user_id, 'registration', 'User registered successfully'))
            conn.commit()
            
            flash('Registration successful! Please login.', 'success')
            return redirect(url_for('user_login'))
        except sqlite3.IntegrityError:
            flash('Email already registered', 'error')
        finally:
            conn.close()
    
    return render_template('user/register.html')

@app.route('/user/login', methods=['GET', 'POST'])
def user_login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        conn = get_db()
        user = conn.execute('SELECT * FROM users WHERE email=? AND password=? AND is_active=1',
                          (email, hash_password(password))).fetchone()
        
        if user:
            session['user_id'] = user['id']
            session['user_name'] = user['full_name']
            session['user_email'] = user['email']
            
            conn.execute('UPDATE users SET last_login=? WHERE id=?', 
                        (datetime.now().strftime('%Y-%m-%d %H:%M:%S'), user['id']))
            conn.execute('INSERT INTO user_activity_log (user_id, activity_type, activity_description) VALUES (?, ?, ?)',
                        (user['id'], 'login', 'User logged in'))
            conn.commit()
            conn.close()
            
            flash(f'Welcome back, {user["full_name"]}!', 'success')
            return redirect(url_for('user_dashboard'))
        else:
            conn.close()
            flash('Invalid email or password', 'error')
    
    return render_template('user/login.html')

@app.route('/user/logout')
def user_logout():
    if 'user_id' in session:
        conn = get_db()
        conn.execute('INSERT INTO user_activity_log (user_id, activity_type, activity_description) VALUES (?, ?, ?)',
                    (session['user_id'], 'logout', 'User logged out'))
        conn.commit()
        conn.close()
    
    session.clear()
    flash('Logged out successfully', 'success')
    return redirect(url_for('user_login'))

# ============================================================================
# USER DASHBOARD ROUTES
# ============================================================================

@app.route('/user/dashboard')
@login_required
def user_dashboard():
    conn = get_db()
    user_id = session['user_id']
    
    stats = {
        'total_applications': conn.execute('SELECT COUNT(*) as count FROM job_applications WHERE user_id=?', (user_id,)).fetchone()['count'],
        'pending': conn.execute('SELECT COUNT(*) as count FROM job_applications WHERE user_id=? AND status="pending"', (user_id,)).fetchone()['count'],
        'shortlisted': conn.execute('SELECT COUNT(*) as count FROM job_applications WHERE user_id=? AND status="shortlisted"', (user_id,)).fetchone()['count'],
        'selected': conn.execute('SELECT COUNT(*) as count FROM job_applications WHERE user_id=? AND status="selected"', (user_id,)).fetchone()['count'],
        'rejected': conn.execute('SELECT COUNT(*) as count FROM job_applications WHERE user_id=? AND status="rejected"', (user_id,)).fetchone()['count'],
        'saved_jobs': conn.execute('SELECT COUNT(*) as count FROM saved_jobs WHERE user_id=?', (user_id,)).fetchone()['count']
    }
    
    recent_applications = conn.execute('''
        SELECT ja.*, jp.title as job_title, jp.department, jp.location, jp.job_type
        FROM job_applications ja
        JOIN job_postings jp ON ja.job_id = jp.id
        WHERE ja.user_id=?
        ORDER BY ja.created_at DESC LIMIT 5
    ''', (user_id,)).fetchall()
    
    notifications = conn.execute('SELECT * FROM user_notifications WHERE user_id=? AND is_read=0 ORDER BY created_at DESC LIMIT 5', (user_id,)).fetchall()
    
    saved_jobs = conn.execute('''
        SELECT jp.*, sj.saved_at
        FROM saved_jobs sj
        JOIN job_postings jp ON sj.job_id = jp.id
        WHERE sj.user_id=? AND jp.status="active"
        ORDER BY sj.saved_at DESC LIMIT 5
    ''', (user_id,)).fetchall()
    
    conn.close()
    
    return render_template('user/dashboard.html', 
                         stats=stats, 
                         recent_applications=recent_applications,
                         notifications=notifications,
                         saved_jobs=saved_jobs)

@app.route('/user/applications')
@login_required
def user_applications():
    conn = get_db()
    user_id = session['user_id']
    status_filter = request.args.get('status', 'all')
    
    query = '''
        SELECT ja.*, jp.title as job_title, jp.department, jp.location, jp.job_type
        FROM job_applications ja
        JOIN job_postings jp ON ja.job_id = jp.id
        WHERE ja.user_id=?
    '''
    params = [user_id]
    
    if status_filter != 'all':
        query += ' AND ja.status=?'
        params.append(status_filter)
    
    query += ' ORDER BY ja.created_at DESC'
    
    applications = conn.execute(query, params).fetchall()
    conn.close()
    
    return render_template('user/applications.html', applications=applications, status_filter=status_filter)

@app.route('/user/profile', methods=['GET', 'POST'])
@login_required
def user_profile():
    conn = get_db()
    user_id = session['user_id']
    
    if request.method == 'POST':
        full_name = request.form.get('full_name')
        phone = request.form.get('phone')
        location = request.form.get('location', '')
        skills = request.form.get('skills', '')
        experience = request.form.get('experience', '')
        education = request.form.get('education', '')
        profile_summary = request.form.get('profile_summary', '')
        
        resume_path = None
        if 'resume' in request.files:
            file = request.files['resume']
            if file and file.filename and allowed_file(file.filename):
                filename = secure_filename(f"user_{user_id}_{datetime.now().strftime('%Y%m%d%H%M%S')}_{file.filename}")
                file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(file_path)
                resume_path = filename
        
        try:
            if resume_path:
                conn.execute('''UPDATE users SET full_name=?, phone=?, location=?, skills=?, 
                              experience=?, education=?, profile_summary=?, resume_path=? WHERE id=?''',
                           (full_name, phone, location, skills, experience, education, profile_summary, resume_path, user_id))
            else:
                conn.execute('''UPDATE users SET full_name=?, phone=?, location=?, skills=?, 
                              experience=?, education=?, profile_summary=? WHERE id=?''',
                           (full_name, phone, location, skills, experience, education, profile_summary, user_id))
            
            conn.commit()
            session['user_name'] = full_name
            flash('Profile updated successfully!', 'success')
        except Exception as e:
            flash('Error updating profile', 'error')
        finally:
            conn.close()
        
        return redirect(url_for('user_profile'))
    
    user = conn.execute('SELECT * FROM users WHERE id=?', (user_id,)).fetchone()
    conn.close()
    return render_template('user/profile.html', user=user)

@app.route('/user/apply/<int:job_id>', methods=['GET', 'POST'])
@login_required
def user_apply_job(job_id):
    conn = get_db()
    user_id = session['user_id']
    
    existing = conn.execute('SELECT id FROM job_applications WHERE user_id=? AND job_id=?', (user_id, job_id)).fetchone()
    if existing:
        flash('You have already applied for this position', 'error')
        return redirect(url_for('careers'))
    
    if request.method == 'POST':
        cover_letter = request.form.get('cover_letter', '')
        user = conn.execute('SELECT * FROM users WHERE id=?', (user_id,)).fetchone()
        job = conn.execute('SELECT requirements FROM job_postings WHERE id=?', (job_id,)).fetchone()
        
        # Calculate AI score
        ai_score = 50
        if job and user['skills']:
            job_reqs = [req.strip().lower() for req in job['requirements'].split(',')]
            user_skills = [skill.strip().lower() for skill in user['skills'].split(',')]
            matches = sum(1 for skill in user_skills if any(req in skill or skill in req for req in job_reqs))
            if job_reqs:
                ai_score = min(int((matches / len(job_reqs)) * 100), 100)
        
        try:
            conn.execute('''INSERT INTO job_applications 
                         (user_id, job_id, name, email, phone, resume_path, cover_letter, skills, experience, education, ai_score)
                         VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                       (user_id, job_id, user['full_name'], user['email'], user['phone'],
                        user['resume_path'], cover_letter, user['skills'], user['experience'], user['education'], ai_score))
            
            conn.execute('''INSERT INTO user_notifications (user_id, title, message, notification_type)
                         VALUES (?, ?, ?, ?)''',
                       (user_id, 'Application Submitted', 
                        'Your application has been submitted successfully. We will review it shortly.', 'application'))
            
            conn.commit()
            flash('Application submitted successfully!', 'success')
            return redirect(url_for('user_dashboard'))
        except Exception as e:
            flash('Error submitting application', 'error')
        finally:
            conn.close()
    
    job = conn.execute('SELECT * FROM job_postings WHERE id=?', (job_id,)).fetchone()
    user = conn.execute('SELECT * FROM users WHERE id=?', (user_id,)).fetchone()
    conn.close()
    
    if not job:
        flash('Job not found', 'error')
        return redirect(url_for('careers'))
    
    return render_template('user/apply.html', job=job, user=user)

@app.route('/user/save-job/<int:job_id>')
@login_required
def save_job(job_id):
    conn = get_db()
    try:
        conn.execute('INSERT INTO saved_jobs (user_id, job_id) VALUES (?, ?)', (session['user_id'], job_id))
        conn.commit()
        flash('Job saved successfully!', 'success')
    except sqlite3.IntegrityError:
        flash('Job already saved', 'error')
    finally:
        conn.close()
    return redirect(request.referrer or url_for('careers'))

@app.route('/user/unsave-job/<int:job_id>')
@login_required
def unsave_job(job_id):
    conn = get_db()
    conn.execute('DELETE FROM saved_jobs WHERE user_id=? AND job_id=?', (session['user_id'], job_id))
    conn.commit()
    conn.close()
    flash('Job removed from saved list', 'success')
    return redirect(request.referrer or url_for('user_dashboard'))

@app.route('/user/notifications')
@login_required
def user_notifications():
    conn = get_db()
    notifications = conn.execute('SELECT * FROM user_notifications WHERE user_id=? ORDER BY created_at DESC',
                                (session['user_id'],)).fetchall()
    conn.close()
    return render_template('user/notifications.html', notifications=notifications)

@app.route('/user/notification/<int:notification_id>/read')
@login_required
def mark_notification_read(notification_id):
    conn = get_db()
    conn.execute('UPDATE user_notifications SET is_read=1 WHERE id=? AND user_id=?',
                (notification_id, session['user_id']))
    conn.commit()
    conn.close()
    return redirect(url_for('user_notifications'))

# ============================================================================
# ADMIN ROUTES
# ============================================================================

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        conn = get_db()
        admin = conn.execute('SELECT * FROM admin WHERE username=? AND password=?', (username, password)).fetchone()
        conn.close()
        
        if admin:
            session['admin_id'] = admin['id']
            session['admin_username'] = admin['username']
            flash('Welcome to admin dashboard!', 'success')
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid credentials', 'error')
    
    return render_template('admin/login.html')

@app.route('/admin/logout')
def admin_logout():
    session.clear()
    flash('Logged out successfully', 'success')
    return redirect(url_for('admin_login'))

@app.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    conn = get_db()
    
    stats = {
        'contacts': conn.execute('SELECT COUNT(*) as count FROM contact_submissions').fetchone()['count'],
        'applications': conn.execute('SELECT COUNT(*) as count FROM job_applications').fetchone()['count'],
        'active_jobs': conn.execute('SELECT COUNT(*) as count FROM job_postings WHERE status="active"').fetchone()['count'],
        'blog_posts': conn.execute('SELECT COUNT(*) as count FROM blog_posts').fetchone()['count'],
        'pending': conn.execute('SELECT COUNT(*) as count FROM job_applications WHERE status="pending"').fetchone()['count'],
        'shortlisted': conn.execute('SELECT COUNT(*) as count FROM job_applications WHERE status="shortlisted"').fetchone()['count'],
        'selected': conn.execute('SELECT COUNT(*) as count FROM job_applications WHERE status="selected"').fetchone()['count'],
        'rejected': conn.execute('SELECT COUNT(*) as count FROM job_applications WHERE status="rejected"').fetchone()['count']
    }
    
    recent_contacts = conn.execute('SELECT * FROM contact_submissions ORDER BY created_at DESC LIMIT 5').fetchall()
    recent_applications = conn.execute('''
        SELECT ja.*, jp.title as job_title
        FROM job_applications ja
        JOIN job_postings jp ON ja.job_id = jp.id
        ORDER BY ja.created_at DESC LIMIT 5
    ''').fetchall()
    
    conn.close()
    
    return render_template('admin/dashboard.html', stats=stats, recent_contacts=recent_contacts, recent_applications=recent_applications)

@app.route('/admin/jobs', methods=['GET', 'POST'])
@admin_required
def admin_jobs():
    conn = get_db()
    
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'add':
            title = request.form.get('title')
            department = request.form.get('department')
            location = request.form.get('location')
            job_type = request.form.get('job_type')
            description = request.form.get('description')
            requirements = request.form.get('requirements')
            
            conn.execute('''INSERT INTO job_postings (title, department, location, job_type, description, requirements)
                         VALUES (?, ?, ?, ?, ?, ?)''',
                       (title, department, location, job_type, description, requirements))
            conn.commit()
            flash('Job posted successfully!', 'success')
        
        elif action == 'delete':
            job_id = request.form.get('job_id')
            conn.execute('DELETE FROM job_postings WHERE id=?', (job_id,))
            conn.commit()
            flash('Job deleted successfully!', 'success')
    
    jobs = conn.execute('SELECT * FROM job_postings ORDER BY created_at DESC').fetchall()
    conn.close()
    
    return render_template('admin/manage_jobs.html', jobs=jobs)

@app.route('/admin/applications')
@admin_required
def admin_applications():
    conn = get_db()
    
    min_score = request.args.get('min_score', 0, type=int)
    status_filter = request.args.get('status', 'all')
    
    query = '''
        SELECT ja.*, jp.title as job_title
        FROM job_applications ja
        JOIN job_postings jp ON ja.job_id = jp.id
        WHERE ja.ai_score >= ?
    '''
    params = [min_score]
    
    if status_filter != 'all':
        query += ' AND ja.status=?'
        params.append(status_filter)
    
    query += ' ORDER BY ja.created_at DESC'
    
    applications = conn.execute(query, params).fetchall()
    conn.close()
    
    return render_template('admin/applications.html', applications=applications, filter_score=min_score, filter_status=status_filter)

@app.route('/admin/application/<int:app_id>/details')
@admin_required
def application_details(app_id):
    conn = get_db()
    app = conn.execute('''
        SELECT ja.*, jp.title as job_title
        FROM job_applications ja
        JOIN job_postings jp ON ja.job_id = jp.id
        WHERE ja.id=?
    ''', (app_id,)).fetchone()
    conn.close()
    
    if not app:
        return jsonify({'error': 'Application not found'}), 404
    
    return jsonify(dict(app))

@app.route('/admin/application/<int:app_id>/update', methods=['POST'])
@admin_required
def update_application(app_id):
    status = request.form.get('status')
    
    conn = get_db()
    conn.execute('UPDATE job_applications SET status=?, updated_at=? WHERE id=?',
                (status, datetime.now().strftime('%Y-%m-%d %H:%M:%S'), app_id))
    
    # Create notification for user
    app = conn.execute('SELECT user_id, name FROM job_applications WHERE id=?', (app_id,)).fetchone()
    if app and app['user_id']:
        conn.execute('''INSERT INTO user_notifications (user_id, title, message, notification_type)
                     VALUES (?, ?, ?, ?)''',
                   (app['user_id'], 'Application Status Updated',
                    f'Your application status has been updated to: {status}', 'status_update'))
    
    conn.commit()
    conn.close()
    
    flash(f'Application status updated to {status}', 'success')
    return redirect(url_for('admin_applications'))

@app.route('/admin/blog', methods=['GET', 'POST'])
@admin_required
def admin_blog():
    conn = get_db()
    
    if request.method == 'POST':
        action = request.form.get('action')
        
        if action == 'add':
            title = request.form.get('title')
            author = request.form.get('author')
            content = request.form.get('content')
            tags = request.form.get('tags', '')
            status = request.form.get('status')
            
            conn.execute('''INSERT INTO blog_posts (title, content, author, tags, status)
                         VALUES (?, ?, ?, ?, ?)''',
                       (title, content, author, tags, status))
            conn.commit()
            flash('Blog post created successfully!', 'success')
        
        elif action == 'delete':
            post_id = request.form.get('post_id')
            conn.execute('DELETE FROM blog_posts WHERE id=?', (post_id,))
            conn.commit()
            flash('Blog post deleted successfully!', 'success')
    
    posts = conn.execute('SELECT * FROM blog_posts ORDER BY created_at DESC').fetchall()
    conn.close()
    
    return render_template('admin/manage_blog.html', posts=posts)

# ============================================================================
# FILE SERVING ROUTES
# ============================================================================

@app.route('/uploads/resumes/<filename>')
def serve_resume(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.errorhandler(404)
def not_found(error):
    return render_template('404.html'), 404

@app.errorhandler(500)
def internal_error(error):
    return render_template('500.html'), 500

# ============================================================================
# CONTEXT PROCESSOR
# ============================================================================

@app.context_processor
def inject_year():
    return {'year': datetime.now().year}

# ============================================================================
# MAIN
# ============================================================================

if __name__ == '__main__':
    print("=" * 60)
    print("🚀 Starting Mastersolis Infotech Website...")
    print("=" * 60)
    print(f"🏠 Main Site: http://localhost:5000")
    print(f"👤 User Login: http://localhost:5000/user/login")
    print(f"📝 User Register: http://localhost:5000/user/register")
    print(f"🔐 Admin Login: http://localhost:5000/admin/login")
    print(f"\n👥 Sample User: student@example.com / student123")
    print(f"🔑 Admin: admin / admin123")
    print("=" * 60)
    app.run(debug=True, port=5000, host='0.0.0.0')