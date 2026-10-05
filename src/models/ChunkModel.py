from .db_schemes import DataChunk
from .enums.DataBaseEnum import DataBaseEnum
from bson.objectid import ObjectId
from pymongo import InsertOne
from .BaseDataModel import BaseDataModel


class ChunkModel(BaseDataModel):
    def __init__(self, db_client):
        super().__init__(db_client)
        self.collection = self.db_client[DataBaseEnum.COLLECTION_CHUNK_NAME.value]


    @classmethod
    async def create_instance(cls, db_client):
        instance = cls(db_client)
        await instance.init_collection()
        return instance

    async def init_collection(self):
        all_collections = await self.db_client.list_collection_names()
        if DataBaseEnum.COLLECTION_CHUNK_NAME.value not in all_collections:
            self.collection = self.db_client[DataBaseEnum.COLLECTION_CHUNK_NAME.value]
            indexes = DataChunk.get_indexes()
            for index in indexes:
                await self.collection.create_index(index["key"], name=index["name"], unique=index["unique"])

    async def create_chunk(self, chunk: DataChunk):
        result  = await self.collection.insert_one(chunk.model_dump(exclude_unset=True, by_alias=True))
        chunk.id = result.inserted_id
        return chunk

    async def get_chunk(self, chunk_id: str):
        chunk = await self.collection.find_one({"_id": ObjectId(chunk_id)})

        if chunk is None:
            return None 

        return DataChunk(**chunk)

    async def insert_many_chunks(self, chunks: list[DataChunk], batch_size: int = 100):

        total_inserted_count = 0

        for i in range(0, len(chunks), batch_size):
            batch = chunks[i:i + batch_size]
            operations = [InsertOne(chunk.model_dump(exclude_unset=True, by_alias=True)) for chunk in batch]
            inserted_count = await self.collection.bulk_write(operations)
            # print(f"Inserted {inserted_count} chunks in batch {i // batch_size + 1}")
            total_inserted_count += inserted_count.inserted_count

        return total_inserted_count

    async def delete_chunk_by_project_id(self, project_id: ObjectId):
        result = await self.collection.delete_many({"chunk_project_id": project_id})
        return result.deleted_count

    async def get_project_chunks(self, project_id: ObjectId, page_number: int=1, page_size: int=50):
        records = await self.collection.find({
                "chunk_project_id":project_id
            }).skip((page_number - 1) * page_size).limit(page_size).to_list(length=page_size)

        return [
        DataChunk(**record) for record in records
        ]
        