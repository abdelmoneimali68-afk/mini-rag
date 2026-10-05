from qdrant_client import models, QdrantClient
from qdrant_client.models import PointStruct
from ..VectorDBEnum import DistanceMethodEnums
from ..VectorDBInterface import VectorDBInterface
import logging
from typing import List
from models.db_schemes import RetrivedDocument



class QdrantDBProvider(VectorDBInterface):

    def __init__(self, db_path: str, distance_method: str) -> None:

        self.db_client = None
        self.db_path = db_path
        self.distance_method = distance_method

        if distance_method == DistanceMethodEnums.COSINE.value:
            self.distance_method = models.Distance.COSINE
        elif distance_method == DistanceMethodEnums.DOT.value:
            self.distance_method = models.Distance.DOT

        self.logger = logging.getLogger(__name__)


    def connect(self):
        self.db_client = QdrantClient(path=self.db_path, check_compatibility=False)

        if not self.db_client:
            self.logger.error("Eror connection with Vector DB")


    def disconnect(self):
        self.db_client = None

    def is_collection_existed(self, collection_name):
        return self.db_client.collection_exists(collection_name=collection_name)

    def get_all_collectiosn(self) -> List:
        return self.db_client.get_collections()

    def get_collection_info(self, collection_name: str) -> dict:
        info = self.db_client.get_collection(collection_name=collection_name).model_dump(mode='json')
        return info

    def delete_collection(self, collection_name: str) -> bool:
        if self.is_collection_existed(collection_name):
            return self.db_client.delete_collection(collection_name=collection_name)

    def create_collection(self, collection_name: str, 
                          embedding_size: int, 
                          do_reset: bool=False) -> bool:
        try:
            if do_reset:
                _ = self.delete_collection(collection_name)

            if not self.is_collection_existed(collection_name):
                self.db_client.create_collection(
                    collection_name=collection_name,
                    vectors_config=(
                        models.VectorParams(distance=self.distance_method,
                                            size=embedding_size)
                    )
                )
                return True
        except Exception as e:
            print("moneim")
            self.logger.error(e)
            return False

    def insert_one(self, collection_name: str,
                text: str, vector: list,
                metadata: dict = None, record_id: str = None):
        
        if not self.is_collection_existed(collection_name):
            self.logger.error(f"Can't insert recorde. The collection DNE {collection_name}")
            return False

        points = [PointStruct(
                id=str(uuid.uuid4()),
                payload={"text": text, "metadata":metadata},
                vector=vector
            )]
        _ = self.db_client.upload_points(
            collection_name=collection_name,
            points=points,
        )

        return True

    def insert_many(self, collection_name: str,
                texts: list, vectors: list,
                metadata: list = None, record_ids: list = None, batch_size: int=50):
        
        if not metadata:
            metadata = [None] * len(texts)

        # ids = [str(uuid.uuid4()) for _ in range(len(texts))]


        for i in range (0, len(texts), batch_size):
            batch_end = i + batch_size

            batch_text = texts[i: batch_end]
            batch_vector = vectors[i:batch_end]
            batch_metadata = metadata[i: batch_end ]
            batch_id = record_ids[i:batch_end]

            batch_points = [PointStruct(
                id=batch_id[x],
                payload={"text": batch_text[x], "metadata":batch_metadata[x]},
                vector=batch_vector[x]
            ) for x in range(len(batch_text)) 
            ]

            try:
                _ = self.db_client.upload_points(
                    collection_name=collection_name,
                    points=batch_points,
                )
            except Exception as e:
                self.logger.error(f"Error while insert batch records on DB {e}")
                return False

        return True

    def search_by_vector(self, collection_name: str,
                             vector: list, limit: int = 3):
        results =  self.db_client.query_points(
            collection_name=collection_name,
            query=vector,
            limit=3
        )

        if not results:
            return None
        
        from fastapi.encoders import jsonable_encoder

        results = jsonable_encoder(results) 

        return [RetrivedDocument(**{"score": r.get("score"), "text": r["payload"]["text"]}) for r in results["points"]]



        
        