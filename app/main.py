from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import os

import psycopg2


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        code, message = 404, b"Not found"
        if self.path == "/health":
            try:
                connection = psycopg2.connect(
                    host="db", dbname="university", user="university_user",
                    password=os.environ["DB_PASSWORD"], connect_timeout=2
                )
                try:
                    with connection.cursor() as cursor:
                        cursor.execute("SELECT 1")
                finally:
                    connection.close()
                code, message = 200, b"Application is running"
            except psycopg2.Error:
                self.log_error("Database unavailable")
                code, message = 503, b"Database unavailable"
        self.send_response(code)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.send_header("Content-Length", str(len(message)))
        self.end_headers()
        self.wfile.write(message)


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 8000), Handler).serve_forever()
