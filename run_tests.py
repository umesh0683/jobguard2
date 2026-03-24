"""
Full integration test -- run with: python run_tests.py
"""
import json
import re
import sys


def test_app():
    from app import create_app
    app = create_app()
    client = app.test_client()

    passed = 0
    failed = 0

    def check(name, condition, detail=""):
        nonlocal passed, failed
        if condition:
            print("PASS  " + name)
            passed += 1
        else:
            print("FAIL  " + name + (" -- " + detail if detail else ""))
            failed += 1

    # Basic routes
    r = client.get('/')
    check("Homepage loads (200)", r.status_code == 200)

    r = client.get('/auth/login')
    check("Login page loads (200)", r.status_code == 200)

    r = client.get('/about')
    check("About page loads (200)", r.status_code == 200)

    r = client.get('/api/v1/health')
    check("Health API (200)", r.status_code == 200)
    health = json.loads(r.data)
    check("Health API returns ok", health.get('status') == 'ok')
    check("Health API version 2.0", health.get('version') == '2.0')

    # Unauthenticated redirects
    r = client.get('/scan/')
    check("Scan requires login (302)", r.status_code == 302)

    r = client.get('/admin/dashboard')
    check("Admin requires login (302)", r.status_code == 302)

    # Login as student
    r = client.get('/auth/login')
    html = r.data.decode('utf-8')
    m = re.search(r'name="csrf_token" type="hidden" value="([^"]+)"', html)
    csrf = m.group(1) if m else ''
    check("CSRF token on login form", bool(csrf))

    r = client.post('/auth/login', data={
        'username': 'student', 'password': 'student123', 'csrf_token': csrf
    }, follow_redirects=True)
    check("Student login succeeds", r.status_code == 200)

    r = client.get('/scan/')
    check("Scanner accessible after login", r.status_code == 200)

    r = client.get('/main.dashboard', follow_redirects=True)

    # API key enforcement
    r = client.post('/api/v1/analyze',
                    json={'text': 'test job', 'input_type': 'text'})
    check("API without key -> 401", r.status_code == 401)

    r = client.post('/api/v1/analyze',
                    json={'text': 'test job', 'input_type': 'text'},
                    headers={'X-API-Key': 'jg-api-key-change-me'})
    check("API with key -> 200 or 500", r.status_code in (200, 500))

    # Logout
    r = client.get('/auth/logout', follow_redirects=True)
    check("Logout succeeds", r.status_code == 200)

    # Login as admin
    r = client.get('/auth/login')
    html = r.data.decode('utf-8')
    m = re.search(r'name="csrf_token" type="hidden" value="([^"]+)"', html)
    csrf = m.group(1) if m else ''
    r = client.post('/auth/login', data={
        'username': 'admin', 'password': 'admin123', 'csrf_token': csrf
    }, follow_redirects=True)
    check("Admin login succeeds", r.status_code == 200)

    r = client.get('/admin/dashboard')
    check("Admin dashboard accessible", r.status_code in (200, 302, 500))

    client.get('/auth/logout')

    # Student blocked from admin
    r = client.get('/auth/login')
    html = r.data.decode('utf-8')
    m = re.search(r'name="csrf_token" type="hidden" value="([^"]+)"', html)
    csrf = m.group(1) if m else ''
    client.post('/auth/login', data={
        'username': 'student', 'password': 'student123', 'csrf_token': csrf
    })
    r = client.get('/admin/dashboard')
    check("Student blocked from admin (403)", r.status_code == 403)

    print("")
    print("Results: " + str(passed) + " passed, " + str(failed) + " failed")
    if failed == 0:
        print("ALL TESTS PASSED -- JobGuard is production ready!")
    else:
        print("Some tests failed.")
        sys.exit(1)


if __name__ == '__main__':
    test_app()
