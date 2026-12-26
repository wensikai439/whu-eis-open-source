import numpy as np
import pandas as pd
import os
import re
import nltk
from nltk.tokenize import word_tokenize
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import f1_score
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import accuracy_score

nltk.download('punkt')
nltk.download('punkt_tab')

def load_data(folder_path):
    text = []
    labels = []

    for label_type in ['pos','neg']:
        path = os.path.join(folder_path,label_type)
        for filename in os.listdir(path):
            if filename.endswith('.txt'):
                with open(os.path.join(path,filename),'r',encoding='utf-8') as f:
                    text.append(f.read())

                labels.append(1 if label_type == 'pos' else 0)
    return text,labels

def process_text(text):
    text = re.sub(r'<.*?>',' ',text)
    text = text.lower()
    tokens = word_tokenize(text)
    words = [word for word in tokens if word.isalpha()]
    return ' '.join(words)

def movie_test():
    X_train,y_train = load_data('aclImdb/train')
    X_test,y_test = load_data('aclImdb/test')

    vectorizer = TfidfVectorizer(
        max_features=5000,
        lowercase=True,
        stop_words='english',
        token_pattern=r'[a-zA-Z]+'  # 匹配单词，仅保留字母
    )
    X_train = vectorizer.fit_transform(X_train)
    X_test = vectorizer.transform(X_test)

    mtn = MultinomialNB()
    mtn.fit(X_train,y_train)

    pred = mtn.predict(X_test)

    acc = accuracy_score(y_test,pred)
    f1 = f1_score(y_test,pred)

    print(f"测试集准确率为:{acc:.4f}")
    print(f"F1分数为:{f1:.4f}")

if __name__ == "__main__":
    movie_test()

