"""Copy tracked public files and render the GitHub Pages directory index."""

import os
import shutil
import subprocess
import sys
from html import escape
from pathlib import Path
from urllib.parse import quote


def render_directory(directory, root):
    entries = sorted(directory.iterdir(), key=lambda path: (path.is_file(), path.name.casefold()))
    items = []
    for path in entries:
        name = escape(path.name)
        if path.is_dir():
            children = render_directory(path, root)
            items.append(f"<li><details open><summary>{name}/</summary>{children}</details></li>")
        else:
            href = quote(path.relative_to(root).as_posix())
            items.append(f'<li><a href="./{href}">{name}</a></li>')
    return "<ul>\n" + "\n".join(items) + "\n</ul>"


def main():
    output = Path(sys.argv[1])
    output.mkdir(parents=True)
    tracked = subprocess.check_output(["git", "ls-files", "-z"])
    for entry in filter(None, tracked.split(b"\0")):
        path = Path(os.fsdecode(entry))
        if any(part.startswith(".") for part in path.parts):
            continue
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"Expected a regular file: {path}")
        target = output / path
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)

    index = output / "index.html"
    template = index.read_text(encoding="utf-8")
    marker = "<!-- FILE_TREE -->"
    if template.count(marker) != 1:
        raise ValueError("Expected one file tree marker in index.html")
    index.write_text(template.replace(marker, render_directory(output, output)), encoding="utf-8")


if __name__ == "__main__":
    main()
