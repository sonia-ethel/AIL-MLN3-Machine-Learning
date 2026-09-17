import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.metrics import f1_score, classification_report
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler


# Chargement des données depuis outputs/splits/
X_train_final = pd.read_csv("outputs/splits/X_train_final.csv")
X_val_final = pd.read_csv("outputs/splits/X_val_final.csv")

y_train = pd.read_csv("outputs/splits/y_train.csv").squeeze()
y_val = pd.read_csv("outputs/splits/y_val.csv").squeeze()

# Baseline 1 : DummyClassifier (stratégie "toujours non")
dummy = DummyClassifier(strategy="most_frequent")
dummy.fit(X_train_final, y_train)

y_pred_dummy = dummy.predict(X_val_final)

f1_dummy = f1_score(y_val, y_pred_dummy)
print(f"F1-score du DummyClassifier : {f1_dummy:.3f}")
print(classification_report(y_val, y_pred_dummy))


# Mise à l'échelle des features numériques, fit UNIQUEMENT sur train
scaler = StandardScaler()
scaler.fit(X_train_final)

X_train_scaled = scaler.transform(X_train_final)
X_val_scaled = scaler.transform(X_val_final)

print(X_train_final.iloc[0, :5])
print(X_train_scaled[0, :5])

# Baseline 2 : Logistic Regression (scaled)
log_reg = LogisticRegression(max_iter=1000, random_state=42)
log_reg.fit(X_train_scaled, y_train)

y_pred_log_reg = log_reg.predict(X_val_scaled)

f1_log_reg = f1_score(y_val, y_pred_log_reg)
print(f"F1-score de la Logistic Regression (scaled) : {f1_log_reg:.3f}")
print(classification_report(y_val, y_pred_log_reg))

# Logistic Regression avec class_weight="balanced"
log_reg_balanced = LogisticRegression(max_iter=1000, random_state=42, class_weight="balanced")
log_reg_balanced.fit(X_train_scaled, y_train)

y_pred_log_reg_balanced = log_reg_balanced.predict(X_val_scaled)

f1_log_reg_balanced = f1_score(y_val, y_pred_log_reg_balanced)
print(f"F1-score de la Logistic Regression (balanced) : {f1_log_reg_balanced:.3f}")
print(classification_report(y_val, y_pred_log_reg_balanced))