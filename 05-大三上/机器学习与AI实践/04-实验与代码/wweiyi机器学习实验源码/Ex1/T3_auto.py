import os
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.neighbors import KNeighborsClassifier


def trans_data_vector(filename):
    goal_vector = np.zeros((1,1024))
    with open(filename,'r') as f:
        for i in range(32):
            line = f.readline()
            for j in range(32):
                goal_vector[0,i*32+j]=int(line[j])

    return goal_vector
def read_data(folder_path):
    files = [f for f in os.listdir(folder_path) if f.endswith(".txt")]
    num_samples = len(files)
    data_matrix = np.zeros((num_samples, 1024))
    label_matrix = np.zeros(num_samples,dtype=int)

    for idx,file in enumerate(files):
        file_path = os.path.join(folder_path, file)
        data_matrix[idx, :] = trans_data_vector(file_path)
        label= file.split("_")[0]
        label_matrix[idx]=int(label)

    return data_matrix, label_matrix


def digit_test(trainfile,testfile,k):
    X_train,y_train = read_data(trainfile)
    X_test,y_test = read_data(testfile)


    correct = 0
    count = len(y_test)

    knn = KNeighborsClassifier(n_neighbors=k)
    knn.fit(X_train,y_train)
    pred = knn.predict(X_test)

    for idx,pred in enumerate(pred):
        if pred == y_test[idx]:
            correct += 1
        print(f"第{idx + 1}组数据,预测:{pred},实际:{y_test[idx]}")
    print(f"准确率:{correct}/{count},总数:{count},正确数量:{correct}")

if __name__=="__main__":
    digit_test(r"trainingDigits",r"testDigits",3)
