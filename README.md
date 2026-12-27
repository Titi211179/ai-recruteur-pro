# AI Recruteur Pro V80

Application Streamlit d'aide au recrutement : analyse de CV, comparaison avec une fiche de poste, préparation d'entretien et exports HTML. Interface en français.

## Fonctions

- Lecture de CV PDF et Word, avec OCR en option
- Analyse d'une fiche de poste et matching CV / poste
- NeuroProfiler : analyse lexicale locale, sans appel à une IA
- Profiler IA : analyse du texte par l'API Claude, avec votre propre clé
- Offres et données du marché : France Travail et Adzuna
- Gestion des comptes et des forfaits

Mode d'emploi : [Notice_AI_Recruteur_Pro_V80.html](Notice_AI_Recruteur_Pro_V80.html), à télécharger puis à ouvrir dans un navigateur.

## Ce que ce programme a de révolutionnaire

AI Recruteur Pro ne se contente pas de trier des CV : il les vérifie, les explique et projette l'avenir du candidat et de l'entreprise.

1. **Deux moteurs qui se contrôlent.** Un algorithme local, aux résultats reproductibles, et l'IA Claude analysent le même CV. Leur désaccord devient un signal : un point à creuser en entretien.
2. **Une IA qui se corrige.** Le programme compare ses conclusions au texte du CV. Si la concordance est inférieure à 80 %, il lance une correction, et il signale ou retire les compétences introuvables dans le CV.
3. **Des scénarios d'avenir.** Métiers émergents pour le candidat, tendance d'embauche de l'entreprise, durée d'épanouissement estimée du duo (détail ci-dessous).
4. **La détection des CV truqués.** Texte blanc, police minuscule, mots-clés cachés dans le PDF, compétences sans preuve, titres gonflés et tournures typiques de l'IA.
5. **PIPO, le détecteur d'exagération en 5 couches.** Vocabulaire flou, dates incohérentes, poste surdimensionné, style trop parfait. Il n'accuse pas : il propose des questions de vérification.
6. **Le crash test d'entretien.** Des questions sur mesure (véracité, mise en situation, motivation), avec la réponse attendue et les pièges courants.
7. **Le sparring du recruteur.** 12 questions, les angles morts du profil et un écran de décision qui se lit en quelques secondes.
8. **La fiche de poste passée au crible.** Elle est notée et améliorée avant même la lecture du premier CV.
9. **La compatibilité humaine.** Entre deux personnes selon 20 types de relations, et entre un candidat et une entreprise sur 6 dimensions.
10. **Le lien avec le marché réel.** Offres France Travail et Adzuna, entreprises susceptibles de recruter avec La Bonne Boîte, vérification des employeurs avec SIRENE (clés d'accès nécessaires).
11. **La lecture des CV difficiles.** Plusieurs méthodes se relaient, de l'extraction de texte à l'OCR, puis à la lecture directe du PDF par l'IA.
12. **Le contrôle des coûts.** Chaque utilisateur emploie sa propre clé API et choisit les modules à lancer. L'algorithme local fonctionne sans appel à l'IA.

## Prédictif par scénarios

AI Recruteur Pro croise un algorithme d'analyse de profil et l'IA pour construire des scénarios d'avenir, bornés dans le temps, pour le candidat et pour l'entreprise.

| | Horizon | Ce que montre le scénario |
|---|---|---|
| **Candidat** | 2025-2027 | Métiers émergents accessibles et compétences à développer |
| **Candidat** | 2028-2030 | Métiers de demain et transformation nécessaire |
| **Entreprise** | 6 à 12 mois | Tendance d'embauche et projets créateurs de postes |
| **Entreprise** | 2 à 5 ans | Direction stratégique et opportunités pour ce candidat |
| **Les deux ensemble** | Moins de 1 an, 1 à 3 ans, plus de 3 ans | Compatibilité, frictions possibles et durée d'épanouissement estimée |

Ces scénarios sont des estimations pour préparer l'échange, pas des certitudes.

## Installation (Windows, PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
$env:AI_RECRUTEUR_ADMIN_PASSWORD = "choisissez-un-mot-de-passe"
.venv\Scripts\python -m streamlit run AI-Recruteur-Pro-v80-full_V47C.py
```

Le compte administrateur s'appelle `Thierry Djebouri`. Sans `AI_RECRUTEUR_ADMIN_PASSWORD`, un mot de passe aléatoire est tiré et la connexion est impossible.

La clé API Anthropic se saisit dans l'application. L'OCR demande en plus Tesseract et Poppler.

## Variables d'environnement

| Variable | Usage |
|---|---|
| `AI_RECRUTEUR_ADMIN_PASSWORD` | Mot de passe administrateur (nécessaire) |
| `FRANCE_TRAVAIL_CLIENT_ID`, `FRANCE_TRAVAIL_CLIENT_SECRET` | API France Travail |
| `ADZUNA_APP_ID`, `ADZUNA_APP_KEY` | API Adzuna |
| `INSEE_SIRENE_TOKEN` | API SIRENE |

## Limites

- Les comptes créés dans le panneau d'administration ne sont gardés que pendant la session.
- Les profils psychométriques sont déduits du texte du CV. Ce sont des indications, pas un test validé : la décision doit rester humaine.
- Les CV sont des données personnelles (RGPD). En Europe, l'IA de recrutement relève des systèmes à haut risque de l'AI Act.

## Droits

© 2024-2026 Thierry Djebouri, TDJ Solutions. Tous droits réservés. La publication du code n'accorde aucune licence d'utilisation, de copie ou de modification.
