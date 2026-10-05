from helpers.config import get_settings
import os

class BaseController:

    def __init__(self):
        self.app_settings = get_settings()
        self.base_path = os.path.dirname( os.path.dirname(__file__) )
        self.file_dir = os.path.join(self.base_path, "assets/files")

        self.database_dir = os.path.join(self.base_path, "assets/database")



    def generate_random_string(self, length: int = 10) -> str:
        """
        Generate a random string of specified length.
        """
        import string, random
        return ''.join(random.choices(string.ascii_letters + string.digits, k=length))

    def get_database_path(self, db_name: str):

        database_path = os.path.join(self.database_dir, db_name)

        os.makedirs(database_path, exist_ok=True)

        return database_path

        