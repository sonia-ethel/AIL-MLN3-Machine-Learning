import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.metrics import f1_score, classification_report
from sklearn.linear_model import LogisticRegression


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




log_reg = LogisticRegression(max_iter=1000, random_state=42)
log_reg.fit(X_train_final, y_train)

y_pred_log_reg = log_reg.predict(X_val_final)

f1_log_reg = f1_score(y_val, y_pred_log_reg)
print(f"F1-score de la Logistic Regression : {f1_log_reg:.3f}")
print(classification_report(y_val, y_pred_log_reg))

