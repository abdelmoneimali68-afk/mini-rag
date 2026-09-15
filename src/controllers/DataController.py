from .BaseController import BaseController
from fastapi import UploadFile
from models import ResponseStatus
from controllers import ProjectController
import re

class DataController(BaseController):

    def __init__(self):
        super().__init__()
        self.size_scalle = 1048576  # 1 MB in bytes

    def validate_uploaded_file(self, file: UploadFile):

        if file.content_type not in self.app_settings.FILE_ALLOWED_TYPES:
            return False, f"{ResponseStatus.FILE_TYPE_NOT_ALLOWED.value}. Allowed types are: {self.app_settings.FILE_ALLOWED_TYPES}"

        if file.size > self.app_settings.FILE_MAX_SIZE_MB * self.size_scalle:
            return False, f"{ResponseStatus.FILE_SIZE_EXCEEDED.value} {self.app_settings.FILE_MAX_SIZE_MB} MB"

        return True, "File is valid"


    def generate_unique_filename(self, original_filename: str, project_id: str) -> str:
        """
        Generate a unique filename by appending a random string.
        """
        import os
        unique_key = self.generate_random_string(10)
        project_path = os.path.join(self.file_dir, project_id)
        os.makedirs(project_path, exist_ok=True)
        cleaned_filename = self.clean_file_name(original_filename)
        unique_filename = f"{unique_key}_{cleaned_filename}"
        full_file_path = os.path.join(project_path, unique_filename)

        while os.path.exists(full_file_path):
            unique_key = self.generate_random_string(10)
            unique_filename = f"{unique_key}_{cleaned_filename}"
            full_file_path = os.path.join(project_path, unique_filename)
        

        return full_file_path, unique_filename



    def clean_file_name(self, file_name: str) -> str:
        """
        Remove special characters from a file name.
        Keeps:
        - Letters (a-z, A-Z)
        - Numbers (0-9)
        - Underscore (_)
        - Dot (.)
        """
        # Remove all characters except letters, numbers, underscore, and dot
        cleaned_name = re.sub(r"[^a-zA-Z0-9_.]", "", file_name)

        return cleaned_name
