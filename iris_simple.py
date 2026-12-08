# Bản RÚT GỌN của iris_eda.py: viết theo kiểu bài làm khi đi thi (closed book).
# Không có SOURCE, HERE, OUT_DIR, save(): biểu đồ chỉ cần plt.show().
# Chạy: python iris_simple.py, hoặc chạy từng ô # %% trong VS Code / copy vào Jupyter.

# %% Import
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.datasets import load_iris

# %% Q1a. Load dữ liệu
iris = load_iris()
features = ["sepal_length", "sepal_width", "petal_length", "petal_width"]   # đặt tên ngắn cho dễ gõ
df = pd.DataFrame(iris.data, columns=features)
df["target"] = iris.target

print("Number of records :", df.shape[0])        # 150
print("Number of features:", len(features))      # 4
print(df.tail())                                 # 5 dòng cuối
print("Feature names:", iris.feature_names)
print("Target names :", iris.target_names)       # setosa, versicolor, virginica

# %% Q1b. Tóm tắt: min/max, missing, kiểu dữ liệu
print(df[features].agg(["min", "max"]).T)
print(df.isnull().sum())                         # toàn 0 -> không có missing
df.info()                                        # 4 cột float64 + target int
print(df.describe().round(2))

# %% Q2a. Xử lý missing
print("Total missing:", df.isnull().sum().sum())   # 0
# Iris không có missing. Nếu có thì: cột số điền mean (hoặc median nếu có ngoại lai)
df[features] = df[features].fillna(df[features].mean())

# %% Q2b. Hàm tự viết + apply()
def map_species(label):
    if label == 0:
        return "Setosa"
    elif label == 1:
        return "Versicolor"
    elif label == 2:
        return "Virginica"
    return "Unknown"

df["Species_Name"] = df["target"].apply(map_species)

# Cách khác (số): 0 -> 1, 1 -> 2, 2 -> 3
def shift_label(label):
    return label + 1

df["target_1_to_3"] = df["target"].apply(shift_label)
print(df[["target", "target_1_to_3", "Species_Name"]].drop_duplicates())

# %% Q3a. Phân bố lớp
print(df["Species_Name"].value_counts())
print(df["Species_Name"].value_counts(normalize=True) * 100)
# Nhận xét: mỗi loài 50 mẫu (33.3%) -> dữ liệu CÂN BẰNG, không cần oversampling.

# %% Q3b. Chia bin petal_length theo phân vị + bar chart + mean/median/mode
df["PetalLength_Bin"] = pd.qcut(df["petal_length"], q=4, labels=["Low", "Medium", "High", "Very High"])
bin_counts = df["PetalLength_Bin"].value_counts().sort_index()
print(bin_counts)

bin_counts.plot(kind="bar", title="Petal length bins")
plt.ylabel("Count")
plt.show()

print("Mean  :", df["petal_length"].mean())
print("Median:", df["petal_length"].median())
print("Mode  :", df["petal_length"].mode().tolist())
# Nhận xét: mean < median, mode nhỏ -> phân phối lệch, có 2 cụm
# (Setosa cánh hoa ngắn 1-2 cm, 2 loài còn lại dài 3-7 cm).

# %% Q4a. Ma trận tương quan + heatmap
corr = df[features + ["target"]].corr()
print(corr.round(2))

sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm")
plt.title("Correlation heatmap")
plt.show()
# Nhận xét: petal_length và petal_width tương quan rất mạnh (r ~ 0.96).
# sepal_width tương quan yếu và âm với các biến còn lại.

# %% Q4b. groupby: trung bình theo loài
print(df.groupby("Species_Name")[features].mean().round(2))
# Nhận xét: kích thước tăng dần Setosa < Versicolor < Virginica (trừ sepal_width: Setosa lớn nhất).

# %% Q5a. Phân bố loài (bar + pie) + KDE từng đặc trưng theo loài
sns.countplot(data=df, x="Species_Name")
plt.title("Count of each species")
plt.show()

df["Species_Name"].value_counts().plot(kind="pie", autopct="%1.1f%%")
plt.ylabel("")
plt.show()

for c in features:
    sns.kdeplot(data=df, x=c, hue="Species_Name", fill=True)
    plt.title(f"KDE of {c} by species")
    plt.show()
# Nhận xét: petal tách Setosa hẳn ra; Versicolor và Virginica chồng lấn một phần.

# %% Q5b. Sepal width theo loài (seaborn, hue)
sns.boxplot(data=df, x="Species_Name", y="sepal_width", hue="Species_Name")
plt.title("Sepal width by species")
plt.show()

sns.histplot(data=df, x="sepal_width", hue="Species_Name", kde=True)
plt.show()

print(df.groupby("Species_Name")["sepal_width"].describe().round(2))
# Nhận xét: Setosa có sepal_width lớn nhất, Versicolor nhỏ nhất. 3 loài chồng lấn nhiều
# -> chỉ dùng sepal_width thì không tách được loài; petal tốt hơn.
