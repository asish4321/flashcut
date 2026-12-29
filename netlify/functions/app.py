"""
Netlify serverless function wrapper for Flask app.
Netlify uses this to run the Flask app as a serverless function.
"""
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(__file__))))

from app import app

def handler(event, context):
    """AWS Lambda / Netlify Functions handler."""
    from urllib.parse import urlencode

    # Build WSGI environ from the Netlify event
    path    = event.get('path', '/')
    method  = event.get('httpMethod', 'GET')
    headers = event.get('headers') or {}
    qs      = event.get('queryStringParameters') or {}
    body    = event.get('body', '') or ''

    if isinstance(body, str):
        body = body.encode('utf-8')

    environ = {
        'REQUEST_METHOD':  method,
        'PATH_INFO':       path,
        'QUERY_STRING':    urlencode(qs),
        'CONTENT_LENGTH':  str(len(body)),
        'CONTENT_TYPE':    headers.get('content-type', ''),
        'wsgi.input':      __import__('io').BytesIO(body),
        'wsgi.errors':     sys.stderr,
        'wsgi.url_scheme': 'https',
        'wsgi.multithread':  False,
        'wsgi.multiprocess': False,
        'wsgi.run_once':     False,
        'SERVER_NAME':     'netlify',
        'SERVER_PORT':     '443',
        'SERVER_PROTOCOL': 'HTTP/1.1',
    }

    # Add HTTP headers to environ
    for key, val in headers.items():
        key = key.upper().replace('-', '_')
        if key == 'CONTENT_TYPE':
            environ['CONTENT_TYPE'] = val
        elif key == 'CONTENT_LENGTH':
            environ['CONTENT_LENGTH'] = val
        else:
            environ['HTTP_' + key] = val

    # Collect response
    response_started = {}
    body_parts       = []

    def start_response(status, response_headers, exc_info=None):
        response_started['status']  = status
        response_started['headers'] = dict(response_headers)

    result = app(environ, start_response)
    for chunk in result:
        body_parts.append(chunk)

    status_code = int(response_started['status'].split(' ')[0])
    resp_body   = b''.join(body_parts).decode('utf-8', errors='replace')

    return {
        'statusCode': status_code,
        'headers':    response_started.get('headers', {}),
        'body':       resp_body,
    }
