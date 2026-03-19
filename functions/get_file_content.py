import os

from google.genai import types

from config import MAX_FILE_CONTENT_LENGTH


def get_file_content(working_directory, file_path):
    working_dir_abs = os.path.abspath(working_directory)
    abs_file_path = os.path.normpath(os.path.join(working_dir_abs, file_path))
    try:
        if os.path.commonpath([working_dir_abs, abs_file_path]) != working_dir_abs:
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
        if not os.path.exists(abs_file_path):
            return f'Error: File "{file_path}" does not exist'
        else:
            with open(abs_file_path, "r") as f:
                content = f.read(MAX_FILE_CONTENT_LENGTH)
                # After reading the first MAX_CHARS...
                if f.read(1):
                    content += f'[...File "{file_path}" truncated at {MAX_FILE_CONTENT_LENGTH} characters]'
            return content
    except Exception as e:
        return f"Error: {e}"


schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Returns the content of a file, truncated if it exceeds the maximum allowed length",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file to read, relative to the working directory",
            ),
        },
    ),
)
