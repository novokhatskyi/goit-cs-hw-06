from rich import print
import socket
from http.server import HTTPServer, BaseHTTPRequestHandler
import json
import os
import urllib.parse
import pathlib
import mimetypes

HOST = "0.0.0.0"
PORT = 3000
BUFFER_SIZE = 4096
ENCODING = "utf-8"

class HttpHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        data = self.rfile.read(int(self.headers['Content-Length']))
        print(data)
        data_parse = urllib.parse.unquote_plus(data.decode())
        print(data_parse)
        data_dict = {key: value for key, value in [el.split('=') for el in data_parse.split('&')]}
        print(data_dict)
        self.send_response(302)
        self.send_header('Location', '/')
        self.end_headers()

        # Формуємо JSON з даних форми
        json_data = json.dumps(data_dict) + "\n"

        # Відправляємо на SocketServer
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                sock.connect(("socket-srv", 5001)) 
                sock.sendall(json_data.encode(ENCODING))
        except:
            print("Не вдалося підключитися до Socket-сервера")

    def do_GET(self):
        pr_url = urllib.parse.urlparse(self.path)
        if pr_url.path == '/':
            self.send_html_file('templates/index.html')
        elif pr_url.path == '/message.html':
            self.send_html_file('templates/message.html')
        elif pr_url.path == '/style.css':
            self.path = '/static/style.css'
            return self.send_static()
        elif pr_url.path == '/logo.png':
            self.path = '/static/logo.png'
            return self.send_static()
        else:
            if pathlib.Path().joinpath(pr_url.path[1:]).exists():
                self.send_static()
            else:
                self.send_html_file('templates/error.html', 404)

    
    def send_html_file(self, filename, status=200):
        self.send_response(status)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        with open(filename, 'rb') as fd:
            self.wfile.write(fd.read())

    def send_static(self):
        try:
            self.send_response(200)
            mime_type, _ = mimetypes.guess_type(self.path)
            if mime_type:
                self.send_header("Content-type", mime_type)
            else:
                self.send_header("Content-type", 'application/octet-stream')
            self.end_headers()

            with open(f'.{self.path}', 'rb') as file:
                self.wfile.write(file.read())

        except FileNotFoundError:
            self.send_response(404)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(b"<h1>404 - File Not Found</h1>")

def run(server_class=HTTPServer, handler_class=HttpHandler):
    server_address = (HOST, PORT)
    http = server_class(server_address, handler_class)
    print(f"HTTP сервер запущено на {HOST}:{PORT}")
    try:
        http.serve_forever()
    except KeyboardInterrupt:
        http.server_close()


if __name__ == '__main__':
    run()
