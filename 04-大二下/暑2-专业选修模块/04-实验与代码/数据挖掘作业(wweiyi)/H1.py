from sklearn.datasets import load_iris
import pandas as pd



# 1. 加载数据集
iris = load_iris()
df = pd.DataFrame(data=iris.data, columns=iris.feature_names)
df['target'] = iris.target
df['target_name'] = df['target'].apply(lambda x: iris.target_names[x])

# 2. 查看数据前5行
print("数据前五行：")
print(df.head())

# 3. 查看数据的维度
print("\n数据维度（行数，列数）：")
print(df.shape)

# 4. 查看每列的数据类型
print("\n每列的数据类型：")
print(df.dtypes)

# 5. 统计描述（均值、方差、最小最大等）
print("\n数据描述统计：")
print(df.describe())

# 6. 查看每类鸢尾花的样本数
print("\n每类鸢尾花的样本数量：")
print(df['target_name'].value_counts())

# 7. 按种类分组统计每类花的平均特征值
print("\n每类鸢尾花平均特征值：")
print(df.groupby('target_name').mean())

# 8. 筛选萼片长度大于5.0的样本
print("\n萼片长度大于5.0cm的样本：")
print(df[df['sepal length (cm)'] > 5.0])





import matplotlib.pyplot as plt
import seaborn as sns

# 设置字体为SimHei（黑体）
plt.rcParams['font.sans-serif'] = ['SimHei']
# 解决坐标轴负号显示问题
plt.rcParams['axes.unicode_minus'] = False


# 1. 每类鸢尾花的样本数量柱状图
plt.figure(figsize=(6, 4))
sns.countplot(x='target_name', data=df)
plt.title("每类鸢尾花样本数量")
plt.xlabel("鸢尾花种类")
plt.ylabel("数量")
plt.show()


# 2. 花瓣长度的直方图
plt.figure(figsize=(6, 4))
sns.histplot(df['petal length (cm)'], kde=True, bins=20)
plt.title("花瓣长度分布")
plt.xlabel("花瓣长度 (cm)")
plt.ylabel("样本数量")
plt.show()


# 3. 箱线图：比较每类花的萼片宽度分布
plt.figure(figsize=(6, 4))
sns.boxplot(x='target_name', y='sepal width (cm)', data=df)
plt.title("不同类别的萼片宽度比较")
plt.show()


# 4. 散点图：萼片长度 vs 萼片宽度，按类别着色
plt.figure(figsize=(6, 4))
sns.scatterplot(x='sepal length (cm)', y='sepal width (cm)', hue='target_name', data=df)
plt.title("萼片长度与宽度散点图")
plt.show()


# 5. 特征两两组合的散点图矩阵（Pairplot）
sns.pairplot(df, hue='target_name')
plt.suptitle("鸢尾花特征两两关系图", y=1.02)
plt.show()


# 6. 特征相关性热力图
plt.figure(figsize=(8, 6))  # 放大图像尺寸，避免标签被压缩
corr = df.iloc[:, :4].corr()

sns.heatmap(corr, annot=True, cmap='coolwarm')

plt.title("特征相关性热力图")

# 旋转x轴和y轴的标签
plt.xticks(rotation=45, ha='right')  # 向右倾斜45度
plt.yticks(rotation=0)               # y轴标签不旋转

plt.tight_layout()  # 自动调整边距，防止重叠或标签溢出
plt.show()

# ----- 机器学习部分 -----
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, label_binarize
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, roc_curve, auc

# 1. 加载数据集
iris = load_iris()
df = pd.DataFrame(data=iris.data, columns=iris.feature_names)
df['target'] = iris.target

# 2. 准备特征和标签
X = df.iloc[:, :-1].values
y = df['target'].values

# 3. 划分训练测试集
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.9, random_state=42)

# 4. 特征标准化
scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_test = scaler.transform(X_test)

