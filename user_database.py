import sqlite3
from datetime import datetime
import hashlib

def get_db():
    conn = sqlite3.connect('mastersolis.db')
    conn.row_factory = sqlite3.Row
    return conn

def hash_password(password):
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

def init_user_system():
    """Initialize user authentication system tables"""
    conn = get_db()
    cursor = conn.cursor()
    
    # Users table for student/candidate login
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
    
    # Update job_applications table to link with users
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS job_applications_new (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            job_id INTEGER,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT,
            resume_path TEXT,
            cover_letter TEXT,
            skills TEXT,
            experience TEXT,
            education TEXT,
            status TEXT DEFAULT 'pending',
            ai_score INTEGER,
            admin_notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (job_id) REFERENCES job_postings (id)
        )
    ''')
    
    # User notifications table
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
    
    # User saved jobs table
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
            ip_address TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    # Insert sample user (email: student@example.com, password: student123)
    try:
        cursor.execute('''
            INSERT INTO users (email, password, full_name, phone, location, skills, experience, education)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            'student@example.com',
            hash_password('student123'),
            'John Student',
            '+91-9876543210',
            'Bangalore, India',
            'Python, JavaScript, React, Node.js',
            '2 years',
            "Bachelor's Degree in Computer Science"
        ))
        print("✅ Sample user created: student@example.com / student123")
    except sqlite3.IntegrityError:
        print("ℹ️  Sample user already exists")
    
    conn.commit()
    conn.close()
    print("✅ User authentication system initialized!")

if __name__ == '__main__':
    print("🚀 Initializing User Authentication System...")
    print("=" * 60)
    init_user_system()
    print("=" * 60)
    print("✅ Setup complete!")
    print("\n📝 Sample User Credentials:")
    print("   Email: student@example.com")
    print("   Password: student123")
    