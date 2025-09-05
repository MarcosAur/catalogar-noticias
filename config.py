import os
import dotenv

dotenv.load_dotenv()

genai_key = os.getenv("GENAI_API_KEY")
db_user = os.getenv("DB_USER")
db_password = os.getenv("DB_PASSWORD")
db_host = os.getenv("DB_HOST")
db_port = os.getenv("DB_PORT")
db_name = os.getenv("DB_NEWS")