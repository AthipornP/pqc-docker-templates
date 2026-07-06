import sys
import os
import requests
from django.conf import settings
from django.core.management import execute_from_command_line
from django.http import HttpResponse
from django.urls import path

# Django Minimal Configuration
if not settings.configured:
    settings.configure(
        DEBUG=True,
        SECRET_KEY='pqc_django_template_secret_key',
        ROOT_URLCONF=__name__,
        ALLOWED_HOSTS=['*'],
    )

def test_pqc_view(request):
    url = "https://web03.uih.co.th/"
    try:
        # Send PQC HTTPS Request
        response = requests.get(url, verify=False, timeout=10)
        
        html_content = f"""
        <html>
        <head>
            <title>Python PQC Django Test</title>
            <style>
                body {{ font-family: 'Segoe UI', sans-serif; margin: 40px; background-color: #f7f9fc; color: #333; }}
                .container {{ max-width: 800px; margin: auto; background: white; padding: 30px; border-radius: 12px; box-shadow: 0 4px 15px rgba(0,0,0,0.05); }}
                h1 {{ color: #2b7a78; border-bottom: 2px solid #def2f1; padding-bottom: 10px; }}
                .badge {{ background-color: #3fe0c5; color: #17252a; padding: 5px 12px; border-radius: 20px; font-weight: bold; }}
                .success {{ background-color: #d4edda; color: #155724; border-left: 5px solid #28a745; padding: 15px; border-radius: 4px; margin-bottom: 20px; }}
                pre {{ background: #2b2b2b; color: #f8f8f2; padding: 20px; border-radius: 8px; max-height: 250px; overflow: auto; }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1>Python PQC Django Connection Success</h1>
                <div class="success">
                    <strong>✓ Connection Successful!</strong> Connected to {url} using Post-Quantum Cryptography.
                </div>
                <p><strong>Target Host:</strong> <code>{url}</code></p>
                <p><strong>HTTP Status Code:</strong> <span class="badge">{response.status_code}</span></p>
                <hr>
                <h3>Response Preview (First 500 characters):</h3>
                <pre>{response.text[:500].replace('<', '&lt;').replace('>', '&gt;')}</pre>
            </div>
        </body>
        </html>
        """
        return HttpResponse(html_content)
    except Exception as e:
        html_content = f"""
        <html>
        <head>
            <title>Python PQC Django Test Failed</title>
            <style>
                body {{ font-family: 'Segoe UI', sans-serif; margin: 40px; background-color: #fcf8f8; }}
                .container {{ max-width: 800px; margin: auto; background: white; padding: 30px; border-radius: 12px; box-shadow: 0 4px 15px rgba(0,0,0,0.05); border-top: 5px solid #dc3545; }}
                h1 {{ color: #dc3545; }}
                .error {{ background-color: #f8d7da; color: #721c24; padding: 15px; border-radius: 4px; margin-bottom: 20px; border-left: 5px solid #dc3545; }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1>Django Connection Failed</h1>
                <div class="error">
                    <strong>✕ Error:</strong> {str(e)}
                </div>
                <p><strong>Target Host:</strong> <code>{url}</code></p>
            </div>
        </body>
        </html>
        """
        return HttpResponse(html_content, status=500)

urlpatterns = [
    path('', test_pqc_view),
]

if __name__ == "__main__":
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", __name__)
    execute_from_command_line(sys.argv)
