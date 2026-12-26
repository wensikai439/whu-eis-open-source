import os

import numpy as np
import pandas as pd
from matplotlib import pyplot as plt
from scipy.cluster.hierarchy import centroid
from sklearn.cluster import KMeans
from sklearn.datasets import fetch_olivetti_faces

def load_data():
    face = fetch_olivetti_faces()
    X = face.data
    y = face.target

    return X,y


if __name__ == "__main__":
    X,y = load_data()

    K = 16
    kmeans = KMeans(n_clusters=K,random_state=42,n_init=10)
    kmeans.fit(X)
    labels = kmeans.labels_
    centroids= kmeans.cluster_centers_

    X_compressed  = centroids[labels.astype(int)]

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
        filename = os.path.join(save_path, f"face_auto{i}.png")
        plt.savefig(filename)
        plt.close()  # 关闭当前图，防止内存占用过多
