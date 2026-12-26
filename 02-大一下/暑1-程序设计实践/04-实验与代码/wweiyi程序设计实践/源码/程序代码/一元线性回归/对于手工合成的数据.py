from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.datasets import make_regression
import matplotlib.pyplot as plt
import numpy as np


#生成回归数据集
X,y=make_regression(n_samples=100,n_features=1,noise=2,random_state=38)

#划分数据集
X_train,X_test,y_train,y_test=train_test_split(X,y,test_size=0.2,shuffle=False)
#shuffle表示是否打乱

lr=LinearRegression().fit(X_train,y_train)

plt.scatter(X,y,c='b',s=60)
plt.plot(X,lr.predict(X),c='r')#拟合结果
plt.title('Linear Regression')



print("训练数据集得分:",lr.score(X_train,y_train))
print("测试数据集得分:",lr.score(X_test,y_test))