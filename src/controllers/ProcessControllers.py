from .BaseController import BaseController
from .ProjectController import ProjectController
from langchain_community.document_loaders import TextLoader, PyPDFLoader
from models import ProcessEnums
import os
from langchain_text_splitters import RecursiveCharacterTextSplitter
from routes.schemes.data import ProcessRequest

class ProcessController(BaseController):

    def __init__(self, project_id: str):
        super().__init__()
        self.project_id = project_id
        self.project_path = ProjectController().get_project_path(project_id= project_id)


    def get_file_extension(self, file_name: str) -> str:
        """
        Get the file extension from a file name.
        """
        import os
        _, ext = os.path.splitext(file_name)
        
        return ext.lower()


    def get_file_loader(self, file_name: str):
        """
        Get the appropriate file loader based on the file extension.
        """
        file_extension = self.get_file_extension(file_name)
        file_path = os.path.join(self.project_path, file_name)

        if os.path.exists(file_path) is False:
            return None

        if file_extension == ProcessEnums.TXT.value:
            return TextLoader(file_path, encoding="utf-8")

        if file_extension == ProcessEnums.PDF.value:
            return PyPDFLoader(file_path)
        
        return None

    def get_file_content(self, file_name: str):
        """
        Get the content of the file using the appropriate loader.
        """
        loader = self.get_file_loader(file_name)
        if loader:
            return loader.load()
        else:
            return None

    def process_file_content(self, file_content: list, file_id: str, chunk_size: int=100, overlap_size: int=20):
        """
        Split the content of the file into chunks.
        """
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=overlap_size,
            length_function=len
        )


        file_content_texts = [con.page_content for con in file_content]
        file_content_metadata = [con.metadata for con in file_content]

        chunks = text_splitter.create_documents(file_content_texts, metadatas=file_content_metadata)

        return chunks