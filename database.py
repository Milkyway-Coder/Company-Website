import sqlite3
from datetime import datetime
import json
import os

def get_db():
    conn = sqlite3.connect('mastersolis.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()
    
    # Admin table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS admin (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            email TEXT
        )
    ''')
    
    # Insert default admin (password: admin123)
    cursor.execute('''
        INSERT OR IGNORE INTO admin (username, password, email) 
        VALUES (?, ?, ?)
    ''', ('admin', 'admin123', 'admin@mastersolis.com'))
    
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
    
    # Contact submissions table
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
    
    # Job postings table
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
    
    # Job applications table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS job_applications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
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
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (job_id) REFERENCES job_postings (id)
        )
    ''')
    
    # Blog posts table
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
    
    # Testimonials table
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
    
    # Analytics table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS analytics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            page TEXT,
            visits INTEGER DEFAULT 0,
            date TEXT
        )
    ''')
    
    # Insert sample data
    insert_sample_data(cursor)
    
    conn.commit()
    conn.close()
    print("✅ Database initialized successfully!")
    print("📊 Sample data inserted")
    print("🔑 Default admin created - Username: admin, Password: admin123")

def insert_sample_data(cursor):
    # Sample services
    services = [
        ('Web Development', 'Custom web applications built with modern technologies like React, Angular, and Vue.js', 'code'),
        ('Mobile App Development', 'Native and cross-platform mobile solutions for iOS and Android', 'smartphone'),
        ('AI/ML Solutions', 'Intelligent automation and machine learning integration for business processes', 'brain'),
        ('Cloud Services', 'Scalable cloud infrastructure and migration services on AWS, Azure, and GCP', 'cloud'),
        ('Digital Marketing', 'SEO, social media marketing, and content strategy for digital growth', 'megaphone'),
        ('UI/UX Design', 'User-centered design for exceptional experiences and conversions', 'palette')
    ]
    
    cursor.executemany('''
        INSERT OR IGNORE INTO services (title, description, icon) 
        VALUES (?, ?, ?)
    ''', services)
    
    # Sample projects with proper image URLs
    projects = [
        ('E-Commerce Platform', 'Full-stack e-commerce solution with payment integration, inventory management, and analytics dashboard', 
         'ecommerce,web,react,nodejs', 'https://images.unsplash.com/photo-1557821552-17105176677c?w=800&h=600&fit=crop', 'https://example.com/project1'),
        ('Healthcare Management System', 'Comprehensive patient management system with appointment scheduling, medical records, and telemedicine features', 
         'healthcare,mobile,flutter,firebase', 'https://images.unsplash.com/photo-1576091160399-112ba8d25d1d?w=800&h=600&fit=crop', 'https://example.com/project2'),
        ('AI Chatbot Platform', 'Customer service automation using NLP and machine learning for intelligent conversations', 
         'ai,chatbot,python,tensorflow', 'https://images.unsplash.com/photo-1531746790731-6c087fecd65a?w=800&h=600&fit=crop', 'https://example.com/project3'),
        ('Real Estate Portal', 'Property listing platform with virtual tours, mortgage calculator, and advanced search filters',
         'web,react,maps,real-estate', 'https://images.unsplash.com/photo-1560518883-ce09059eeffa?w=800&h=600&fit=crop', 'https://example.com/project4'),
        ('Food Delivery App', 'On-demand food delivery application with real-time tracking and multi-restaurant support',
         'mobile,flutter,maps,food', 'https://images.unsplash.com/photo-1526367790999-0150786686a2?w=800&h=600&fit=crop', 'https://example.com/project5'),
        ('Learning Management System', 'Online education platform with video courses, quizzes, and progress tracking',
         'web,education,video,angular', 'https://images.unsplash.com/photo-1501504905252-473c47e087f8?w=800&h=600&fit=crop', 'https://example.com/project6')
    ]
    
    cursor.executemany('''
        INSERT OR IGNORE INTO projects (title, description, tags, image_url, project_url) 
        VALUES (?, ?, ?, ?, ?)
    ''', projects)
    
    # Sample testimonials
    testimonials = [
        ('John Smith', 'Tech Corp', 'CTO', 
         'Mastersolis delivered an exceptional product that exceeded our expectations. Their team is professional, responsive, and highly skilled.', 5),
        ('Sarah Johnson', 'StartUp Inc', 'CEO', 
         'Working with Mastersolis was a great experience. They understood our requirements and delivered exactly what we needed.', 5),
        ('Michael Chen', 'Digital Solutions', 'Product Manager',
         'Outstanding quality and attention to detail. The team went above and beyond to ensure our success.', 5),
        ('Emily Davis', 'Global Enterprises', 'VP Engineering',
         'Highly recommended! Mastersolis transformed our legacy system into a modern, scalable solution.', 5)
    ]
    
    cursor.executemany('''
        INSERT OR IGNORE INTO testimonials (client_name, company, position, content, rating) 
        VALUES (?, ?, ?, ?, ?)
    ''', testimonials)
    
    # Sample job postings
    jobs = [
        ('Full Stack Developer', 'Engineering', 'Bangalore, India', 'Full-time',
         'We are looking for an experienced Full Stack Developer to join our growing team. You will work on cutting-edge projects using modern technologies and frameworks.',
         'Python, Flask, React, SQL, Git, AWS'),
        ('UI/UX Designer', 'Design', 'Remote', 'Full-time',
         'Join our creative team as a UI/UX Designer. You will be responsible for creating beautiful, intuitive user interfaces and exceptional user experiences.',
         'Figma, Adobe XD, User Research, Prototyping, HTML/CSS'),
        ('Data Scientist', 'AI/ML', 'Bangalore, India', 'Full-time',
         'Looking for a Data Scientist to develop machine learning models and derive insights from complex datasets.',
         'Python, TensorFlow, Pandas, SQL, Statistics, Machine Learning'),
        ('Mobile App Developer', 'Engineering', 'Bangalore, India', 'Full-time',
         'Develop high-quality mobile applications for iOS and Android platforms using Flutter or React Native.',
         'Flutter, React Native, Mobile UI, REST APIs, Git'),
        ('DevOps Engineer', 'Infrastructure', 'Remote', 'Full-time',
         'Manage and optimize our cloud infrastructure, CI/CD pipelines, and deployment processes.',
         'AWS, Docker, Kubernetes, Jenkins, Linux, Python')
    ]
    
    cursor.executemany('''
        INSERT OR IGNORE INTO job_postings (title, department, location, job_type, description, requirements) 
        VALUES (?, ?, ?, ?, ?, ?)
    ''', jobs)
    
    # Sample blog posts
    blogs = [
        ('The Future of AI in Software Development', 
         '''Artificial Intelligence is revolutionizing how we develop software. From code completion to automated testing, AI tools are making developers more productive than ever before.

