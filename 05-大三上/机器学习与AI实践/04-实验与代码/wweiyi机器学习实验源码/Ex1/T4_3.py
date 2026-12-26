import numpy as np
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier
from sklearn.datasets import load_wine
from sklearn.model_selection import cross_val_score

def load_data():
    data = load_wine(as_frame=True)
    X = data.data.values
    y = data.target.values
    feature_names = data.feature_names
    return X, y, feature_names

if __name__ == '__main__':
    X,y, feature_names = load_data()

    X = np.round(X,1)

    max_depth_values = range(1,14)
    cv_scores = []
    for depth in max_depth_values:
        clf =  DecisionTreeClassifier(criterion='entropy', max_depth=depth,random_state=55)
        scores = cross_val_score(clf,X,y,cv=5)
        cv_scores.append(scores.mean())

    plt.figure(figsize=(8,5))
    plt.plot(max_depth_values,cv_scores,marker = 'o')
    plt.xlabel('max_depth')
    plt.ylabel('CV score')
    plt.title('Decision Tree Classifier')
    plt.grid(True)
    plt.show()