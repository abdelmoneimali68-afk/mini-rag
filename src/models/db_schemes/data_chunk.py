from pydantic import Field, BaseModel
from typing import Optional
from bson.objectid import ObjectId


class DataChunk(BaseModel):
    id: Optional[ObjectId] = Field(default=None, alias="_id")
    chunk_text : str = Field(..., description="Text content of the data chunk", min_length=1)
    chunk_order : int = Field(..., description="Order of the data chunk in the sequence", ge=0)
    chunk_metadata : Optional[dict] #= Field(None, description="Optional metadata associated with the data chunk")
    chunk_project_id: ObjectId
    resource_id: ObjectId = Field(default=None, description="ID of the file associated with the resource, if applicable")

    
    class Config:
        arbitrary_types_allowed = True
        populate_by_name = True
        json_encoders = {
            ObjectId: str
        }

    @classmethod
    def get_indexes(cls):
        return [
            {
                "key": [("chunk_project_id", 1)], # 1 for ascending order -1 for descending order
                "name": "chunk_project_id_index_1",
                "unique": False
            }
        ]

class RetrivedDocument(BaseModel):
    score: float = Field(..., description="ID of the document")
    text: str = Field(..., description="Text content of the document")
    metadata: Optional[dict] = Field(None, description="Optional metadata associated with the document")