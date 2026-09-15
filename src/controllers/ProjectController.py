from .BaseController import BaseController
from fastapi import UploadFile
from models import ResponseStatus
import os


class ProjectController(BaseController):
    def __init__(self):
        super().__init__()

    def get_project_path(self, project_id: str):
        """
        Get the path to the project directory based on the project ID.
        """
        project_path = os.path.join(self.file_dir, project_id)

        os.makedirs(project_path, exist_ok=True)  # Ensure the directory exists
        return project_path