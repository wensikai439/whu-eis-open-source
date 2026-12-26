import os

import numpy as np
import pandas as pd
from sklearn.datasets import fetch_olivetti_faces
import matplotlib.pyplot as plt
from sklearn.cluster import KMeans


def load_data():
    face = fetch_olivetti_faces()
    X = face.data
    y = face.target

    return X,y


def disEclud(vecA,vecB):
    return np.linalg.norm(vecA-vecB)

def randCent(dataSet,k):
    n = np.shape(dataSet)[1]
    centroids = np.zeros((k,n))
    for j in range(n):
        minJ = np.min(dataSet[:,j])
        maxJ = np.max(dataSet[:,j])
        rangeJ = maxJ - minJ
        centroids[:,j] = minJ + rangeJ * np.random.rand(k)
    return centroids


def mykMeans(dataSet,k,disMeas=disEclud,createCent=randCent):
    m = np.shape(dataSet)[0]
    clusterAssment = np.zeros((m,2))
    centroids = createCent(dataSet,k)
    clusterChanged = True
    while clusterChanged:
        clusterChanged = False
        for i in range(m):
            minDist = np.inf
            minIndex = -1
            for j in range(k):
                distJI = disMeas(centroids[j,:],dataSet[i,:])
                if distJI < minDist:
                    minDist = distJI
                    minIndex = j
            if clusterAssment[i,0] != minIndex:
                clusterChanged = True
            clusterAssment[i,:]=minIndex,minDist**2
        print(centroids)
        for cent in range(k):
            ptsInClust = dataSet[np.nonzero(clusterAssment[:,0]==cent)[0]]
            if len(ptsInClust) > 0 :
                centroids[cent,:] = np.mean(ptsInClust,axis = 0)
            else:
                centroids[cent,:] = dataSet[np.random.randint(0,m)]
    return centroids,clusterAssment

if __name__ == "__main__":
    X,y = load_data()
    K = 16
    centroid,clusterAssment = mykMeans(X,K)
    X_compressed = centroid[np.array(clusterAssment[:,0],dtype = int)]

    m = np.shape(X)[0]

    save_dir = f"face_{K}"

    current_dir = os.getcwd()
    save_path = os.path.join(current_dir, save_dir)
    os.makedirs(save_path, exist_ok=True)
    for i in range(m):
        plt.figure(figsize=(8, 4))
        plt.subplot(1, 2, 1)
        plt.imshow(X[i].reshape(64, 64), cmap='gray')
        plt.title("Original")
        plt.subplot(1, 2, 2)
        plt.imshow(X_compressed[i].reshape(64, 64), cmap='gray')
        plt.title(f"Compressed(k={K})")
        plt.show()
        # 2. 保存图片到文件夹
        filename = os.path.join(save_path, f"face_{i}.png")
        plt.savefig(filename)
        plt.close()  # 关闭当前图，防止内存占用过多