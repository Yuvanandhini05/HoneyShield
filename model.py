from sklearn.ensemble import RandomForestClassifier
import numpy as np

# Training data
# attempts → normal or attack
X = np.array([[1], [2], [3], [4], [6], [8], [10]])
y = np.array([0, 0, 0, 0, 1, 1, 1])  # 0=normal, 1=attack

model = RandomForestClassifier()
model.fit(X, y)

def predict_attack(attempts):
    return model.predict([[attempts]])[0]
