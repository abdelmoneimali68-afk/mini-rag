from .VectorDBEnum import VectorDBEnums
from .providers import QdrantDBProvider
from controllers.BaseController import BaseController
import logging




class VectorDBProviderFactory:

    def __init__(self, config: dict):
        self.config = config
        self.base_controller = BaseController()
        self.logger = logging.getLogger(__name__)

    def create(self, provider: str):

        if provider == VectorDBEnums.QDRANT.value:

            db_path = self.base_controller.get_database_path(db_name=self.config.VECTOR_DB_BACKEND)
            print("Vector DB path ############", db_path)
            try:
                return QdrantDBProvider(
                    db_path=db_path,
                    distance_method=self.config.QDRANT_DB_DISTANCE_METHOD
                )
            except Exception as e:
                self.logger.error(e)
                return None
        
        return None