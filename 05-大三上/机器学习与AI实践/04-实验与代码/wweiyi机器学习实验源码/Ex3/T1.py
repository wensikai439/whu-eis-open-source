import os
import numpy as np
import pandas as pd
from matplotlib.pyplot import figure
from sklearn.preprocessing import StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.metrics import precision_recall_fscore_support,roc_auc_score,confusion_matrix,roc_curve,average_precision_score
import matplotlib.pyplot as plt



def read_data():
    base_dir = os.path.dirname(__file__)
    file_path_train = os.path.join(base_dir, "horse+colic", "horse-colic.data")
    file_path_test = os.path.join(base_dir,"horse+colic","horse-colic.test")

    df_train = pd.read_csv(file_path_train, header=None, delim_whitespace=True, na_values='?')
    df_test = pd.read_csv(file_path_test, header=None, delim_whitespace=True, na_values='?')

    selected_cols = [0, 1, 3,4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21 , 22]
    df_train = df_train.iloc[:, selected_cols]
    df_test = df_test.iloc[:, selected_cols]

    # 然后再给列命名
    column_names = [
        'Surgery', 'Age', 'Rectal Temperature', 'Pulse',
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

    y = (df_all['Outcome']!=1).astype(int).to_numpy()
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

    return X_train,y_train,X_test,y_test




def sigmoid(z):
    return 1 / (1 + np.exp(-z))

def stochastic_gradient_ascent(X,y,alpha0 = 0.05 ,max_iter = 10000,decay =0.05,verbose = True):
    weight = np.zeros(X.shape[1])
    num_samples = X.shape[0]
    losses = []

    for epoch in range(max_iter):
        alpha = alpha0 / (1+decay*epoch)
        indices = np.random.permutation(num_samples)
        for i in indices:
            z = np.dot(X[i],weight)
            h = sigmoid(z)
            gradient = (y[i] - h) * X[i]
            weight += alpha * gradient

        z_full = np.dot(X,weight)
        h_full = sigmoid(z_full)
        loss = -np.mean(y*np.log(h_full + 1e-10)+(1-y) * np.log(1- h_full + 1e-10))
        losses.append(loss)

        if verbose and (epoch + 1)%100 == 0:
            print(f"Epoch {epoch+1},Loss:{loss:.6f}")

    return weight,losses

def predict(X,weights):
    z = np.dot(X,weights)
    h = sigmoid(z)

    return (h>=0.5).astype(int),h

def plot_loss(losses,title='Loss Curve'):
    plt.figure(figsize=(8,5))
    plt.plot(losses,label = 'Loss')
    plt.xlabel('Epoch')
    plt.ylabel('Negative Log-Likelihood')
    plt.title(title)
    plt.grid(True)
    plt.legend()
    plt.show()

def evaluate(y_true, y_pred, y_prob):
    precision, recall, f1, _ = precision_recall_fscore_support(y_true, y_pred, average='binary')
    auc = roc_auc_score(y_true, y_prob)
    cm = confusion_matrix(y_true, y_pred)
    print("混淆矩阵:\n", cm)
    print(f"Precision: {precision:.4f}, Recall: {recall:.4f}, F1-score: {f1:.4f}, AUC: {auc:.4f}")

    # 类别不平衡分析
    num_pos = sum(y_true)
    num_neg = len(y_true) - num_pos
    print(f"Positive samples(死马): {num_pos}, Negative samples(活马): {num_neg}, Ratio pos/neg: {num_pos/num_neg:.2f}")



def horse_colic_test():
    X_train,y_train,X_test,y_test = read_data()
    weights,losses = stochastic_gradient_ascent(X_train,y_train,alpha0 = 0.05,max_iter=500,decay = 0.02,verbose = True)
    plot_loss(losses)
    y_pred ,y_prob = predict(X_test,weights)
    evaluate(y_test,y_pred,y_prob)


if __name__ == "__main__":
    horse_colic_test()