import socket
import threading
from datetime import datetime
import logging
import json
from database import save_to_db

HOST = "0.0.0.0"
PORT = 5001
BUFFER_SIZE = 4096
ENCODING = "utf-8"


logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')

def parse_message(line: str) -> dict:
    """
    Приймає один рядок JSON (без \n), повертає dict з полями:
    {"username": <str>, "message": <str>}
    Кидає ValueError з чітким описом, якщо щось не так.
    """
    if not isinstance(line, str):
        raise ValueError("Очікував рядок (str), отримав інший тип.")
    line = line.strip()
    if not line:
        raise ValueError("Порожній рядок повідомлення.")

    try:
        data = json.loads(line)
    except json.JSONDecodeError as e:
        raise ValueError(f"Невалідний JSON: {e.msg}") from e

    if not isinstance(data, dict):
        raise ValueError("Дані не відповідають типу Словник")

    username = data.get("username")
    message = data.get("message")

    if not isinstance(username, str) or not isinstance(message, str):
        raise ValueError("Поля 'username' і 'message' мають бути рядками (str).")

    username = username.strip()
    message = message.strip()

    if not username:
        raise ValueError("Поле 'username' порожнє.")
    if not message:
        raise ValueError("Поле 'message' порожнє.")

    data["username"] = username
    data["message"] = message
    return data

def add_time_to_message(data: dict) -> dict:
    # Додамо до нашого вже сформованого словнкиа поточну дату
    data["date"] = datetime.now().isoformat(sep=" ", timespec="microseconds")
    return data


def handle_client(conn, addr):
    logging.info(f"Підключення від {addr}")
    buffer = ""

    try:
        while True:
            data = conn.recv(BUFFER_SIZE)
            if not data:
                break  # клієнт закрив з'єднання
            buffer += data.decode(ENCODING)

            # обробляємо всі повні повідомлення
            while "\n" in buffer:
                line, buffer = buffer.split("\n", 1)
                try:
                    parsed = parse_message(line)
                    parsed = add_time_to_message(parsed)
                    save_to_db(parsed)
                except ValueError as e:
                    logging.error(f"Помилка парсингу: {e}")
    except Exception as e:
        logging.error(f"Помилка обробки клієнта {addr}: {e}")
    finally:
        conn.close()
        logging.info(f"З'єднання з {addr} закрито")

def serve_forever():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_socket.bind((HOST, PORT))
        server_socket.listen()
        logging.info(f"Сервер слухає на {HOST}:{PORT}")

        try:
            while True:
                conn, addr = server_socket.accept()
                client_thread = threading.Thread(target=handle_client, args=(conn, addr), daemon=True)
                client_thread.start()
        except KeyboardInterrupt:
            logging.info("Сервер зупинено вручну.")

if __name__ == "__main__":
    serve_forever()




