import numpy as np

R = np.array([
    [5, 3, 0, 1],
    [4, 0, 0, 0],
    [1, 1, 0, 5],
    [1, 0, 0, 4],
    [0, 1, 5, 4],]
)

U,sigma,Vt = np.linalg.svd(R,full_matrices=False)

k = 2
U_k = U[:,:k]
sigma_k = np.diag(sigma[:k])
Vt_k = Vt[:k,:]

R_pred = np.dot(np.dot(U_k,sigma_k),Vt_k)

print("预测评分矩阵为:")
print(np.round(R_pred,2))
recommendations = {}

for i,row  in enumerate(R):
    user_unrated = np.where(row == 0)[0]
    user_pred_scores = R_pred[i,user_unrated]
    top_indices = user_unrated[np.argsort(-user_pred_scores)[:2]]
    recommendations[i] = top_indices

print('个性化推荐Top2物品为')
for user,items in recommendations.items():
    print(f'用户{user}:{items}')