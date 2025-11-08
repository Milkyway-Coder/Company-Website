# init_db.py - Complete Database Initialization
import sqlite3
from datetime import datetime
import hashlib

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def init_database():
    conn = sqlite3.connect('mastersolis.db')
    cursor = conn.cursor()
    
    print("🔧 Creating database tables...")
    
    # Admin table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS admin (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            email TEXT
        )
    ''')
    
    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            full_name TEXT NOT NULL,
            phone TEXT,
            location TEXT,
            skills TEXT,
            experience TEXT,
            education TEXT,
            resume_path TEXT,
            profile_summary TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_login TIMESTAMP,
            is_active INTEGER DEFAULT 1
        )
    ''')
    
    # Services table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS services (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            icon TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Projects table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT,
            tags TEXT,
            image_url TEXT,
            project_url TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Contact submissions
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS contact_submissions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT,
            message TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Job postings
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS job_postings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            department TEXT,
            location TEXT,
            job_type TEXT,
            description TEXT,
            requirements TEXT,
            status TEXT DEFAULT 'active',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Job applications
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS job_applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            job_id INTEGER,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT,
            resume_path TEXT,
            resume_filename TEXT,
            cover_letter TEXT,
            skills TEXT,
            experience TEXT,
            education TEXT,
            status TEXT DEFAULT 'pending',
            ai_score INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (job_id) REFERENCES job_postings (id)
        )
    ''')
    
    # Blog posts
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS blog_posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT,
            summary TEXT,
            author TEXT,
            tags TEXT,
            status TEXT DEFAULT 'draft',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Testimonials
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS testimonials (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            client_name TEXT NOT NULL,
            company TEXT,
            position TEXT,
            content TEXT,
            rating INTEGER,
            status TEXT DEFAULT 'active',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # User notifications
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            title TEXT NOT NULL,
            message TEXT,
            notification_type TEXT,
            is_read INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    # Saved jobs
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS saved_jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            job_id INTEGER,
            saved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (job_id) REFERENCES job_postings (id),
            UNIQUE(user_id, job_id)
        )
    ''')
    
    # User activity log
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_activity_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            activity_type TEXT,
            activity_description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    print("✅ Tables created successfully!")
    
    # Insert default admin
    try:
        cursor.execute('INSERT INTO admin (username, password, email) VALUES (?, ?, ?)',
                      ('admin', 'admin123', 'admin@mastersolis.com'))
        print("✅ Default admin created (admin/admin123)")
    except sqlite3.IntegrityError:
        print("ℹ️  Admin already exists")
    
    # Insert sample user
    try:
        cursor.execute('''INSERT INTO users (email, password, full_name, phone, location, skills, experience, education)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?)''',
                      ('student@example.com', hash_password('student123'), 'John Student', '+91-9876543210',
                       'Bangalore, India', 'Python, JavaScript, React, Node.js', '1-3 years', "Bachelor's Degree"))
        print("✅ Sample user created (student@example.com/student123)")
    except sqlite3.IntegrityError:
        print("ℹ️  Sample user already exists")
    
    # Insert services
    services = [
        ('Web Development', 'Custom web applications built with modern technologies', 'code'),
        ('Mobile App Development', 'Native and cross-platform mobile solutions', 'smartphone'),
        ('AI/ML Solutions', 'Intelligent automation and machine learning integration', 'brain'),
        ('Cloud Services', 'Scalable cloud infrastructure on AWS, Azure, and GCP', 'cloud'),
        ('Digital Marketing', 'SEO and social media marketing strategies', 'megaphone'),
        ('UI/UX Design', 'User-centered design for exceptional experiences', 'palette')
    ]
    
    for service in services:
        try:
            cursor.execute('INSERT INTO services (title, description, icon) VALUES (?, ?, ?)', service)
        except sqlite3.IntegrityError:
            pass
    
    print("✅ Services added")
    
    # Insert projects
    projects = [
        ('E-Commerce Platform', 'Full-stack e-commerce solution with payment integration', 
         'ecommerce,web,react', 'https://images.unsplash.com/photo-1557821552-17105176677c?w=800', '#'),
        ('Healthcare Management', 'Comprehensive patient management system', 
         'healthcare,mobile,flutter', 'https://images.unsplash.com/photo-1576091160399-112ba8d25d1d?w=800', '#'),
        ('AI Chatbot Platform', 'Customer service automation using NLP', 
         'ai,chatbot,python', 'https://images.unsplash.com/photo-1531746790731-6c087fecd65a?w=800', '#')
    ]
    
    for project in projects:
        try:
            cursor.execute('INSERT INTO projects (title, description, tags, image_url, project_url) VALUES (?, ?, ?, ?, ?)', project)
        except sqlite3.IntegrityError:
            pass
    
    print("✅ Projects added")
    
    # Insert testimonials
    testimonials = [
        ('John Smith', 'Tech Corp', 'CTO', 'Exceptional service and outstanding quality!', 5),
        ('Sarah Johnson', 'StartUp Inc', 'CEO', 'Great experience working with Mastersolis!', 5),
        ('Michael Chen', 'Digital Solutions', 'Manager', 'Highly professional and skilled team!', 5)
    ]
    
    for testimonial in testimonials:
        try:
            cursor.execute('INSERT INTO testimonials (client_name, company, position, content, rating) VALUES (?, ?, ?, ?, ?)', testimonial)
        except sqlite3.IntegrityError:
            pass
    
    print("✅ Testimonials added")
    
    # Insert jobs
    jobs = [
        ('Full Stack Developer', 'Engineering', 'Bangalore, India', 'Full-time',
         'We are looking for an experienced Full Stack Developer to join our team.',
         'Python, Flask, React, SQL, Git, AWS'),
        ('UI/UX Designer', 'Design', 'Remote', 'Full-time',
         'Join our creative team as a UI/UX Designer.',
         'Figma, Adobe XD, User Research, Prototyping'),
        ('Data Scientist', 'AI/ML', 'Bangalore, India', 'Full-time',
         'Looking for a Data Scientist to develop ML models.',
         'Python, TensorFlow, Pandas, SQL, Statistics'),
        ('Mobile App Developer', 'Engineering', 'Bangalore, India', 'Full-time',
         'Develop high-quality mobile applications.',
         'Flutter, React Native, Mobile UI, REST APIs')
    ]
    
    for job in jobs:
        try:
            cursor.execute('INSERT INTO job_postings (title, department, location, job_type, description, requirements) VALUES (?, ?, ?, ?, ?, ?)', job)
        except sqlite3.IntegrityError:
            pass
    
    print("✅ Job postings added")
    
    # Insert blog posts
    blogs = [
        ('The Future of AI in Software Development', 
         'AI is revolutionizing software development. From code completion to automated testing, AI tools are making developers more productive.',
         'Exploring AI impact on modern development',
         'Tech Team', 'ai,software,development', 'published'),
        ('Building Scalable Web Applications', 
         'Learn best practices for building applications that can handle millions of users.',
         'Best practices for scalable applications',
         'Engineering Team', 'web,scalability,architecture', 'published')
    ]
    
    for blog in blogs:
        try:
            cursor.execute('INSERT INTO blog_posts (title, content, summary, author, tags, status) VALUES (?, ?, ?, ?, ?, ?)', blog)
        except sqlite3.IntegrityError:
            pass
    
    print("✅ Blog posts added")
    
    conn.commit()
    conn.close()
    
    print("\n" + "=" * 60)
    print("✅ Database initialized successfully!")
    print("=" * 60)
    print("\n📝 CREDENTIALS:")
    print("   Admin: admin / admin123")
    print("   User: student@example.com / student123")
    print("\n🚀 Run: python app.py")
    print("=" * 60)

if __name__ == '__main__':
    print("🚀 Initializing Mastersolis Infotech Database...")
    print("=" * 60)
    init_database()