import numpy as np
import pandas as pd

from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import cross_val_score,StratifiedKFold
from sklearn.naive_bayes import GaussianNB

def load_data():
    df = load_breast_cancer()
    X = df.data
    y = df.target
    return X,y

def cancer_test():
    X,y  = load_data()

    gnb = GaussianNB()
    skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)
    scores = cross_val_score(gnb, X, y, cv=skf, scoring='accuracy')
    print("每一折的准确率:",scores)
    print(f"平均准确率:{scores.mean():.4f}")
    print(f"准确率标准差:{scores.std():.4f}")

if __name__ == "__main__":
    cancer_test()