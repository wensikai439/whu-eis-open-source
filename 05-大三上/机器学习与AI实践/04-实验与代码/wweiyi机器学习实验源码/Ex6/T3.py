import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.datasets import load_digits
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE

def plt_ans(X,y,title):
    plt.figure(figsize=(8,6))
    for i in range(10):
        plt.scatter(X[y==i,0],X[y==i,1],label=str(i),alpha=0.6)
        plt.legend()
        plt.xlabel('Component 1')
        plt.ylabel('Component 2')
        plt.title(title)
        plt.grid(True)
        plt.show()
digits = load_digits()
X = digits.data
y = digits.target


pca = PCA(n_components=2)
X_pca = pca.fit_transform(X)

tsne = TSNE(n_components=2,random_state=42)
X_tsne = tsne.fit_transform(X)

plt_ans(X_pca,y,'PCA')
plt_ans(X_tsne,y,'TSNE')