In this article, we explore the latest AI-powered development tools and how they're changing the software development landscape. We'll look at GitHub Copilot, ChatGPT for coding, and other emerging technologies.

Key benefits include faster development cycles, reduced bugs, and improved code quality. However, developers still need to understand the fundamentals and review AI-generated code carefully.''',
         'Exploring the impact of AI on modern software development practices',
         'Tech Team', 'ai,software,development,technology', 'published'),
        
        ('Building Scalable Web Applications', 
         '''Scalability is crucial for modern web applications. Learn the best practices for building applications that can handle millions of users.

We cover architecture patterns like microservices, load balancing strategies, database optimization, caching mechanisms, and horizontal scaling techniques.

Real-world examples from companies like Netflix, Amazon, and Google show how these principles are applied at scale.''',
         'Best practices and patterns for creating scalable web applications',
         'Engineering Team', 'web,scalability,architecture,best-practices', 'published'),
        
        ('Mobile App Development Trends 2024', 
         '''The mobile app landscape is constantly evolving. Here are the top trends shaping mobile development in 2024.

Cross-platform frameworks like Flutter and React Native continue to gain popularity. AI integration in mobile apps is becoming standard. 5G is enabling new use cases.

We also discuss emerging technologies like AR/VR, IoT integration, and edge computing in mobile applications.''',
         'Latest trends and technologies in mobile app development',
         'Mobile Team', 'mobile,trends,flutter,react-native,technology', 'published')
    ]
    
    cursor.executemany('''
        INSERT OR IGNORE INTO blog_posts (title, content, summary, author, tags, status) 
        VALUES (?, ?, ?, ?, ?, ?)
    ''', blogs)

if __name__ == '__main__':
    print("🚀 Initializing Mastersolis Infotech Database...")
    print("=" * 60)
    init_db()
    print("=" * 60)
    print("✅ Setup complete! You can now run: python app.py")