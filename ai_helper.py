import json
import re

class AIHelper:
    '''
    AI Helper class for generating content and analyzing data
    Uses Claude API for intelligent features
    '''
    
    @staticmethod
    async def generate_content(prompt, context=""):
        '''Generate AI content using Claude API'''
        try:
            response = await fetch("https://api.anthropic.com/v1/messages", {
                "method": "POST",
                "headers": {
                    "Content-Type": "application/json",
                },
                "body": json.dumps({
                    "model": "claude-sonnet-4-20250514",
                    "max_tokens": 1000,
                    "messages": [
                        {"role": "user", "content": f"{context}\\n\\n{prompt}"}
                    ],
                })
            })
            
            data = await response.json()
            return data['content'][0]['text']
        except Exception as e:
            return f"AI generation unavailable: {str(e)}"
    
    @staticmethod
    def analyze_resume(text):
        '''Analyze resume and extract key information'''
        skills = []
        experience = ""
        education = ""
        
        # Simple keyword extraction
        skill_keywords = ['python', 'java', 'javascript', 'react', 'node', 'sql', 
                         'aws', 'docker', 'kubernetes', 'ai', 'ml', 'data']
        
        text_lower = text.lower()
        for keyword in skill_keywords:
            if keyword in text_lower:
                skills.append(keyword.title())
        
        # Extract experience (simplified)
        exp_match = re.search(r'(\\d+)\\+?\\s*years?', text_lower)
        if exp_match:
            experience = f"{exp_match.group(1)} years"
        
        return {
            'skills': ', '.join(skills) if skills else 'Not specified',
            'experience': experience or 'Not specified',
            'education': 'Extracted from resume'
        }
    
    @staticmethod
    def calculate_job_match_score(application_skills, job_requirements):
        '''Calculate match score between application and job'''
        if not application_skills or not job_requirements:
            return 50
        
        app_skills = set([s.strip().lower() for s in application_skills.split(',')])
        req_skills = set([s.strip().lower() for s in job_requirements.split(',')])
        
        if not req_skills:
            return 50
        
        matches = len(app_skills.intersection(req_skills))
        score = int((matches / len(req_skills)) * 100)
        return min(score, 100)
    
    @staticmethod
    def generate_email_response(name, type='contact'):
        '''Generate automated email responses'''
        responses = {
            'contact': f'''Dear {name},

Thank you for reaching out to Mastersolis Infotech. We have received your message and our team will review it shortly.

We aim to respond to all inquiries within 24-48 hours. If your matter is urgent, please call us at +91-XXXX-XXXX.

Best regards,
Mastersolis Infotech Team''',
            
            'application': f'''Dear {name},

Thank you for applying to Mastersolis Infotech. We have received your application and our recruitment team is currently reviewing it.

We appreciate your interest in joining our team. If your profile matches our requirements, we will contact you within 5-7 business days to discuss the next steps.

Best regards,
HR Team
Mastersolis Infotech'''
        }
        
        return responses.get(type, responses['contact'])
    
    @staticmethod
    def generate_blog_summary(content, max_words=50):
        '''Generate blog summary (simplified version)'''
        sentences = content.split('.')
        summary = '. '.join(sentences[:2]) + '.'
        return summary[:200] + '...' if len(summary) > 200 else summary
    
    @staticmethod
    def generate_seo_description(title, content):
        '''Generate SEO description'''
        return f"{title} - {content[:150]}..."

# For server-side use (without async)
def generate_team_intro():
    return "Our team of experienced professionals is dedicated to delivering innovative solutions."

def generate_service_description(service_name):
    descriptions = {
        'web': 'Cutting-edge web development services using modern frameworks and best practices.',
        'mobile': 'Native and cross-platform mobile applications for iOS and Android.',
        'ai': 'Artificial Intelligence and Machine Learning solutions for business automation.',
        'cloud': 'Scalable cloud infrastructure design, migration, and management services.'
    }
    return descriptions.get(service_name.lower(), 'Professional IT services tailored to your needs.')

print("Setup files created. Now creating the main application...")
print("\nInstructions:")
print("1. Create a folder named 'mastersolis_website'")
print("2. Save the code files as shown in the structure")
print("3. Run: pip install -r requirements.txt")
print("4. Run: python database.py (to initialize database)")
print("5. Run: python app.py")
print("6. Open: http://localhost:5000")
print("\nDefault admin login: username='admin', password='admin123'")