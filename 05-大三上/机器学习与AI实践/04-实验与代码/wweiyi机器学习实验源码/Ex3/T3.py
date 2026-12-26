import time

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.datasets import load_breast_cancer
from sklearn.model_selection import GridSearchCV, train_test_split

from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.metrics import precision_recall_fscore_support, roc_auc_score, confusion_matrix, roc_curve, \
    average_precision_score, accuracy_score, precision_score, recall_score, f1_score


def load_data():
    data = load_breast_cancer()
    X = data.data
    y = data.target

    return X,y

def breast_cancer_test():
    X,y = load_data()
    X_train,X_test,y_train,y_test = train_test_split(X,y,test_size=0.2,random_state=42)

    models = {
        'KNN': KNeighborsClassifier(),
        'DecisionTree':DecisionTreeClassifier(random_state=42),
        'GaussianNB': GaussianNB(),
        'LogisticRegression':LogisticRegression(max_iter=500,solver='lbfgs'),
        'SVM':SVC(probability=True,random_state=42)
    }

    param_grids = {
        'KNN':{'clf__n_neighbors':[3,5,7],'clf__weights':['uniform','distance']},
        'DecisionTree':{'clf__max_depth':[3,5,7],'clf__min_samples_split':[2,5,10]},
        'GaussianNB':{'clf__var_smoothing':[1e-9,1e-8,1e-7]},
        'LogisticRegression':{'clf__C':[0.1,1,10],'clf__penalty':['l2']},
        'SVM':{'clf__C':[0.1,1,10],'clf__kernel':['linear','rbf']}
    }

    result = []
    for name in models:
        print(f'\n正在测试{name}')

        start_time = time.time()
        pipe = Pipeline([
            ('scaler',StandardScaler()),
            ('clf',models[name])
        ])

        grid = GridSearchCV(pipe,param_grids[name],cv = 5,scoring='roc_auc',n_jobs = -1)
        grid.fit(X_train,y_train)
        end_time = time.time()
        timeth = end_time - start_time

        y_pred = grid.predict(X_test)
        y_prob = grid.predict_proba(X_test)[:,1]

        acc = accuracy_score(y_test,y_pred)
        pre = precision_score(y_test,y_pred)
        recall = recall_score(y_test,y_pred)
        f1 = f1_score(y_test,y_pred)
        auc = roc_auc_score(y_test,y_prob)

        result.append({
            'Model':name,
            'Best Params':grid.best_params_,
            'CV Best AUC':grid.best_score_,
            'Run Time(s)':round(timeth,2),
            'Accuracy':round(acc,4),
            'Precision':round(pre,4),
            'Recall':round(recall,4),
            'F1':round(f1,4),
            'AUC':round(auc,4)

        })

        fpr,tpr,_= roc_curve(y_test,y_prob)
        plt.plot(fpr,tpr,label = f"{name}(AUC={auc:.2f})")


    plt.plot([0,1],[0,1],'k--')
    plt.xlabel('False Positive Rate')
    plt.ylabel('True Positive Rate')
    plt.title('ROC Curve Comparison')
    plt.legend()
    plt.grid(True)
    plt.show()

    df_result = pd.DataFrame(result)
    print(df_result)
    df_result.to_excel("model_results.xlsx", index=False)


if __name__ == "__main__":
    breast_cancer_test()