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
from models.db_schemes import DataChunk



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

    return JSONResponse(
        
        content={"message": ResponseStatus.FILE_UPLOADED_SUCCESSFULLY.value,
                 "File ID": file_id,
                 #"Project_ID": str(project.id)
                 }
        
    )


@data_router.post("/process/{project_id}")
async def process_file(request: Request, project_id: str, process_request: ProcessRequest):

    file_id = process_request.file_id
    chunk_size = process_request.chunk_size
    overlap_size = process_request.overlap_size
    do_reset = process_request.do_reset

    project_model = await ProjectModel.create_instance(db_client= request.app.db_client)

    project = await project_model.create_or_get_project(project_id=project_id)

    process_controller = ProcessController(project_id=project_id)

    file_content = process_controller.get_file_content(file_id)

    file_chunks = process_controller.process_file_content(file_content=file_content, chunk_size=chunk_size,
                                                           overlap_size=overlap_size, file_id=file_id)

    if file_chunks is None or len(file_chunks) == 0:
        return JSONResponse(
            status_code=status.HTTP_400_BAD_REQUEST,
            content={"message": ResponseStatus.FILE_PROCESSED_FAILED.value,
                     "File ID": file_id,
                     "Chunks": file_chunks}
        )

    chunk_model = await ChunkModel.create_instance(db_client=request.app.db_client)

    if do_reset == 1:
        # Delete existing chunks for the project
        await chunk_model.delete_chunk_by_project_id(ObjectId(project.id))

    file_chunk_records = [DataChunk(
    chunk_text=chunk.page_content, chunk_order=i, chunk_metadata=chunk.metadata, chunk_project_id=ObjectId(project.id)
    ) for i, chunk in enumerate(file_chunks)]

    

    chunk_inserted_count = await chunk_model.insert_many_chunks(file_chunk_records)

    return JSONResponse(
        content={"message": ResponseStatus.FILE_PROCESSED_SUCCESSFULLY.value,
                 "File ID": file_id,
                 "Chunks Inserted": chunk_inserted_count}
    )