from .BaseController import BaseController
from models.db_schemes import Project, DataChunk
from typing import List
from stores.llm.LLMEnum import DocumentTypeEnums



class NLPController(BaseController):

    def __init__(self, vectordb_client, ebdding_client,
                  generation_client, template_parser = None):
        super().__init__()

        self.vectordb_client = vectordb_client
        self.ebdding_client = ebdding_client
        self.generation_client = generation_client
        self.template_parser = template_parser

    def create_collection_name(self, project_id: str):
        return f"collection_{project_id}".strip()

    def reset_vectordb_collection(self, project: Project):
        collection_name = self.create_collection_name(project_id=project.project_id)
        return self.vectordb_client.delete_collction(collection_name=collection_name)

    def get_vector_db_collection_info(self, project: Project):
        collection_name = self.create_collection_name(project_id=project.project_id)
        collection_info = self.vectordb_client.get_collection_info(collection_name=collection_name)
        
        return collection_info

    def index_into_vector_db(self, project: Project, chunks: List[DataChunk],
                             chunk_ids: List[int] = None,
                             do_reset: bool = False):
        # get collection name
        collection_name = self.create_collection_name(project_id=project.project_id)

        texts = [c.chunk_text for c in chunks]
        metadata = [c.chunk_metadata for c in chunks]
        vectors = [
            self.ebdding_client.generate_embedding(text=text, 
                                                   document_type = DocumentTypeEnums.DOCUMENT.value)
                                                     for text in texts
        ]

        # step3 create collection if not exist
        _ = self.vectordb_client.create_collection(
            collection_name=collection_name,
            do_reset=do_reset,
            embedding_size = self.ebdding_client.embedding_size
        )

        # step4 insert into vector db
        _ = self.vectordb_client.insert_many(
            collection_name=collection_name,
            texts = texts,
            metadata= metadata,
            vectors = vectors,
            record_ids = chunk_ids
        )

        return True

    def search_vector_db_collection(self, project: Project, text: str, limit: int=3):

        # step 1 get collection name
        collection_name = self.create_collection_name(project_id=project.project_id)

        # step 2 get text embeding vector
        query_vector = self.ebdding_client.generate_embedding(text=text, 
                                                              document_type = DocumentTypeEnums.QUERY.value)

        if not query_vector or len(query_vector) == 0:
            return False

        # step 3 do semantic search
        search_results = self.vectordb_client.search_by_vector(
            collection_name=collection_name,
            vector=query_vector,
            limit=limit
        )
        return search_results


    def answer_rag_question(self, project: Project, query:str, limit: int=3):

        # step 1 retrive related documents from vector db
        search_results = self.search_vector_db_collection(
            project=project,
            text=query,
            limit=limit
        )

        if not search_results or len(search_results) == 0:
            return None

        

        # step 2 get construction template for LLM prompt

        system_template = self.template_parser.get(group="rag", key="system_prompt", vars={})

        chat_history = self.generation_client.construct_prompt(prompt=system_template, role="system")

        formatted_context = "\n\n".join([
            self.template_parser.get(group="rag", key="document_template", 
                                                    vars={"doc_content": r.text,
                                                        "doc_number": idx +1})
                            for idx, r in enumerate(search_results)
                            ])
        
        footer_prompt = self.template_parser.get(group="rag", key="footer_template", vars={"query": query})

        print("footer_prompt is", footer_prompt)

        user_content = f"{formatted_context}\n\n{footer_prompt}"

        messages = [
            {"role": "system", "content": system_template},
            {"role": "user", "content": user_content},
        ]

        answer = self.generation_client.generate_text(
            prompt=messages,
            # chat_history=chat_history
        )

        return answer, chat_history, messages
