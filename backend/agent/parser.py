import re
from dataclasses import dataclass
from typing import List


@dataclass
class TracebackInfo:
    error_type: str        # e.g. KeyError
    error_message: str     # e.g. 'age'
    files: List[str]       # e.g. ["utils.py", "main.py"]
    functions: List[str]   # e.g. ["process_data", "main"]
    last_file: str         # file where crash happened
    last_function: str     # function where crash happened
    last_line: int         # line number where crash happened


def parse_traceback(traceback: str) -> TracebackInfo:
    # Extract all file references
    file_pattern = r'File "([^"]+\.py)", line (\d+), in (.+)'
    matches = re.findall(file_pattern, traceback)

    files = []
    functions = []
    last_file = ""
    last_function = ""
    last_line = 0

    for file_path, line_no, func_name in matches:
        # Only keep relative file names, skip stdlib/site-packages
        if "site-packages" in file_path or "lib/python" in file_path:
            continue
        file_name = file_path.split("/")[-1]
        files.append(file_name)
        functions.append(func_name)
        last_file = file_name
        last_function = func_name
        last_line = int(line_no)

    # Extract error type and message — last line of traceback
    error_pattern = r'(\w+(?:\.\w+)*Error|\w+(?:\.\w+)*Exception|[\w]+Error): (.+)'
    error_match = re.search(error_pattern, traceback)

    error_type = error_match.group(1) if error_match else "UnknownError"
    error_message = error_match.group(2).strip() if error_match else ""

    return TracebackInfo(
        error_type=error_type,
        error_message=error_message,
        files=list(dict.fromkeys(files)),        # deduplicated, order preserved
        functions=list(dict.fromkeys(functions)), # deduplicated, order preserved
        last_file=last_file,
        last_function=last_function,
        last_line=last_line
    )


if __name__ == "__main__":
    sample = """
Traceback (most recent call last):
  File "main.py", line 23, in <module>
    result = process_data(df)
  File "utils.py", line 45, in process_data
    return df.groupby(column).mean()
  File "/usr/lib/python3.9/site-packages/pandas/core/frame.py", line 8252, in groupby
    return DataFrameGroupBy(...)
KeyError: 'age'
"""
    info = parse_traceback(sample)
    print(f"Error type: {info.error_type}")
    print(f"Error message: {info.error_message}")
    print(f"Files: {info.files}")
    print(f"Functions: {info.functions}")
    print(f"Last file: {info.last_file}")
    print(f"Last function: {info.last_function}")
    print(f"Last line: {info.last_line}")