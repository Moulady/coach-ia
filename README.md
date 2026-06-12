# 🏋️ FitCoach IA

Agent IA autonome jouant le rôle d'un coach sportif et nutritionnel personnel. Il génère des programmes d'entraînement et des plans de repas personnalisés, mémorise le profil de l'utilisateur, et répond aux questions fitness/nutrition en s'appuyant sur une base de connaissances (RAG).

## 👤 Membre du projet

- [Ton prénom et nom]

## 🎯 Thématique

Coach sportif et nutritionnel : l'agent aide l'utilisateur à définir son profil (âge, poids, taille, objectif, niveau), génère des programmes d'entraînement et des plans alimentaires adaptés, et répond à ses questions en s'appuyant sur une base de connaissances fitness/nutrition.

## 🛠️ Fonctionnalités techniques

- **Boucle agent** avec appels successifs au LLM (max 5 itérations) jusqu'à obtenir une réponse finale
- **3 outils** :
  - `save_user_profile(name, age, weight, height, goal, level)` : sauvegarde le profil utilisateur en mémoire
  - `generate_workout(goal, level, available_days)` : génère un programme d'entraînement personnalisé
  - `suggest_meal_plan(goal, diet)` : propose un plan de repas selon l'objectif et le régime alimentaire
- **Mémoire persistante** : le profil utilisateur et l'historique sont sauvegardés dans `memory.json` et rechargés à chaque démarrage
- **System prompt** définissant le rôle, les capacités et limites de l'agent (pas de conseils médicaux/diagnostics)
- **Interface web** (HTML/CSS/JS) pour discuter avec l'agent
- **Bonus RAG** : recherche par mots-clés dans `knowledge_base.txt` (guide nutrition/entraînement), injectée dans le prompt pour des réponses plus précises
- **Bonus Streaming** : les réponses s'affichent mot par mot en temps réel

## 📦 Installation

### 1. Cloner le projet

\`\`\`bash
git clone <url-du-repo>
cd coach-ia
\`\`\`

### 2. Créer l'environnement virtuel

\`\`\`bash
python3 -m venv venv
source venv/bin/activate  # Mac/Linux
\`\`\`

### 3. Installer les dépendances

\`\`\`bash
pip install -r requirements.txt
\`\`\`

### 4. Configurer la clé API

Créer un fichier `.env` à la racine avec :

\`\`\`
OPENAI_API_KEY=votre_clé_api
\`\`\`

## 🚀 Lancement

\`\`\`bash
python3 server.py
\`\`\`

Puis ouvrir un navigateur sur : [http://127.0.0.1:5000](http://127.0.0.1:5000)

## 📁 Structure du projet

\`\`\`
coach-ia/
├── agent.py            # Boucle agent + gestion des tools
├── tools.py            # Les 3 outils de l'agent
├── memory.py           # Gestion de la mémoire persistante
├── memory.json          # Données sauvegardées (profil, historique)
├── rag.py              # Recherche dans la base de connaissances (RAG)
├── knowledge_base.txt   # Base de connaissances fitness/nutrition
├── server.py           # Serveur Flask (routes /, /chat, /chat/stream, /reset)
├── static/
│   ├── index.html
│   ├── style.css
│   └── script.js
├── requirements.txt
└── .env                 # Clé API (non versionné)
\`\`\`

## 🧰 Outils implémentés

| Outil | Description |
|---|---|
| `save_user_profile` | Sauvegarde le profil de l'utilisateur (nom, âge, poids, taille, objectif, niveau) dans `memory.json` |
| `generate_workout` | Génère un programme d'entraînement adapté à l'objectif, au niveau et au nombre de jours disponibles |
| `suggest_meal_plan` | Propose un plan de repas selon l'objectif (perte de poids, prise de masse, endurance) et le régime alimentaire |