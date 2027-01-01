# SmartStudy — Mini-application Context-Aware

## 1. Objectif
SmartStudy est un prototype d'assistant de révision sensible au contexte.
Il recommande un service adapté à la situation déclarée par l'étudiant.

## 2. Contexte traité
- Niveau d'énergie (1 à 5)
- Charge de travail (1 à 5)
- Temps disponible (15 à 120 minutes)
- Niveau de concentration (1 à 5)
- Urgence d'une échéance (faible, moyenne, élevée)

Les informations sont saisies volontairement par l'utilisateur. La version
présentée ne collecte pas de données en arrière-plan.

## 3. Prise en compte du contexte
Les valeurs sont récupérées depuis l'interface Streamlit, organisées dans un
tableau puis transmises au modèle de classification.

## 4. Adaptation et notifications
Le service recommandé peut être : pause courte, pause puis reprise,
révision prioritaire, plan de révision, session de concentration ou révision
légère. Les suggestions restent dans la page. L'utilisateur peut désactiver
les suggestions ou activer le mode silencieux. Il n'y a pas de notification
push dans ce prototype.

## 5. Architecture et IA
Interface Streamlit -> collecte du contexte -> prétraitement StandardScaler ->
DecisionTreeClassifier (Scikit-learn) -> service recommandé -> gestion
des préférences de notification.

### Limite importante
Le modèle est entraîné sur un jeu d'exemples simulés et des règles pédagogiques.
Le pourcentage affiché est la confiance du classifieur, pas une mesure de
précision validée sur des utilisateurs réels. Pour un système réel, il faudrait
constituer et évaluer un jeu de données représentatif, avec consentement.

## Installation sous Windows (PowerShell)

1. Installer Python 3.10 ou plus récent.
2. Ouvrir PowerShell dans le dossier du projet.
3. Créer l'environnement virtuel :
   ```powershell
   py -m venv .venv
   ```
4. Activer l'environnement :
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```
   Si PowerShell bloque l'activation, exécuter cette commande dans la session :
   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .\.venv\Scripts\Activate.ps1
   ```
5. Installer les bibliothèques :
   ```powershell
   python -m pip install --upgrade pip
   pip install -r requirements.txt
   ```
6. Lancer l'application :
   ```powershell
   streamlit run app.py
   ```
7. Le navigateur ouvre normalement `http://localhost:8501`.

## Démonstration rapide
- Cas A : énergie = 1, charge = 4, temps = 40, concentration = 3.
- Cas B : énergie = 4, charge = 5, temps = 60, concentration = 3,
  urgence = élevée.
- Cas C : énergie = 5, charge = 2, temps = 60, concentration = 5.

Tester ensuite les options « suggestions visibles » et « mode silencieux ».

## Captures d'écran utiles pour le rapport
1. Écran principal avec les variables de contexte.
2. Résultat de recommandation après analyse.
3. Préférences de notification / mode silencieux.
4. Arbre de décision affiché dans la section architecture.
