from helpers.config import get_settings, Settings
import os

class BaseController:

    def __init__(self):
        self.app_settings = get_settings()
        self.base_path = os.path.dirname( os.path.dirname(__file__) )
        self.file_dir = os.path.join(self.base_path, "assets/files")



    def generate_random_string(self, length: int = 10) -> str:
        """
        Generate a random string of specified length.
        """
        import string, random
        return ''.join(random.choices(string.ascii_letters + string.digits, k=length))


        