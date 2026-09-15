from pydantic import BaseModel, Field, field_validator, ValidationError
from typing import Optional
from bson.objectid import ObjectId


class Project(BaseModel):
    id: Optional[ObjectId] = Field(default=None, alias="_id")
    project_id: str = Field(..., description="Unique identifier for the project", min_length=1)


    @field_validator("project_id")
    def validate_project_id(cls, value):
        if not value.isalnum():
            raise ValidationError("Project ID can only contain alphanumeric characters.")
        return value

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
                "key": [("project_id", 1)], # 1 for ascending order -1 for descending order
                "name": "project_id_index_1",
                "unique": True
            }
        ]





