import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.metrics import f1_score, classification_report
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import cross_val_score, StratifiedKFold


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



skf = StratifiedKFold(n_splits=5, shuffle=True, random_state=42)

log_reg_cv = LogisticRegression(max_iter=1000, random_state=42, class_weight="balanced")
scores_log_reg = cross_val_score(log_reg_cv, X_train_scaled, y_train, cv=skf, scoring="f1")

print(f"F1-scores (5 folds) : {scores_log_reg}")
print(f"Moyenne : {scores_log_reg.mean():.3f}")
print(f"Écart-type : {scores_log_reg.std():.3f}")



# Random Forest avec class_weight="balanced" (même logique que pour la régression logistique)
rf = RandomForestClassifier(class_weight="balanced", random_state=42)
rf.fit(X_train_final, y_train)  # pas besoin de scaling pour un Random Forest

y_pred_rf = rf.predict(X_val_final)

f1_rf = f1_score(y_val, y_pred_rf)
print(f"F1-score du Random Forest (balanced) : {f1_rf:.3f}")
print(classification_report(y_val, y_pred_rf))



rf_cv = RandomForestClassifier(class_weight="balanced", random_state=42)
scores_rf = cross_val_score(rf_cv, X_train_final, y_train, cv=skf, scoring="f1")

print(f"F1-scores Random Forest (5 folds) : {scores_rf}")
print(f"Moyenne : {scores_rf.mean():.3f}")
print(f"Écart-type : {scores_rf.std():.3f}")