import os


def print_tree(root_dir, output_file, prefix=""):
    excluded_dirs = {
        "venv",
        ".venv",
        "__pycache__",
        ".git",
        ".idea",
        ".pytest_cache",
    }

    entries = sorted([entry for entry in os.listdir(root_dir) if entry not in excluded_dirs])

    for index, entry in enumerate(entries):
        path = os.path.join(root_dir, entry)
        is_last = index == len(entries) - 1

        line = prefix + ("└── " if is_last else "├── ") + entry
        output_file.write(line + "\n")

        if os.path.isdir(path):
            extension = "    " if is_last else "│   "
            print_tree(path, output_file, prefix + extension)


if __name__ == "__main__":
    root_dir = "."
    output_path = "project_structure.txt"

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(os.path.basename(os.path.abspath(root_dir)) + "\n")
        print_tree(root_dir, f)

    print(f"Đã lưu cấu trúc project vào: {output_path}")
