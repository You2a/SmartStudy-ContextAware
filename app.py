import streamlit as st
import pandas as pd
from sklearn.tree import DecisionTreeClassifier, plot_tree
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
import matplotlib.pyplot as plt

st.set_page_config(
    page_title="SmartStudy | Assistant contextuel",
    page_icon="📚",
    layout="wide"
)

# ------------------------------------------------------------
# 1. Jeu de données pédagogique (exemples simulés)
# ------------------------------------------------------------
# Les exemples servent à démontrer le fonctionnement du modèle.
# Pour un vrai déploiement, il faudra collecter des données réelles
# avec le consentement des utilisateurs.
def create_training_data():
    rows = []
    for energy in range(1, 6):
        for workload in range(1, 6):
            for available in [15, 25, 40, 60, 90, 120]:
                for concentration in range(1, 6):
                    for urgency in range(1, 4):
                        # Règles de génération des exemples d'entraînement.
                        if energy <= 2:
                            service = "Pause courte"
                        elif concentration <= 2 and available >= 25:
                            service = "Pause puis reprise"
                        elif urgency == 3 and available <= 40:
                            service = "Révision prioritaire"
                        elif workload >= 4 and available >= 40:
                            service = "Plan de révision"
                        elif concentration >= 4 and available >= 25:
                            service = "Session de concentration"
                        else:
                            service = "Révision légère"

                        rows.append([
                            energy, workload, available,
                            concentration, urgency, service
                        ])

    return pd.DataFrame(
        rows,
        columns=[
            "energie", "charge", "temps_disponible",
            "concentration", "urgence", "service"
        ]
    )


@st.cache_resource
def train_model():
    data = create_training_data()
    X = data[[
        "energie", "charge", "temps_disponible",
        "concentration", "urgence"
    ]]
    y = data["service"]

    model = Pipeline([
        ("scaler", StandardScaler()),
        ("classifier", DecisionTreeClassifier(
            max_depth=6,
            random_state=42,
            class_weight="balanced"
        ))
    ])
    model.fit(X, y)
    return model


model = train_model()

# ------------------------------------------------------------
# 2. Interface
# ------------------------------------------------------------
st.title("📚 SmartStudy")
st.subheader("Assistant intelligent de révision sensible au contexte")
st.write(
    "SmartStudy analyse quelques informations déclarées par l'étudiant "
    "et recommande un service adapté, sans interrompre inutilement son travail."
)

with st.sidebar:
    st.header("⚙️ Préférences")
    notifications_enabled = st.toggle(
        "Autoriser les suggestions visibles", value=True
    )
    quiet_mode = st.toggle("Mode silencieux", value=False)
    st.caption(
        "Aucune notification système ou push n'est envoyée. "
        "Les suggestions apparaissent uniquement dans cette page."
    )

st.markdown("---")
st.header("1. Décrire le contexte actuel")

col1, col2 = st.columns(2)

with col1:
    energy = st.slider(
        "Niveau d'énergie", min_value=1, max_value=5, value=3,
        help="1 = très fatigué ; 5 = très énergique."
    )
    workload = st.slider(
        "Charge de travail", min_value=1, max_value=5, value=3,
        help="1 = faible ; 5 = très importante."
    )
    available = st.select_slider(
        "Temps disponible (minutes)",
        options=[15, 25, 40, 60, 90, 120],
        value=40
    )

with col2:
    concentration = st.slider(
        "Niveau de concentration", min_value=1, max_value=5, value=3,
        help="1 = très difficile de se concentrer ; 5 = très concentré."
    )
    urgency = st.selectbox(
        "Urgence d'une échéance",
        options=[1, 2, 3],
        format_func=lambda x: {
            1: "Faible — pas d'échéance proche",
            2: "Moyenne — échéance dans quelques jours",
            3: "Élevée — échéance très proche"
        }[x]
    )
    st.info("Les données sont saisies manuellement pour cette démonstration.")

