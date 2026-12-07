"""
Sinh tự động 2 file từ các file db_1, db_2, 01 -> 10:
  - exam_notebook.ipynb : notebook Jupyter, mỗi khối '# %%' là 1 cell
  - iris_notebook.ipynb : notebook cho Part 2 (Iris), sinh từ iris_eda.py
  - exam_all_in_one.py  : 1 file .py DUY NHẤT, tự chứa (gộp config + utils + preprocess + db_1, db_2, 01..10)
Chạy lại sau khi sửa bất kỳ file nào:  python build_all_in_one.py
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = (sorted(f for f in os.listdir(HERE) if re.match(r"^db_\d_.*\.py$", f))
           + sorted(f for f in os.listdir(HERE) if re.match(r"^(0[1-9]|10)_.*\.py$", f)))


def read(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return f.read()


def strip_local_imports(code):
    code = re.sub(r"^from (utils|preprocess) import \([^)]*\)\n", "", code, flags=re.M)
    code = re.sub(r"^from (utils|preprocess) import .*\n", "", code, flags=re.M)
    code = re.sub(r"^import config\n", "", code, flags=re.M)
    return code


def split_cells(code):
    """Tách theo '# %%'. Phần docstring đầu file thành markdown."""
    parts = re.split(r"^# %%.*$", code, flags=re.M)
    cells = []
    m = re.match(r'\s*"""(.*?)"""', parts[0], flags=re.S)
    if m:
        cells.append(("markdown", m.group(1).strip()))
    for p in parts[1:]:
        if p.strip():
            cells.append(("code", p.strip("\n")))
    return cells


# ---------------------------------------------------------------- NOTEBOOK
nb_cells = [("markdown", "# Đề cương thi Phân tích dữ liệu - Notebook tổng hợp\n"
                         "Sửa `config.py` (DATA_PATH, TARGET_CLASS, TARGET_REG...) rồi chạy lần lượt các cell.\n"
                         "Notebook phải nằm cùng thư mục với `config.py`, `utils.py`, `preprocess.py`."),
            ("code", "%matplotlib inline\nimport importlib, config\nimportlib.reload(config)")]
for s in SCRIPTS:
    for kind, src in split_cells(read(s)):
        if kind == "markdown":
            src = f"## {s}\n```\n{src}\n```"
        nb_cells.append((kind, src))


def to_cell(kind, src):
    lines = src.splitlines(keepends=True)
    c = {"cell_type": kind, "id": f"cell-{len(src)}-{abs(hash(src)) % 10**8}", "metadata": {}, "source": lines}
    if kind == "code":
        c.update({"execution_count": None, "outputs": []})
    return c


nb = {"cells": [to_cell(k, s) for k, s in nb_cells],
      "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                   "language_info": {"name": "python"}},
      "nbformat": 4, "nbformat_minor": 5}
with open(os.path.join(HERE, "exam_notebook.ipynb"), "w", encoding="utf-8") as f:
    json.dump(nb, f, ensure_ascii=False, indent=1)

# Notebook riêng cho Part 2 (Iris): iris_eda.py tự chứa nên tách cell trực tiếp
iris_cells = [("code", "%matplotlib inline")]
for kind, src in split_cells(read("iris_eda.py")):
    iris_cells.append((kind, f"# Iris EDA - Practice 01, Part 2\n```\n{src}\n```" if kind == "markdown" else src))
iris_nb = dict(nb, cells=[to_cell(k, s_) for k, s_ in iris_cells])
with open(os.path.join(HERE, "iris_notebook.ipynb"), "w", encoding="utf-8") as f:
    json.dump(iris_nb, f, ensure_ascii=False, indent=1)

# ---------------------------------------------------------------- ALL-IN-ONE .py
cfg = read("config.py")
cfg_body = re.sub(r'^\s*""".*?"""\s*', "", cfg, flags=re.S)
cfg_class = "class config:\n" + "\n".join(("    " + l) if l.strip() else "" for l in cfg_body.splitlines())

out = ['"""\nEXAM ALL-IN-ONE: file tự chứa, gộp từ config.py + utils.py + preprocess.py + db_1, db_2, 01..10.\n'
       'FILE NÀY ĐƯỢC SINH TỰ ĐỘNG bởi build_all_in_one.py - sửa ở các file gốc rồi build lại.\n'
       'Chỉ cần sửa phần "class config" ngay bên dưới rồi chạy:  python exam_all_in_one.py\n'
       'Trong VS Code / Spyder có thể chạy từng khối "# %%".\n"""',
       "# %% ======================= CONFIG (SỬA Ở ĐÂY) =======================",
       cfg_class,
       "\n# %% ======================= utils.py =======================",
       strip_local_imports(re.sub(r'^\s*""".*?"""\s*', "", read("utils.py"), flags=re.S)),
       "\n# %% ======================= preprocess.py =======================",
       strip_local_imports(re.sub(r'^\s*""".*?"""\s*', "", read("preprocess.py"), flags=re.S))]
for s in SCRIPTS:
    body = strip_local_imports(read(s))
    body = re.sub(r'^\s*"""(.*?)"""', lambda m: "# " + m.group(1).strip().replace("\n", "\n# "),
                  body, count=1, flags=re.S)
    out.append(f"\n\n# {'#' * 70}\n# {s}\n# {'#' * 70}\n" + body)
with open(os.path.join(HERE, "exam_all_in_one.py"), "w", encoding="utf-8") as f:
    f.write("\n".join(out))

print("Đã tạo exam_notebook.ipynb (%d cell), iris_notebook.ipynb (%d cell) và exam_all_in_one.py"
      % (len(nb_cells), len(iris_cells)))
