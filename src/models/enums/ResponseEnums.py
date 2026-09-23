from enum import Enum

class ResponseStatus(Enum):

    FILE_SIZE_EXCEEDED = "File size exceeds the maximum limit"
    FILE_TYPE_NOT_ALLOWED = "File type is not allowed"
    FILE_VALID = "File is valid"
    FILE_UPLOADED_SUCCESSFULLY = "File uploaded successfully"
    FILE_UPLOADED_FAILED = "File upload failed"
    FILE_PROCESSED_FAILED = "File processing failed"
    FILE_PROCESSED_SUCCESSFULLY = "File processed successfully"
    FILE_NOT_FOUND = "File not found"
    