from bson import ObjectId
from fastapi import FastAPI, APIRouter, Depends, UploadFile, status, Request
from fastapi.responses import JSONResponse
from helpers.config import get_settings, Settings
from controllers import DataController, ProjectController, ProcessController
import os
import aiofiles
from models import ResponseStatus
import logging
from .schemes.data import ProcessRequest
from models.ProjectModel import ProjectModel
from models.ChunkModel import ChunkModel
from models.db_schemes import DataChunk, Resource
from models.ResourceModel import ResourceModel
from models.enums.ResourceTypeEnum import ResourceTypeEnum



logger = logging.getLogger('uvicorn.error')

data_router = APIRouter(
    prefix="/data"
)


 
@data_router.post("/upload/{project_id}")
async def upload_file(request: Request, project_id: str, file: UploadFile, app_settings : Settings = Depends(get_settings)):

    project_model = await ProjectModel.create_instance(db_client= request.app.db_client)

    project = await project_model.create_or_get_project(project_id=project_id)

    is_valid = DataController().validate_uploaded_file(file)

    if not is_valid[0]:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"message": is_valid[1]}
        )

    file_path, file_id = DataController().generate_unique_filename(file.filename, project_id)

    print(f"File ID is {file_id}")

    # file_path = os.path.join(project_path, new_filename)
    try:
        async with aiofiles.open(file_path, "wb") as f:
            while chunk := await file.read(app_settings.FILE_DEFAULT_MAX_CHUNK_SIZE):
                await f.write(chunk)
    except Exception as e:

        logger.error(f"Error occurred while uploading file: {e}")
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={"message": ResponseStatus.FILE_UPLOADED_FAILED.value, "error": str(e)}
        )

    # create instance of resource 
    resource_model = await ResourceModel.create_instance(db_client=request.app.db_client)

    # create an object of resource
    new_resource = Resource(
        resource_project_id=project.id,
        resource_type= ResourceTypeEnum.RESOURCE_TYPE_FILE.value,
        resource_name= file_id,
        resource_size= os.path.getsize(file_path)
    )

    resource_record = await resource_model.create_resource(resource=new_resource)

    return JSONResponse(
        
        content={"message": ResponseStatus.FILE_UPLOADED_SUCCESSFULLY.value,
                 "File ID": str(resource_record.id),
                 #"Project_ID": str(project.id)
                 }
        
    )


@data_router.post("/process/{project_id}")
async def process_file(request: Request, project_id: str, process_request: ProcessRequest):

    chunk_size = process_request.chunk_size
    overlap_size = process_request.overlap_size
    do_reset = process_request.do_reset

    project_model = await ProjectModel.create_instance(db_client= request.app.db_client)

    project = await project_model.create_or_get_project(project_id=project_id)

    resource_model = await ResourceModel.create_instance(db_client=request.app.db_client)


    project_files_ids = {}

    if process_request.file_id:
        record = await resource_model.get_resource_by_project_id_and_name(project_id=project.id, resource_name=process_request.file_id)
        if record:
            project_files_ids = {record.id:record.resource_name}

        if not project_files_ids:
            return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"message": ResponseStatus.FILE_NOT_FOUND.value,
                        "Resource_ID": process_request.file_id}
            )
    else:
        project_files = await resource_model.get_resources(project_id=project.id, resource_type=ResourceTypeEnum.RESOURCE_TYPE_FILE.value)
        project_files_ids = {file.id:file.resource_name for file in project_files}



    process_controller = ProcessController(project_id=project_id)
    chunk_model = await ChunkModel.create_instance(db_client=request.app.db_client)

    if do_reset == 1:
        # Delete existing chunks for the project
        await chunk_model.delete_chunk_by_project_id(ObjectId(project.id))

    chunk_inserted_count = 0
    no_file_processed = 0

    for resource_id, file_id in project_files_ids.items():

        file_content = process_controller.get_file_content(file_id)

        if file_content is None:
            logger.error(f"This file is not found in the project: {file_id}")
            continue

        no_file_processed += 1
        file_chunks = process_controller.process_file_content(file_content=file_content, chunk_size=chunk_size,
                                                            overlap_size=overlap_size, file_id=file_id)

        
        file_chunk_records = [DataChunk(
        chunk_text=chunk.page_content, chunk_order=i, chunk_metadata=chunk.metadata, chunk_project_id=ObjectId(project.id),
        resource_id=ObjectId(resource_id) if resource_id else None
        ) for i, chunk in enumerate(file_chunks)]

        
        chunk_inserted_count += await chunk_model.insert_many_chunks(file_chunk_records)

    return JSONResponse(
        content={"message": ResponseStatus.FILE_PROCESSED_SUCCESSFULLY.value,
                "No_Files": no_file_processed,
                "Processed_Chunks": chunk_inserted_count}
    )