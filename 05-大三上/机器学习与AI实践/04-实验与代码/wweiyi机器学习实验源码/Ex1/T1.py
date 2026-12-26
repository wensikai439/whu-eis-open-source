import math
import operator

import numpy as np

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

def normalize(data):
    minVal = data.min()
    maxVal = data.max()
    ranges = maxVal - minVal
    data = (data - minVal) / ranges
    return data, ranges, minVal

def classify0(x,X_train,y_train,k):
    diff = x - X_train
    dis = np.sqrt(np.sum(diff**2,axis=1))
    idx = np.argsort(dis)[:k]
    votes = {}
    for i in idx:
        label = y_train[i]
        votes[label] = votes.get(label,0) + 1

    sorted_votes = sorted(votes.items(), key=operator.itemgetter(1), reverse=True)
    return sorted_votes[0][0]

def dating_test(filename,test_ratio = 0.1,k = 3):
    X,y = read_data(filename)
    X_norm , ranges , minVal = normalize(X)
    m = X_norm.shape[0]
    num_test = int(m*test_ratio)
    X_test = X_norm[:num_test]
    y_test = y[:num_test]
    X_train = X_norm[num_test:]
    y_train = y[num_test:]

    correct = 0
    for i in range(num_test):
        pred = classify0(X_test[i],X_train,y_train,k)
        print(f"样本{i+1}:预测 = {pred}，实际= {y_test[i]}")
        if pred==y_test[i]:
            correct += 1

    acc = correct / num_test
    print(f"测试样本数:{num_test}")
    print(f"正确分类数量:{correct}")
    print(f"准确率:{acc:.2%}")

    return acc

if __name__ == "__main__":
    dating_test("datingTestSet.txt",0.1,3)