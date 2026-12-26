import numpy as np
import pandas as pd
from sklearn.cluster import KMeans, AgglomerativeClustering, DBSCAN
from sklearn.datasets import make_moons
import matplotlib.pyplot as plt

def load_data():
    X,y = make_moons(n_samples=500,noise=0.05,random_state=42)
    plt.scatter(X[:,0],X[:,1],c='gray',s=30)
    plt.title("Original Half-Monn")
    plt.show()
    return X,y

def plot_clusters(X,labels,title):
    plt.scatter(X[:, 0], X[:, 1], c=labels,cmap= 'rainbow', s=30)
    plt.title(title)
    plt.show()



if __name__ == "__main__":
    X,y = load_data()

    kmeans = KMeans(n_clusters=2,random_state=42)
    kmeans_labels = kmeans.fit_predict(X)

    agg = AgglomerativeClustering(n_clusters=2)
    agg_labels = agg.fit_predict(X)

    dbscan = DBSCAN(eps=0.2,min_samples=5)
    dbscan_labels = dbscan.fit_predict(X)

    plot_clusters(X,kmeans_labels,"Kmeans")
    plot_clusters(X, agg_labels, "AGG")
    plot_clusters(X, dbscan_labels, "DBSCAN")