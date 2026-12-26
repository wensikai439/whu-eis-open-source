import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import accuracy_score
from sklearn.preprocessing import MinMaxScaler

def read_data(filename):
    numbers = []
    labels = []
    labels_map = {'didntLike':1,"smallDoses":2,"largeDoses":3}

    with open(filename,'r') as f:
        for line in f.readlines():
            line_data = line.strip().split('\t')
            if not line_data:
                continue
            number_data = list(map(float,line_data[:3]))
            label_data = line_data[3]
            label_trans_data = labels_map[label_data]
            numbers.append(number_data)
            labels.append(label_trans_data)
    return np.array(numbers,dtype=float), np.array(labels,dtype=int)

if __name__ == '__main__':
    X,y = read_data('datingTestSet.txt')

    scaler = MinMaxScaler()
    X_norm = scaler.fit_transform(X)

    X_train, X_test, y_train, y_test = train_test_split(X_norm, y, test_size=0.1, random_state=25)
    k = 3
    knn = KNeighborsClassifier(n_neighbors=k)
    knn.fit(X_train, y_train)
    y_pred = knn.predict(X_test)
    acc_knn = accuracy_score(y_test, y_pred)
    print(f"K = {k}  的测试准确率为 : {acc_knn:.2%}")
    print("预测结果对比:")
    for i in range(y_test.shape[0]):
        print(f"样本{i+1}:预测={y_pred[i]},实际={y_test[i]}")