# ------------------------------------------------------------
# 3. Prise en compte du contexte et prédiction IA
# ------------------------------------------------------------
if st.button("Analyser mon contexte", type="primary", use_container_width=True):
    input_data = pd.DataFrame([{
        "energie": energy,
        "charge": workload,
        "temps_disponible": available,
        "concentration": concentration,
        "urgence": urgency
    }])

    prediction = model.predict(input_data)[0]
    probabilities = model.predict_proba(input_data)[0]
    classes = model.named_steps["classifier"].classes_
    confidence = float(max(probabilities)) * 100

    st.session_state["prediction"] = prediction
    st.session_state["confidence"] = confidence
    st.session_state["context"] = input_data.iloc[0].to_dict()

# ------------------------------------------------------------
# 4. Adaptation et politique de notification non intrusive
# ------------------------------------------------------------
if "prediction" in st.session_state:
    st.markdown("---")
    st.header("2. Service recommandé")

    prediction = st.session_state["prediction"]
    confidence = st.session_state["confidence"]

    explanations = {
        "Pause courte": (
            "Le niveau d'énergie déclaré est faible. "
            "Une pause de 5 à 10 minutes peut aider avant de reprendre."
        ),
        "Pause puis reprise": (
            "La concentration déclarée est faible. "
            "Une courte pause, suivie d'une tâche simple, est proposée."
        ),
        "Révision prioritaire": (
            "L'échéance est urgente et le temps disponible est limité. "
            "Commence par la matière ou la tâche la plus importante."
        ),
        "Plan de révision": (
            "La charge de travail est élevée. "
            "Découpe le travail en petites tâches avec des priorités."
        ),
        "Session de concentration": (
            "Le niveau de concentration est bon. "
            "Une séance de travail sans interruption est recommandée."
        ),
        "Révision légère": (
            "Une séance courte et flexible semble adaptée à la situation."
        )
    }

    st.success(f"Suggestion de SmartStudy : **{prediction}**")
    st.write(explanations[prediction])
    st.caption(f"Confiance du modèle : {confidence:.1f} % (estimation du classifieur).")

    if not notifications_enabled:
        st.warning(
            "Suggestions désactivées dans les préférences. "
            "Le résultat reste consultable ici, mais aucune notification n'est affichée."
        )
    elif quiet_mode:
        st.info(
            "Mode silencieux activé : la recommandation est conservée dans la page, "
            "sans alerte visuelle supplémentaire."
        )
    else:
        st.toast("Votre recommandation est prête.", icon="📚")

    st.markdown("#### Contexte analysé")
    context_df = pd.DataFrame(
        [{"Information": k, "Valeur": v}
         for k, v in st.session_state["context"].items()]
    )
    st.dataframe(context_df, hide_index=True, use_container_width=True)

st.markdown("---")
st.header("3. Architecture et technologie IA")

st.markdown("""
**Architecture générale :**

1. **Interface utilisateur (Streamlit)** : l'étudiant renseigne son contexte.
2. **Module de collecte** : récupère les cinq variables saisies.
3. **Module de prétraitement** : met les variables à l'échelle.
4. **Moteur IA** : un arbre de décision entraîné avec Scikit-learn prédit le service.
5. **Module d'adaptation** : affiche la recommandation correspondant au contexte.
6. **Gestion des notifications** : respecte les préférences et le mode silencieux.
""")

with st.expander("Afficher le modèle d'arbre de décision"):
    classifier = model.named_steps["classifier"]
    feature_names = [
        "Énergie", "Charge de travail", "Temps disponible",
        "Concentration", "Urgence"
    ]
    fig, ax = plt.subplots(figsize=(18, 8))
    plot_tree(
        classifier,
        feature_names=feature_names,
        class_names=classifier.classes_,
        filled=True,
        rounded=True,
        fontsize=8,
        ax=ax
    )
    st.pyplot(fig)
    plt.close(fig)

st.caption(
    "Prototype pédagogique — les données d'entraînement sont simulées. "
    "Les recommandations ne constituent pas un diagnostic médical."
)
