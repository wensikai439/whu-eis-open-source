import numpy as np
import pandas as pd
import re
import random
import math
from sklearn import datasets
from sklearn.model_selection import StratifiedKFold

def loadDataSet():
    files = datasets.load_files('email', encoding='utf-8', decode_error='ignore')

    X = files.data
    y = files.target
    return X,y

def textParse(text):
    return re.findall(r'\b[a-zA-Z]+\b',text.lower())

def createVocabList(dataset):
    vocabset = set()
    for document in dataset:
        words = textParse(document)
        vocabset.update(words)
    return list(vocabset)

def setOfWords2Vec(vocabList,inputSet):
    returnVec = np.zeros(len(vocabList))
    for word in textParse(inputSet):
        if word in vocabList:
            returnVec[vocabList.index(word)] += 1
    return returnVec

def trainNB(trainMatrix,trainCategory):
    numTrainDocs = len(trainMatrix)
    numWords  = len(trainMatrix[0])

    pClass1= sum(trainCategory) / float(numTrainDocs)

    p0Num = np.ones(numWords)
    p1Num = np.ones(numWords)

    p0Denom = 2.0
    p1Denom = 2.0

    for i in range(numTrainDocs):
        if trainCategory[i] == 1:
            p1Num += trainMatrix[i]
            p1Denom += sum(trainMatrix[i])
        else:
            p0Num += trainMatrix[i]
            p0Denom += sum(trainMatrix[i])

    p1Vec = np.log(p1Num / p1Denom)
    p0Vec = np.log(p0Num / p0Denom)

    return p0Vec,p1Vec,pClass1

def classifyNB(vec2Classify,p0Vec,p1Vec,pClass1):
    p1 = sum(vec2Classify * p1Vec) + math.log(pClass1)
    p0 = sum(vec2Classify * p0Vec) + math.log(1.0 - pClass1)
    if(p1>p0):
        return 1
    else:
        return 0

def testingNB():
    X,y = loadDataSet()
    sk_folder = StratifiedKFold(n_splits=5,shuffle=True,random_state=42)
    errors = []
    for fold,(train_idx,test_idx) in enumerate(sk_folder.split(X,y),1):
        X_train = [X[i] for i in train_idx]
        y_train = [y[i] for i in train_idx]
        X_test = [X[i] for i in test_idx]
        y_test = [y[i] for i in test_idx]

        vocabList = createVocabList(X_train)
        trainMatrix = [setOfWords2Vec(vocabList,doc) for doc in X_train]
        testMatrix = [setOfWords2Vec(vocabList,doc) for doc in X_test]

        p0Vec,p1Vec,pClass1 = trainNB(np.array(trainMatrix),np.array(y_train))

        errorCount = 0
        for i in range(len(testMatrix)):
            pred = classifyNB(np.array(testMatrix[i]),p0Vec,p1Vec,pClass1)
            if pred != y_test[i]:
                errorCount += 1


        errorRate = errorCount / len(testMatrix)
        errors.append(errorRate)

        print(f"Fold{fold}:Error rate = {errorRate:.4f}")

    print(f"Average Error rate: {np.mean(errors):.4f}")


if __name__ == "__main__":
    random.seed(42)
    np.random.seed(42)
    testingNB()
