# test_images.py - Test if project images are loading
import sqlite3
import urllib.request
import urllib.error

def test_image_urls():
    """Test all project image URLs from database"""
    print("🔍 Testing Project Image URLs...")
    print("=" * 60)
    
    conn = sqlite3.connect('mastersolis.db')
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    
    projects = cursor.execute('SELECT id, title, image_url FROM projects').fetchall()
    
    if not projects:
        print("❌ No projects found in database!")
        print("   Run: python database.py")
        return
    
    print(f"Found {len(projects)} projects. Testing image URLs...\n")
    
    working = 0
    failed = 0
    
    for project in projects:
        try:
            # Try to open the URL
            req = urllib.request.Request(
                project['image_url'],
                headers={'User-Agent': 'Mozilla/5.0'}
            )
            response = urllib.request.urlopen(req, timeout=5)
            
            if response.status == 200:
                print(f"✅ {project['title']}")
                print(f"   URL: {project['image_url']}")
                print(f"   Status: OK ({response.status})\n")
                working += 1
            else:
                print(f"⚠️  {project['title']}")
                print(f"   URL: {project['image_url']}")
                print(f"   Status: {response.status}\n")
                failed += 1
                
        except urllib.error.URLError as e:
            print(f"❌ {project['title']}")
            print(f"   URL: {project['image_url']}")
            print(f"   Error: {str(e)}\n")
            failed += 1
        except Exception as e:
            print(f"❌ {project['title']}")
            print(f"   URL: {project['image_url']}")
            print(f"   Error: {str(e)}\n")
            failed += 1
    
    conn.close()
    
    print("=" * 60)
    print(f"📊 Results: {working} working, {failed} failed")
    print("=" * 60)
    
    if failed > 0:
        print("\n💡 SOLUTION:")
        print("   1. Delete database: rm mastersolis.db")
        print("   2. Reinitialize: python database.py")
        print("   3. Restart app: python app.py")
        print("\n   Using picsum.photos for reliable images")
    else:
        print("\n✅ All images are loading correctly!")

if __name__ == '__main__':
    test_image_urls()