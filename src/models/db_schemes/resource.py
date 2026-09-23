from pydantic import BaseModel, Field, field_validator, ValidationError
from typing import Optional
from bson.objectid import ObjectId
from datetime import datetime

class Resource(BaseModel):
    id: Optional[ObjectId] = Field(default=None, alias="_id")
    resource_project_id: ObjectId = Field(..., description="ID of the project to which the resource belongs")
    resource_name: str = Field(..., description="Name of the resource", min_length=1)
    resource_type: str = Field(..., description="Type of the resource", min_length=1)
    resource_pushed_at: datetime = Field(default_factory=datetime.utcnow, description="Timestamp when the resource was created")
    resource_config: dict = Field(default={}, description="Dictionary containing resource config")
    resource_size: int = Field(ge=0, description="Size of the resource in bytes")
    

    # @field_validator("resource_id")
    # def validate_resource_id(cls, value):
    #     if not value.isalnum():
    #         raise ValidationError("Resource ID can only contain alphanumeric characters.")
    #     return value

    class Config:
        arbitrary_types_allowed = True
        populate_by_name = True
        json_encoders = {
            ObjectId: str,
            datetime: lambda dt: dt.utcnow().isoformat()  # Convert datetime to ISO format string
        }

    @classmethod
    def get_indexes(cls):
        return [
            {
                "key": [("resource_project_id", 1)], # 1 for ascending order -1 for descending order
                "name": "resource_project_id_index_1",
                "unique": False
            },
            {
                "key": [("resource_project_id", 1), ("resource_name", 1)], # 1 for ascending order -1 for descending order
                "name": "resource_project_id_resource_name_index_1",
                "unique": True
            }
        ]