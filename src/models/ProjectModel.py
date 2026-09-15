from .BaseDataModel import BaseDataModel
from .db_schemes.project import Project
from .enums.DataBaseEnum import DataBaseEnum

class ProjectModel(BaseDataModel):
    def __init__(self, db_client):
        super().__init__(db_client)
        self.collection = self.db_client[DataBaseEnum.COLLECTION_PROJECT_NAME.value]

    @classmethod
    async def create_instance(cls, db_client):
        instance = cls(db_client)
        await instance.init_collection()
        return instance

    async def init_collection(self):
        all_collections = await self.db_client.list_collection_names()
        if DataBaseEnum.COLLECTION_PROJECT_NAME.value not in all_collections:
            self.collection = self.db_client[DataBaseEnum.COLLECTION_PROJECT_NAME.value]
            indexes = Project.get_indexes()
            for index in indexes:
                await self.collection.create_index(index["key"], name=index["name"], unique=index["unique"])

    async def create_project(self, project: Project):
        project_dict = project.model_dump(exclude_unset=True, by_alias=True)
        result = await self.collection.insert_one(project_dict)
        project._id = result.inserted_id
        return str(project)

    async def create_or_get_project(self, project_id: str):
        existing_project = await self.collection.find_one({"project_id": project_id})

        if not existing_project:
            project = Project(project_id=project_id)
            project =  await self.create_project(project)
            return project

        return Project(**existing_project)


    async def get_all_projects(self, page: int=1, page_size:int = 10):
        total_documents = await self.collection.count_documents({})
        if total_documents == 0:
            return [], 0

        total_pages = total_documents // page_size + (1 if total_documents % page_size > 0 else 0)

        cursor = self.collection.find().skip((page - 1) * page_size).limit(page_size)
        projects = []
        async for project in cursor:
            projects.append(Project(**project))

        return projects, total_pages