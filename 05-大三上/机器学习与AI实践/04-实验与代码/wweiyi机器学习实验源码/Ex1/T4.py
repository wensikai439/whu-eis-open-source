import numpy as np
from sklearn.datasets import load_wine
from sklearn.model_selection import train_test_split
from collections import Counter

def load_data():
    data = load_wine(as_frame=True)
    X = data.data.values
    y = data.target.values
    feature_names = data.feature_names
    return X, y, feature_names

def entropy(y):
    if len(y) == 0:
        return 0
    class_probabilities = np.array([p[1]/len(y) for p in Counter(y).items()])
    return -np.sum(class_probabilities * np.log2(class_probabilities+1e-10))

def info_gain(data, feature_index, target_index):
    total_entropy = entropy(data[:, target_index])
    values = np.unique(data[:, feature_index])
    weighted_entropy = 0
    for v in values:
        subset = data[data[:, feature_index] == v]
        weight = len(subset)/len(data)
        weighted_entropy += weight * entropy(subset[:, target_index])
    return total_entropy - weighted_entropy

def choose_best_feature(data, features, target_index):
    max_info_gain = -1
    best_feature_index = -1
    for index in features:
        info_gain_val = info_gain(data, index, target_index)
        if info_gain_val > max_info_gain:
            max_info_gain = info_gain_val
            best_feature_index = index
        print("info_gain_val:", info_gain_val)
    return best_feature_index

class DecisionTree:
    def __init__(self, feature_names, target_index=-1, max_depth=None):
        self.feature_names = feature_names
        self.target_index = target_index
        self.max_depth = max_depth
        self.tree = None

    def fit(self, data, depth=0):
        y = data[:, self.target_index]
        if len(set(y)) == 1:
            return y[0]
        if self.max_depth is not None and depth >= self.max_depth:
            return Counter(y).most_common(1)[0][0]

        features = list(range(data.shape[1]-1))
        best_feature = choose_best_feature(data, features, self.target_index)
        if best_feature == -1:
            return Counter(y).most_common(1)[0][0]

        tree = {self.feature_names[best_feature]: {}}
        values = np.unique(data[:, best_feature])
        for v in values:
            sub_data = data[data[:, best_feature] == v]
            subtree = self.fit(sub_data, depth+1)
            tree[self.feature_names[best_feature]][v] = subtree
        return tree

    def train(self, X, y):
        data = np.column_stack((X, y))
        self.target_index = data.shape[1]-1
        self.tree = self.fit(data)

    def predict_one(self, x, tree=None):
        if tree is None:
            tree = self.tree
        if not isinstance(tree, dict):
            return tree
        feature = next(iter(tree))
        value = x[self.feature_names.index(feature)]
        sub_tree = tree[feature].get(value)
        if sub_tree is None:
            return 0
        return self.predict_one(x, sub_tree)

    def predict(self, X):
        return np.array([self.predict_one(x) for x in X])

if __name__ == '__main__':
    X, y, feature_names = load_data()
    X_binary = np.round(X, 1)
    X_train, X_test, y_train, y_test = train_test_split(X_binary, y, test_size=0.3, random_state=0)
    tree = DecisionTree(feature_names, target_index=-1, max_depth=3)
    tree.train(X_train, y_train)
    print(tree.tree)
    y_pred = tree.predict(X_test)
    print(f"正确率:{np.mean(y_pred==y_test):.3f}")
