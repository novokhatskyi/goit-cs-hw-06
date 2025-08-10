import logging
from pymongo import MongoClient
from pymongo.server_api import ServerApi

uri = "mongodb://mongodb_service:27017"

def save_to_db(data: dict):
    try:
        client = MongoClient(uri, server_api=ServerApi("1"))
        db = client.DB_final_project
        collection = db.messages
        collection.insert_one(data)
        logging.info(f"Message saved {data}")
    except Exception as e:
        logging.error(f"Помилка збереження в MongoDB: {e}")
    finally:
        client.close()
