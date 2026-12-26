import time

import numpy as np
import pandas as pd
from scipy.stats import loguniform
from sklearn.datasets import load_digits
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split, StratifiedKFold, GridSearchCV, RandomizedSearchCV
from sklearn.svm import SVC


def load_data():
    digits = load_digits()
    X = digits.data
    y = digits.target

    return X,y


def digits_test():
    X,y = load_data()

    X_train,X_test,y_train,y_test = train_test_split(X,y,test_size=0.2,stratify=y,shuffle = True,random_state=42)

    cv = StratifiedKFold(n_splits=5,shuffle=True,random_state=42)

    scoring = 'accuracy'

    svc = SVC()

    param_grid = [
        {'kernel':['linear'],'C':[0.1,1,10,100]},
        {'kernel':['rbf'],'C':[0.1,1,10,100],'gamma':[0.001,0.01,0.1,1,'scale']},
        {'kernel':['poly'],'C':[0.1,1,10,100],'gamma':[0.001,0.01,0.1,1,'scale']}
    ]

    param_distributions = {
        'kernel':['linear','rbf','poly'],
        'C':loguniform(0.1,100),
        'gamma':[0.001,0.01,0.01,1,'scale'],
        'degree':[2,3,4]
    }

    grid_search = GridSearchCV(
        estimator = svc,
        param_grid = param_grid,
        scoring = scoring,
        cv = cv,
        n_jobs = -1,
        verbose = 1,
        return_train_score= True
    )
    start = time.perf_counter()
    grid_search.fit(X_train,y_train)
    grid_time = time.perf_counter() - start
    print("GridSearchCV")
    print(f"最优参数:{grid_search.best_params_}")
    print(f"最优得分:{grid_search.best_score_}")
    print(f"运行时间:{grid_time}秒")

    best_grid  = grid_search.best_estimator_
    y_train_pred_grid = best_grid.predict(X_train)
    y_test_pred_grid  = best_grid.predict(X_test)
    train_acc_grid = accuracy_score(y_train,y_train_pred_grid)
    test_acc_grid = accuracy_score(y_test,y_test_pred_grid)

    print(f"训练集准确率:{train_acc_grid}")
    print(f"测试集准确率:{test_acc_grid}")

    n_iter_search = 40
    random_search = RandomizedSearchCV(
        estimator=svc,
        param_distributions=param_distributions,
        n_iter = n_iter_search,
        scoring = scoring,
        cv = cv,
        random_state=42,
        n_jobs=-1,
        verbose=1,
        return_train_score=True
    )

    start = time.perf_counter()
    random_search.fit(X_train,y_train)
    rand_time = time.perf_counter() - start

    print("RandomizedSearchCV")
    print(f"最优参数:{random_search.best_params_}")
    print(f"最优得分:{random_search.best_score_}")
    print(f"运行时间:{rand_time}秒")

    best_rand = random_search.best_estimator_
    y_train_pred_rand  = random_search.predict(X_train)
    y_test_pred_rand = random_search.predict(X_test)
    train_acc_rand = accuracy_score(y_train,y_train_pred_rand)
    test_acc_rand = accuracy_score(y_test,y_test_pred_rand)
    print(f"训练集准确率:{train_acc_rand}")
    print(f"测试集准确率:{test_acc_rand}")







if __name__ == "__main__":
    digits_test()