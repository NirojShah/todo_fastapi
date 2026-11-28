from typing import Annotated
from pydantic import BeforeValidator

# Automatically converts MongoDB's ObjectId into a string for JSON responses
PyObjectId = Annotated[str, BeforeValidator(str)]
