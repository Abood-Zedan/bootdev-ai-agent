import os
from google.genai import types

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path relative to the working directory",
            ),
        },
    ),
)

def get_files_info(working_directory: str, directory: str = ".") -> str:
    try:
        working_dir_abs = os.path.abspath(working_directory)

        target_dir = os.path.normpath(
            os.path.join(working_dir_abs, directory)
        )

        valid_target_dir = (
            os.path.commonpath([working_dir_abs, target_dir]) == working_dir_abs
        )

        if not valid_target_dir:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

        if not os.path.isdir(target_dir):
            return f'Error: "{directory}" is not a directory'

        items = os.listdir(target_dir)

        result_lines = []

        for item in items:
            item_path = os.path.join(target_dir, item)

            try:
                file_size = os.path.getsize(item_path)
                is_dir = os.path.isdir(item_path)

                result_lines.append(
                    f"- {item}: file_size={file_size} bytes, is_dir={is_dir}"
                )

            except Exception as e:
                return f"Error: {str(e)}"

        return f"Result for '{directory}' directory:\n" + "\n".join(result_lines)

    except Exception as e:
        return f"Error: {str(e)}"
