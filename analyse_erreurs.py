import pandas as pd
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 20)

# 1. Chargement
X_train = pd.read_csv("outputs/splits/X_train_final.csv")
X_test = pd.read_csv("outputs/splits/X_test_final.csv")
y_train = pd.read_csv("outputs/splits/y_train.csv").squeeze()
y_test = pd.read_csv("outputs/splits/y_test.csv").squeeze()

# 2. Même modèle que evaluation.py
scaler = StandardScaler().fit(X_train)
modele = LogisticRegression(max_iter=1000, random_state=42, class_weight="balanced")
modele.fit(scaler.transform(X_train), y_train)

X_test_s = scaler.transform(X_test)
proba = modele.predict_proba(X_test_s)[:, 1]
y_pred = modele.predict(X_test_s)

# 3. Table de travail : une ligne par client du test
df = X_test.copy()
df["vrai"] = y_test.values
df["pred"] = y_pred
df["proba"] = proba
df["type"] = "VN"                                            # vrai négatif
df.loc[(df.vrai == 1) & (df.pred == 1), "type"] = "VP"       # incident détecté
df.loc[(df.vrai == 1) & (df.pred == 0), "type"] = "FN"       # incident raté
df.loc[(df.vrai == 0) & (df.pred == 1), "type"] = "FP"       # fausse alerte
print("=== Répartition des résultats ===")
print(df["type"].value_counts())

# 4. Colonnes 0/1 (variables encodées) et colonnes numériques
colonnes = list(X_test.columns)
binaires = [c for c in colonnes if set(X_test[c].dropna().unique()) <= {0, 1}]
numeriques = [c for c in colonnes if c not in binaires]


def stats(masque):
    sous = df[masque]
    nb_inc = int((sous.vrai == 1).sum())
    nb_detectes = int(((sous.vrai == 1) & (sous.pred == 1)).sum())
    return {
        "n_clients": len(sous),
        "n_incidents": nb_inc,
        "taux_incident": round(nb_inc / len(sous), 3) if len(sous) else None,
        "rappel": round(nb_detectes / nb_inc, 3) if nb_inc else None,
    }


# 5. Rappel par segment
lignes = []
for c in binaires:
    lignes.append({"segment": f"{c} = 1", **stats(df[c] == 1)})
for c in numeriques:
    try:
        tranches = pd.qcut(df[c], q=3, duplicates="drop")
    except ValueError:
        continue
    for t in tranches.cat.categories:
        lignes.append({"segment": f"{c} dans {t}", **stats(tranches == t)})

seg = pd.DataFrame(lignes)
seg = seg[seg.n_incidents >= 10].sort_values("rappel")
print("\n=== Rappel par segment (segments avec au moins 10 incidents), du plus faible au plus fort ===")
print(f"Rappel global : {stats(df.index == df.index)['rappel']}")
print(seg.to_string(index=False))

# 6. Profil moyen : incidents détectés (VP) contre incidents ratés (FN)
print("\n=== Moyenne des variables numériques : VP contre FN ===")
profil = df[df.type.isin(["VP", "FN"])].groupby("type")[numeriques].mean().T
print(profil.round(2).to_string())

# 7. Les 5 incidents ratés avec la probabilité la plus basse
print("\n=== 5 faux négatifs les plus 'sûrs' pour le modèle ===")
fn = df[df.type == "FN"].sort_values("proba").head(5)
print(fn[numeriques[:6] + ["proba"]].round(2).to_string())