from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
df=pd.read_csv('china_provincedata.csv')

#print(df)

df_beijing=df[df['provinceShortName']=='北京']

X=df_beijing.loc[:,['id']]#'curedIncr','curedCount','currentConfirmedCount','currentConfirmedIncr','deadCount','deadIncr','suspectedCount','suspectedCountIncr'
y=df_beijing.loc[:,['confirmedCount']]

X_train,X_test,y_train,y_test=train_test_split(X,y,test_size=0.2,shuffle=False)

lr=LinearRegression().fit(X_train,y_train)

plt.scatter(X,y,c='b',s=60)
plt.plot(X,lr.predict(X),c='r')
plt.title('Beijing Pedemic')
plt.xlabel('day')
plt.ylabel('confirmedIncr')


print("训练数据集得分:",lr.score(X_train,y_train))
print("测试数据集得分:",lr.score(X_test,y_test))



#print(df_beijing)