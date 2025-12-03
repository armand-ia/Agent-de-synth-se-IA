import streamlit as st
import os
from dotenv import load_dotenv
from openai import OpenAI
import textwrap

# --- 1. Configuration et Initialisation ---
# La fonction de chargement de la clé doit être au début
load_dotenv() 

# Vérification de la clé API
if not os.getenv("OPENAI_API_KEY"):
    st.error("Erreur de configuration : La variable OPENAI_API_KEY n'est pas trouvée. Vérifiez votre fichier .env.")
    st.stop() # Arrête l'exécution si la clé n'est pas là

client = OpenAI()

# --- 2. Fonction de Résumé (Copiée de resumer_texte.py) ---

def generer_resume(texte_long: str, temperature: float) -> str:
    """
    Génère un résumé d'un texte donné en utilisant un LLM via l'API OpenAI.
    """
    
    # --- PROMPT ENGINEERING : Le rôle que nous allons expérimenter ---
    system_prompt = (
        "Vous êtes un assistant de synthèse professionnel et impartial. "
        "Votre tâche est de résumer fidèlement le texte fourni par l'utilisateur "
        "en conservant les points clés et les chiffres importants. "
        "Le résumé doit être concis (maximum 5 phrases)."
    )
    
    user_prompt = f"Veuillez me fournir un résumé concis du texte suivant : \n\nTEXTE :\n---\n{texte_long}"
    
    try:
        # APPEL API (Utilisation de la température passée par Streamlit)
        response = client.chat.completions.create(
            model="gpt-3.5-turbo", 
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=temperature 
        )
        
        # Affichage des tokens (optionnel, pour l'apprentissage)
        usage = response.usage
        st.sidebar.markdown("---")
        st.sidebar.markdown(f"**Consommation (Tokens):**")
        st.sidebar.write(f"Input: {usage.prompt_tokens}, Output: {usage.completion_tokens}")
        
        # Récupération du résumé
        resume = response.choices[0].message.content.strip()
        return resume
    
    except Exception as e:
        # Gérer l'erreur 429 (Quota insuffisant) si elle revient
        if "insufficient_quota" in str(e):
            return "ERREUR : Quota API insuffisant. Veuillez recharger votre compte OpenAI."
        else:
            return f"Une erreur s'est produite lors de l'appel à l'API : {e}"


# --- 3. INTERFACE STREAMLIT (Le Frontend) ---

st.set_page_config(page_title="Agent de Synthèse IA", layout="wide")
st.title("Agent de synthèse pour Portfolio")
st.markdown("Ceci est une **Preuve de Concept (PoC)** construite avec Streamlit et l'API OpenAI.")
st.markdown("---")

# Zone de Saisie du Texte
article_input = st.text_area(
    "Collez le texte long à analyser ici :", 
    height=400, 
    placeholder="Copiez ici un article, un rapport ou une documentation interne..."
)

# Zone d'Expérimentation dans la colonne latérale
st.sidebar.header("🛠️ Paramètres d'Expérimentation")

temp_slider = st.sidebar.slider(
    "Niveau de Créativité (Température)",
    min_value=0.0, max_value=1.0, value=0.3, step=0.05,
    help="Plus la valeur est proche de 1.0, plus le résumé sera créatif et libre (attention aux faits!)."
)

# Bouton de déclenchement
if st.button("Générer la Synthèse", use_container_width=True, type="primary"):
    if not article_input:
        st.warning("Veuillez coller un texte avant de générer le résumé.")
    else:
        # Utilisation d'un spinner pour l'attente
        with st.spinner('L\'IA est en cours de synthèse du document...'):
            resume_result = generer_resume(article_input, temp_slider)
        
        # Affichage du résultat
        st.subheader("✅ Résultat de la Synthèse :")
        st.info(resume_result)