import os
from config import MAX_CHARS
from google.genai import types

def get_file_content(working_directory, file_path):
    abs_working_dir = os.path.abspath(working_directory)
    target_path = os.path.abspath(os.path.join(working_directory, file_path))

    if not target_path.startswith(abs_working_dir):
        return f'Error: Cannot list "{file_path}" as it is outside the permitted working directory'
    if not os.path.isfile(target_path):
        return f'Error: File not found or is not a regular file: "{file_path}"'
    try:
        with open(target_path, "r") as f:
            file_content_string = f.read(MAX_CHARS)
           
            if os.path.getsize(target_path) > MAX_CHARS:
                file_content_string += (f'[...File "{file_path}" truncated at 10000 characters]')
        return file_content_string

    except Exception as e:
        return f"Error access contents of files: {e}"
    
schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Retrieves the content of a file in the specified working directory. Ensures the file is within the working directory and is a regular file. Reads up to 10000 characters and appends a truncation note if the file is larger.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "working_directory": types.Schema(
                type=types.Type.STRING,
                description="The absolute path to the working directory where the file is located.",
            ),
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The relative path to the file within the working directory.",
            ),
        },
        required=["working_directory", "file_path"],
    ),
)