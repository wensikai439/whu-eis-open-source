import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier
from sklearn.datasets import load_wine
def load_data():
    data = load_wine(as_frame=True)
    X = data.data.values
    y = data.target.values
    feature_names = data.feature_names
    return X, y, feature_names

if __name__ == '__main__':
    X,y, feature_names = load_data()

    X = np.round(X,1)

    X_train,X_test,y_train,y_test = train_test_split(X,y,test_size=0.3)

    tree_model = DecisionTreeClassifier(criterion = 'entropy',max_depth = 3,random_state = 42)
    tree_model.fit(X_train,y_train)
    y_pred = tree_model.predict(X_test)

    acc = np.mean(y_pred == y_test)
    print('Accuracy:', acc)
