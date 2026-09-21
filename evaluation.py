import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    precision_score, recall_score, f1_score,
    average_precision_score, roc_auc_score, confusion_matrix,
)

# 1. Chargement des splits
X_train = pd.read_csv("outputs/splits/X_train_final.csv")
X_val = pd.read_csv("outputs/splits/X_val_final.csv")
X_test = pd.read_csv("outputs/splits/X_test_final.csv")

y_train = pd.read_csv("outputs/splits/y_train.csv").squeeze()
y_val = pd.read_csv("outputs/splits/y_val.csv").squeeze()
y_test = pd.read_csv("outputs/splits/y_test.csv").squeeze()

# 2. Scaler ajusté UNIQUEMENT sur train
scaler = StandardScaler()
scaler.fit(X_train)
X_train_s = scaler.transform(X_train)
X_val_s = scaler.transform(X_val)
X_test_s = scaler.transform(X_test)

# 3. Modèle retenu (mêmes paramètres que baseline.py)
modele = LogisticRegression(max_iter=1000, random_state=42, class_weight="balanced")
modele.fit(X_train_s, y_train)


# 4. Fonction d'évaluation
def evaluer(nom, X, y):
    y_pred = modele.predict(X)                # verdict 0/1 (seuil 0,5)
    proba = modele.predict_proba(X)[:, 1]     # probabilité d'incident

    print(f"\n===== {nom} =====")
    print(f"Precision : {precision_score(y, y_pred):.3f}")
    print(f"Recall    : {recall_score(y, y_pred):.3f}")
    print(f"F1        : {f1_score(y, y_pred):.3f}")
    print(f"AUC-PR    : {average_precision_score(y, proba):.3f}  (hasard = {y.mean():.3f})")
    print(f"AUC-ROC   : {roc_auc_score(y, proba):.3f}  (indicatif)")
    print("Matrice de confusion (lignes = vrai, colonnes = prédit) :")
    print("            prédit 0   prédit 1")
    cm = confusion_matrix(y, y_pred)
    print(f"vrai 0      {cm[0][0]:8d}   {cm[0][1]:8d}")
    print(f"vrai 1      {cm[1][0]:8d}   {cm[1][1]:8d}")


evaluer("ENTRAINEMENT", X_train_s, y_train)


# 5. Validation d'abord (contrôle : on doit retrouver F1 = 0,380)
evaluer("VALIDATION", X_val_s, y_val)

# 6. Test : à regarder UNE SEULE FOIS
evaluer("TEST", X_test_s, y_test)