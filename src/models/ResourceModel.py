from .BaseDataModel import BaseDataModel
from .db_schemes import Resource
from .enums.DataBaseEnum import DataBaseEnum
from bson.objectid import ObjectId

class ResourceModel(BaseDataModel):
    def __init__(self, db_client):
        super().__init__(db_client)
        self.collection = self.db_client[DataBaseEnum.COLLECTION_RESOURCE_NAME.value]

    @classmethod
    async def create_instance(cls, db_client):
        instance = cls(db_client)
        await instance.init_collection()
        return instance

    async def init_collection(self):
        all_collections = await self.db_client.list_collection_names()
        if DataBaseEnum.COLLECTION_RESOURCE_NAME.value not in all_collections:
            self.collection = self.db_client[DataBaseEnum.COLLECTION_RESOURCE_NAME.value]
            indexes = Resource.get_indexes()
            for index in indexes:
                await self.collection.create_index(
                    index["key"], 
                    name=index["name"], 
                    unique=index["unique"]
                    )

    async def create_resource(self, resource: Resource):
        resource_dict = resource.model_dump(exclude_unset=True, by_alias=True)
        result = await self.collection.insert_one(resource_dict)
        resource.id = result.inserted_id
        return resource

    async def get_resources(self, project_id: str, resource_type: str):
        records = await self.collection.find({"resource_project_id": object(project_id) if isinstance(project_id, str) else project_id,
                                               "resource_type": resource_type}).to_list(length=None)

        return [Resource(**record) for record in records]


    async def get_resource_by_project_id_and_name(self, project_id: str, resource_name: str):
        record = await self.collection.find_one({"resource_project_id": ObjectId(project_id) if isinstance(project_id, str) else project_id,
                                                 "resource_name": resource_name})
        if record:
            return Resource(**record)
        return None