import os
import subprocess
from google.genai import types

def run_python_file(working_directory, file_path, args=[]):
    abs_working_dir = os.path.abspath(working_directory)
    abs_file_path = os.path.abspath(os.path.join(working_directory, file_path))
    if not abs_file_path.startswith(abs_working_dir):
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    if not os.path.exists(abs_file_path): 
        return f'Error: File "{file_path}" not found.'
    if file_path[-3:] != '.py':
        return f'Error: "{file_path}" is not a Python file.'
    
    cmd = ["python", abs_file_path] + args
    try:
        completed = subprocess.run(
            cmd,
            cwd=working_directory,    # set working directory
            timeout=30,               # 30 sec timeout
            capture_output=True,      # capture stdout & stderr
            text=True                 # return strings instead of bytes
        )

        stdout = completed.stdout.strip()
        stderr = completed.stderr.strip()

        if not stdout and not stderr:
            return "No output produced."
        
        output_parts = []
        if stdout:
            output_parts.append(f"STDOUT:\n{stdout}")
        if stderr:
            output_parts.append(f"STDERR:\n{stderr}")

        if completed.returncode != 0:
            output_parts.append(f"Process exited with code {completed.returncode}")

        return "\n\n".join(output_parts)
    
    except subprocess.TimeoutExpired:
        return "Error: executing Python file: Execution timed out (30 seconds)"
    except Exception as e:
        return f"Error: executing Python file: {e}"
    
schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Runs a Python file in the specified working directory using subprocess, executing it with optional arguments. Ensures the file is within the working directory, exists, and is a .py file. Captures stdout and stderr, with a 30-second timeout.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "working_directory": types.Schema(
                type=types.Type.STRING,
                description="The absolute path to the working directory where the file is located and from which the subprocess will run.",
            ),
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The relative path to the Python file within the working directory.",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                items=types.Schema(type=types.Type.STRING),
                description="Optional list of string arguments to pass to the Python file.",
            ),
        },
        required=["working_directory", "file_path"],
    ),
)