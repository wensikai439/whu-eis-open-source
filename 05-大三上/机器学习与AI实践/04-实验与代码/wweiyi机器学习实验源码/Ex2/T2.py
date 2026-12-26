import numpy as np
import os
import pandas as pd
from sklearn.naive_bayes import MultinomialNB
from sklearn.model_selection import train_test_split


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

def digit_test():
    X1,y1 = read_data("digits/trainingDigits")
    X2,y2 = read_data("digits/testDigits")

    X = np.vstack((X1,X2))
    y = np.hstack((y1,y2))

    X_train,X_test,y_train,y_test = train_test_split(X,y,test_size=0.2,random_state=42)

    mtn = MultinomialNB()

    mtn.fit(X_train,y_train)

    pred = mtn.predict(X_test)

    acc = (pred == y_test).mean()
    print(f"测试集上的分类准确率为:{acc:.4f}")


if __name__ == "__main__":
    digit_test()