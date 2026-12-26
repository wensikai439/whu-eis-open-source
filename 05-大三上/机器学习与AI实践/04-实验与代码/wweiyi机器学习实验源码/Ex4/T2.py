import os

import numpy as np
import pandas as pd
import xgboost as xgb
from matplotlib import pyplot as plt
from scipy.constants import precision
from sklearn.ensemble import AdaBoostClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, roc_curve
from sklearn.model_selection import StratifiedKFold, cross_validate
from sklearn.preprocessing import StandardScaler
from ucimlrepo import fetch_ucirepo



def load_data():
    base_dir = os.path.dirname(__file__)
    file_path_train = os.path.join(base_dir, "horse+colic", "horse-colic.data")
    file_path_test = os.path.join(base_dir,"horse+colic","horse-colic.test")

    df_train = pd.read_csv(file_path_train, header=None, delim_whitespace=True, na_values='?')
    df_test = pd.read_csv(file_path_test, header=None, delim_whitespace=True, na_values='?')

    selected_cols = [0, 1,2, 3,4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21 , 22]
    df_train = df_train.iloc[:, selected_cols]
    df_test = df_test.iloc[:, selected_cols]

    # 然后再给列命名
    column_names = [
        'Surgery', 'Age','Hospital Number', 'Rectal Temperature', 'Pulse',
        'Respiratory Rate', 'Temperature of Extremities', 'Peripheral Pulse',
        'Mucous Membranes', 'Capillary Refill Time', 'Pain', 'Peristalsis',
        'Abdominal Distension', 'Nasogastric Tube', 'Nasogastric Reflux',
        'Nasogastric Reflux PH', 'Rectal Exam Abnormal', 'Abdomen',
        'packed cell volume', 'total protein',
        'abdominocentesis appearance', 'abdomcentesis total protein',
        'Outcome'
    ]
    df_train.columns = column_names
    df_test.columns = column_names

    df_all = pd.concat([df_train, df_test], ignore_index=True)

    print(df_all.head(10))

    y = (df_all['Outcome']==1).astype(int).to_numpy()
    X = df_all.iloc[:,:-1]

    imputer = SimpleImputer(missing_values=np.nan,strategy='mean')
    X_imputed = imputer.fit_transform(X)


    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X_imputed)

    bias = np.ones((X_scaled.shape[0],1))
    X_final = np.hstack([bias,X_scaled])

    X_train = X_final[:len(df_train)]
    X_test = X_final[len(df_train):]
    y_train = y[:len(df_train)]
    y_test = y[len(df_train):]

    return X_train,X_test,y_train,y_test


def horse_test():
    X_train,X_test,y_train,y_test = load_data()

    models = {
        'Logistic Regression':LogisticRegression(max_iter = 500),
        'AdaBoost':AdaBoostClassifier(),
        'XGBoost':xgb.XGBClassifier(eval_metric = 'logloss')
    }

    cv = StratifiedKFold(n_splits=5,shuffle=True,random_state=42)

    plt.figure(figsize=(8,6))
    for name,model in models.items():
        print(f"\nname:{name}")
        scoring = ['accuracy','precision','recall','f1','roc_auc']
        scores = cross_validate(model,X_train,y_train,cv = cv,scoring = scoring)

        for metric in scoring:
            mean_score = np.mean(scores[f'test_{metric}'])
            print(f"{metric}_mean:{mean_score}")

        model.fit(X_train,y_train)
        y_pred = model.predict(X_test)
        y_prob = model.predict_proba(X_test)[:,1]

        print(f"准确率:{accuracy_score(y_test,y_pred)}")
        print(f"精确率:{precision_score(y_test,y_pred)}")
        print(f"召回率:{recall_score(y_test,y_pred)}")
        print(f"F1-score:{f1_score(y_test,y_pred)}")
        print(f"AUC:{roc_auc_score(y_test,y_prob)}")

        fpr,tpr,_ = roc_curve(y_test,y_prob)
        plt.plot(fpr,tpr,label = name)

    plt.plot([0,1],[0,1],'k--',label = 'Random')
    plt.xlabel("False Positive Rate")
    plt.ylabel("True Positive Rate")
    plt.title("ROC Line Comparison")
    plt.legend()
    plt.grid()
    plt.show()

if __name__ == "__main__":
    horse_test()