# 5. 定义模型
models = {
    "Logistic Regression": LogisticRegression(random_state=42),
    "SVM": SVC(random_state=42, probability=True),  # 需要probability=True才能predict_proba
    "Decision Tree": DecisionTreeClassifier(random_state=42),
    "Random Forest": RandomForestClassifier(random_state=42),
    "KNN": KNeighborsClassifier()
}

# 6. 存储结果
accuracies = []
model_names = []

# 7. 训练、预测、保存混淆矩阵
for name, model in models.items():
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    model_names.append(name)
    accuracies.append(acc)
    print(f"\n{name} accuracy: {acc:.4f}")
    print(classification_report(y_test, y_pred, target_names=iris.target_names))

    cm = confusion_matrix(y_test, y_pred)
    plt.figure(figsize=(6, 5))
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues',
                xticklabels=iris.target_names,
                yticklabels=iris.target_names)
    plt.title(f"{name} Confusion Matrix")
    plt.xlabel("Predicted Label")
    plt.ylabel("True Label")
    plt.tight_layout()
    plt.savefig(f"{name.replace(' ', '_')}_confusion_matrix.png", dpi=300)
    plt.close()

# 8. 绘制准确率柱状图（改用palette色板列表避免warning）
plt.figure(figsize=(8, 5))
colors = sns.color_palette("viridis", len(model_names))
sns.barplot(x=model_names, y=accuracies, palette=colors)
plt.ylim(0, 1)
plt.title("各模型准确率比较")
plt.ylabel("准确率")
plt.xlabel("模型")
plt.xticks(rotation=30)
plt.tight_layout()
plt.savefig("model_accuracies.png", dpi=300)
plt.show()

# 9. 多分类ROC曲线（One-vs-Rest）
y_test_binarized = label_binarize(y_test, classes=np.arange(len(iris.target_names)))
n_classes = y_test_binarized.shape[1]

plt.figure(figsize=(10, 8))
for name, model in models.items():
    # 训练保证predict_proba可用
    model.fit(X_train, y_train)
    if hasattr(model, "predict_proba"):
        y_score = model.predict_proba(X_test)
    else:
        y_score = model.decision_function(X_test)

    fpr = dict()
    tpr = dict()
    roc_auc = dict()
    for i in range(n_classes):
        fpr[i], tpr[i], _ = roc_curve(y_test_binarized[:, i], y_score[:, i])
        roc_auc[i] = auc(fpr[i], tpr[i])

    all_fpr = np.unique(np.concatenate([fpr[i] for i in range(n_classes)]))
    mean_tpr = np.zeros_like(all_fpr)
    for i in range(n_classes):
        mean_tpr += np.interp(all_fpr, fpr[i], tpr[i])
    mean_tpr /= n_classes
    macro_auc = auc(all_fpr, mean_tpr)

    plt.plot(all_fpr, mean_tpr,
             label=f'{name} (AUC = {macro_auc:.2f})')

plt.plot([0, 1], [0, 1], 'k--', lw=1)
plt.xlim([0.0, 1.0])
plt.ylim([0.0, 1.05])
plt.xlabel('假阳性率 (FPR)')
plt.ylabel('真正率 (TPR)')
plt.title('各模型多分类ROC曲线 (One-vs-Rest)')
plt.legend(loc="lower right")
plt.grid(True)
plt.tight_layout()
plt.savefig("models_roc_curve.png", dpi=300)
plt.show()

# 10. 特征重要性（决策树和随机森林）
for name, model in models.items():
    if name in ["Decision Tree", "Random Forest"]:
        model.fit(X_train, y_train)
        importances = model.feature_importances_
        plt.figure(figsize=(7, 4))
        colors = sns.color_palette("magma", len(iris.feature_names))
        sns.barplot(x=importances, y=iris.feature_names, palette=colors)
        plt.title(f"{name} 特征重要性")
        plt.xlabel("重要性")
        plt.ylabel("特征")
        plt.tight_layout()
        plt.savefig(f"{name.replace(' ', '_')}_feature_importance.png", dpi=300)
        plt.show()







