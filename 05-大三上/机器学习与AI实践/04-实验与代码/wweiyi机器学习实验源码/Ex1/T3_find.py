import os
import numpy as np
from sklearn.neighbors import KNeighborsClassifier

# -----------------------------
# 读取单个文件为向量
# -----------------------------
def trans_data_vector(filename):
    vec = np.zeros(1024)
    with open(filename, 'r') as f:
        for i in range(32):
            line = f.readline().strip()
            for j in range(32):
                vec[i*32 + j] = int(line[j])
    return vec

# -----------------------------
# 读取整个目录数据
# 返回数据矩阵, 标签矩阵, 文件名列表
# -----------------------------
def read_data(folder_path):
    files = sorted([f for f in os.listdir(folder_path) if f.endswith('.txt')])
    data_matrix = np.zeros((len(files), 1024))
    label_matrix = np.zeros(len(files), dtype=int)
    for idx, file in enumerate(files):
        file_path = os.path.join(folder_path, file)
        data_matrix[idx, :] = trans_data_vector(file_path)
        label_matrix[idx] = int(file.split('_')[0])
    return data_matrix, label_matrix, files

# -----------------------------
# 手写 KNN 分类函数
# -----------------------------
def classify0(x, X_train, y_train, k):
    diff = x - X_train
    dis = np.sqrt(np.sum(diff**2, axis=1))
    idx = np.argsort(dis)[:k]
    votes = {}
    for i in idx:
        label = y_train[i]
        votes[label] = votes.get(label, 0) + 1
    sorted_votes = sorted(votes.items(), key=lambda item: item[1], reverse=True)
    return sorted_votes[0][0]

# -----------------------------
# 主函数：比较手写 KNN 和 sklearn KNN
# -----------------------------
def compare_knn(trainfolder, testfolder, k=3):
    # 读取训练集和测试集
    X_train, y_train, _ = read_data(trainfolder)
    X_test, y_test, file_names = read_data(testfolder)

    # 手写 KNN 预测
    handwritten_preds = [classify0(X, X_train, y_train, k) for X in X_test]

    # sklearn KNN 预测，禁用多线程，避免 WinError 2
    knn = KNeighborsClassifier(n_neighbors=k, n_jobs=1)
    knn.fit(X_train, y_train)
    sklearn_preds = knn.predict(X_test)

    # 找出手写正确而 sklearn 错误的样本
    special_cases = []
    for i, (h_pred, s_pred, y_true) in enumerate(zip(handwritten_preds, sklearn_preds, y_test)):
        if h_pred == y_true and s_pred != y_true:
            special_cases.append((file_names[i], y_true, h_pred, s_pred))

    print(f"手写正确而 sklearn 错误的样本数: {len(special_cases)}")
    for fname, true, h, s in special_cases:
        print(f"文件: {fname}, 实际: {true}, 手写预测: {h}, sklearn预测: {s}")

if __name__ == "__main__":
    compare_knn(r"trainingDigits", r"testDigits", k=3)
