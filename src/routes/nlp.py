from fastapi import FastAPI, APIRouter, status, Request
from routes.schemes.nlp import PushRequest, SearchRequest
from fastapi.responses import JSONResponse
from models.ProjectModel import ProjectModel
from models.ChunkModel import ChunkModel
from controllers.NLPController import NLPController
import logging
from models.enums.ResponseEnums import ResponseStatus
from fastapi.encoders import jsonable_encoder
from fast_langdetect import detect, detect_language


logger = logging.getLogger('uvicorn.error')



nlp_router = APIRouter(
    prefix="/api/v1/nlp",
    tags=["api_v1", "nlp"]
)

@nlp_router.post("/index/push/{project_id}")
async def index_project(request: Request, project_id: str, push_request: PushRequest):

    project_model = await ProjectModel.create_instance(
        db_client=request.app.db_client
    )

    chunk_model = await ChunkModel.create_instance(
        db_client=request.app.db_client
    )

    project = await project_model.create_or_get_project(project_id=project_id)

    if not project:
        return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"message": ResponseStatus.VECTORDB_PROJECT_NOT_FOUND.value}
            )

    nlp_controller = NLPController(
        vectordb_client=request.app.vector_db_client,
        ebdding_client=request.app.embedding_model,
        generation_client=request.app.generation_model
    )

    has_record = True
    page_no = 1
    inserted_items_count = 0
    idx = 0

    while has_record:
        page_chunk = await chunk_model.get_project_chunks(
            project_id=project.id,
            page_number = page_no
        )
        print("page_chunk length is", len(page_chunk))

        if len(page_chunk):
            page_no +=1

        if not page_chunk or len(page_chunk) ==0:
            has_record = False
            break
        chunk_ids = list(range(idx, idx + len(page_chunk)))
        idx += len(page_chunk)

        is_inserted = nlp_controller.index_into_vector_db(
            project=project,
            chunks=page_chunk,
            chunk_ids=chunk_ids,
            do_reset=push_request.do_reset
        )

        if not is_inserted:
            return JSONResponse(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    content={"message": ResponseStatus.ERROR_WHILE_INSERT_CHUNKS.value}
                )
        
        inserted_items_count += len(page_chunk)
        
    return JSONResponse(
            content={"message": ResponseStatus.INSERT_CHUNKS_INTO_VECTOR_SUCCESS.value,
                     "inserted_items_count":inserted_items_count
                     }
        )

@nlp_router.get("/index/info/{project_id}")
async def get_project_index_info(request: Request, project_id: str):
    
    project_model = await ProjectModel.create_instance(
            db_client=request.app.db_client
        )
    
    
    project = await project_model.create_or_get_project(project_id=project_id)

    nlp_controller = NLPController(
            vectordb_client=request.app.vector_db_client,
            ebdding_client=request.app.embedding_model,
            generation_client=request.app.generation_model
        )

    collection_info = nlp_controller.get_vector_db_collection_info(
        project=project
    )

    

    return jsonable_encoder(collection_info)

    # return JSONResponse(
    #             content={"message": ResponseStatus.VECTOR_COLLECTION_RETRIVAL_SUCCESS,
    #                      "collection Info":collection_info
    #                      }
    #         )

@nlp_router.post("/index/search/{project_id}")
async def search_index(request: Request, project_id: str, search_request: SearchRequest):

    project_model = await ProjectModel.create_instance(
            db_client=request.app.db_client
        )
    
    
    project = await project_model.create_or_get_project(project_id=project_id)

    print("project id is", project.project_id)

    nlp_controller = NLPController(
            vectordb_client=request.app.vector_db_client,
            ebdding_client=request.app.embedding_model,
            generation_client=request.app.generation_model,
            template_parser = request.app.template_parser,
        )

    nlp_search_results = nlp_controller.search_vector_db_collection(
        project=project,
        text=search_request.text,
        limit=search_request.limit
    )


    if not nlp_search_results:
        return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST,
                content={"message": ResponseStatus.ERROR_WHILE_SEARCHING.value}
            )

    return JSONResponse(
                    content={"content": jsonable_encoder(nlp_search_results)}
                )


@nlp_router.post("/rag/answer/{project_id}")
async def answer_rag_question(request: Request, project_id: str, search_request: SearchRequest):

    query_lang = detect_language(search_request.text)
    
    request.app.template_parser.set_language(language=str(query_lang).lower())

    project_model = await ProjectModel.create_instance(
            db_client=request.app.db_client
        )
    
    
    project = await project_model.create_or_get_project(project_id=project_id)

    print("project id is", project.project_id)

    nlp_controller = NLPController(
            vectordb_client=request.app.vector_db_client,
            ebdding_client=request.app.embedding_model,
            generation_client=request.app.generation_model,
            template_parser = request.app.template_parser,
        )


    answer, chat_history, messages = nlp_controller.answer_rag_question(
            project=project,
            query=search_request.text,
            limit=search_request.limit
        )   

    if not answer:
        return JSONResponse(
                status_code=status.HTTP_400_BAD_REQUEST
            )

    return JSONResponse(
                    content={"answer": answer,
                             "chat_history": chat_history,
                             "messages": messages
                            }
                )



