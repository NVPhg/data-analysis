"""
=====================================================================
 CONFIG - KHI CÓ BỘ DỮ LIỆU MỚI, CHỈ CẦN SỬA FILE NÀY LÀ ĐỦ
=====================================================================
Mọi file 01_... đến 10_... đều đọc cấu hình ở đây.
Để None  => code tự động đoán (auto-detect) cột phù hợp.
"""

# 1) Đường dẫn file dữ liệu (.csv / .xlsx / .xls / .json / .txt)
DATA_PATH = "data/students.csv"

# Nếu file CSV dùng dấu ; hoặc tab thì đặt SEP = ";" hoặc "\t". None = tự đoán.
SEP = None
# Excel: tên sheet hoặc số thứ tự sheet (0 = sheet đầu tiên)
SHEET_NAME = 0

# 2) Cột mục tiêu (target)
#    - TARGET_CLASS: cột nhãn cho Logistic Regression (phân lớp), vd "passed", "churn", "Survived"
#    - TARGET_REG  : cột số cần dự báo cho Linear Regression, vd "final_score", "price"
TARGET_CLASS = "passed"
TARGET_REG = "final_score"

# 3) Các cột cần BỎ khi train model (ID, tên, cột gây "rò rỉ" đáp án...)
#    Cột ID / text gần như duy nhất mỗi dòng sẽ tự bị loại, nhưng ghi rõ vẫn an toàn hơn.
DROP_COLS = ["student_id", "first_name", "last_name", "enroll_date"]
#    Cột bỏ thêm RIÊNG cho từng bài (tránh leakage: passed được tính từ final_score)
CLASS_DROP = ["final_score"]   # khi dự đoán passed thì không được dùng final_score
REG_DROP = ["passed"]          # khi dự báo final_score thì không được dùng passed

# 4) Cột dùng cho các ví dụ (None = tự chọn)
CONCAT_COLS = ["last_name", "first_name"]   # ghép 2 cột chữ thành cột mới
CATEGORY_COL = "major"                      # cột phân loại cho bar/pie/groupby
NUMERIC_COL = "final_score"                 # cột số chính cho histogram/bin/filter

# 5) Tham số chung
TEST_SIZE = 0.2          # 20% dữ liệu làm tập kiểm tra
RANDOM_STATE = 42
N_BINS = 4               # số nhóm khi chia bin
OUTPUT_DIR = "outputs"   # nơi lưu ảnh biểu đồ
SHOW_PLOTS = True        # True: hiện cửa sổ biểu đồ; False: chỉ lưu ảnh
