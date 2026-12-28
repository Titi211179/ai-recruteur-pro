# AI Recruteur Pro V83

[![Télécharger V83 (ZIP)](https://img.shields.io/badge/Télécharger-V83%20ZIP-238636?style=for-the-badge)](https://github.com/Titi211179/ai-recruteur-pro/archive/refs/heads/main.zip)

[**Page officielle de téléchargement et installation**](https://titi211179.github.io/ai-recruteur-pro/) · [Télécharger directement le ZIP](https://github.com/Titi211179/ai-recruteur-pro/archive/refs/heads/main.zip)

**[Télécharger le rapport de Thierry Djebouri (HTML)](https://github.com/Titi211179/ai-recruteur-pro/raw/refs/heads/main/Profiler_Thierry_Djebouri_20261228.html)** · [Lire en ligne](https://titi211179.github.io/ai-recruteur-pro/Profiler_Thierry_Djebouri_20261228.html)

Exemple du Profiler prédictif du 28 décembre 2026. Les estimations reposent uniquement sur le CV.

**Gratuit et open source.** Créé par Thierry Djebouri en 4 semaines de codage avec Claude Opus.

Application Streamlit d'aide au recrutement : analyse de CV, comparaison avec une fiche de poste, préparation d'entretien et exports HTML. Interface en français.

## Nouveautés de la V83

- **Trajectoire du candidat** : compétences transversales, leur évolution (émergente, en hausse, stable, en recul) et pistes de métiers, calculées sur votre ordinateur, sans appel à l'IA.
- **Vitesse d'apprentissage inter-domaines** : indice expérimental, non validé. Un banc de mesure intégré permet de le tester sur vos propres CV.
- **Compétences prouvées** : chacune est rattachée à une phrase du CV. « Pas de pratique de Python » ne compte plus comme une compétence.
- **Rapport Profiler fiabilisé** : une réponse incomplète de l'IA ne bloque plus le rapport, les verdicts sont cohérents, et une panne de l'analyse du marché s'affiche au lieu d'être masquée par un score.
- **Années d'expérience** calculées sans compter deux fois les périodes qui se chevauchent.

## Fonctions

- Lecture de CV PDF et Word, avec OCR en option
- Analyse d'une fiche de poste et matching CV / poste
- NeuroProfiler : analyse lexicale locale, sans appel à une IA
- Profiler IA : analyse du texte par l'API Claude, avec votre propre clé
- Offres et données du marché : France Travail et Adzuna
- Gestion des comptes et des forfaits

Mode d'emploi : [Notice_AI_Recruteur_Pro_V83.html](Notice_AI_Recruteur_Pro_V83.html), à télécharger puis à ouvrir dans un navigateur.

## Ce que le programme apporte

AI Recruteur Pro ne se contente pas de trier des CV : il signale les points à vérifier, les explique et propose des scénarios pour le candidat et l'entreprise.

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
| **Candidat** | 0 à 12 mois | Métiers émergents accessibles et compétences à développer |
| **Candidat** | 12 à 36 mois | Métiers de demain et transformation nécessaire |
| **Entreprise** | 6 à 12 mois | Tendance d'embauche et projets créateurs de postes |
| **Entreprise** | 2 à 5 ans | Direction stratégique et opportunités pour ce candidat |
| **Les deux ensemble** | Moins de 1 an, 1 à 3 ans, plus de 3 ans | Compatibilité, frictions possibles et durée d'épanouissement estimée |

Ces scénarios sont des estimations pour préparer l'échange, pas des certitudes.

## Installation

Il faut [Python 3.12 ou plus récent](https://www.python.org/downloads/) et une [clé API Claude](https://platform.claude.com). La clé est facturée à l'usage par Anthropic ; le programme, lui, est gratuit.

1. Cliquez sur **Code**, puis **Download ZIP**, et décompressez le dossier.
2. Sur Windows, double-cliquez sur `lancer.bat`. Sur macOS ou Linux, tapez `sh lancer.sh`. La première installation prend quelques minutes.
3. Choisissez votre identifiant et votre mot de passe, puis acceptez les conditions d'utilisation.
4. Collez votre clé API Claude dans la barre de gauche, puis chargez vos CV.

Pour l'analyse CV Essentiel, la barre de gauche permet de choisir le modèle Claude. **Opus 5.6** est utilisé par défaut ; **Fable 5.2** est le plus puissant, mais aussi le plus cher. Le mode Profiler utilise Sonnet 5.6. Avec Opus 5.6 et Fable 5.2, Anthropic conserve les données 30 jours.

Sans clé API, l'algorithme local fonctionne, mais pas les analyses par l'IA. La clé n'est pas enregistrée : elle est redemandée à chaque nouvelle session.

Pour lire les CV scannés avec l'OCR local, installez aussi Tesseract et Poppler (facultatif).

## Coût et temps

| Analyse, par CV | Coût estimé | Temps estimé |
|---|---|---|
| Algorithme local, sans IA | 0 $ | Moins de 2 s |
| Analyse CV Essentiel (Opus 5.6) | 0,20 à 0,50 $ | 2 à 4 min |
| Profiler avec tous les modules | 0,30 à 0,90 $ | 4 à 10 min |

Estimations de décembre 2026, calculées et non mesurées. Faites un essai sur un seul CV avant d'en lancer beaucoup. [Détail et calcul pour 150 CV](https://titi211179.github.io/ai-recruteur-pro/).

## Réglages facultatifs

| Variable d'environnement | Usage |
|---|---|
| `FRANCE_TRAVAIL_CLIENT_ID`, `FRANCE_TRAVAIL_CLIENT_SECRET` | API France Travail |
| `ADZUNA_APP_ID`, `ADZUNA_APP_KEY` | API Adzuna |
| `INSEE_SIRENE_TOKEN` | API SIRENE |
| `AI_RECRUTEUR_ADMIN_USER`, `AI_RECRUTEUR_ADMIN_PASSWORD` | Compte créé automatiquement au premier lancement |

Le programme est prévu pour un usage sur votre ordinateur. Si vous l'installez sur un serveur, créez le compte par ces variables avant de l'ouvrir au public : sinon, le premier visiteur devient administrateur.

## Limites

- Les comptes sont enregistrés sur votre ordinateur, dans `comptes_locaux.json`, avec des mots de passe chiffrés de façon irréversible (hachés).
- Les CV analysés par l'IA sont envoyés à l'API d'Anthropic. Informez les candidats.
- N'utilisez jamais les indices HPI, TDAH, DYS, TSA ou l'origine pour choisir ou écarter une personne : c'est interdit par la loi dans de nombreux pays.
- Les profils psychométriques sont déduits du texte du CV. Ce sont des indications, pas un test validé : la décision doit rester humaine.
- Outil gratuit, fourni tel quel, sans garantie ni support. Les résultats sont des estimations automatiques, à vérifier : ni diagnostic, ni décision. La personne qui utilise l'outil est seule responsable des CV analysés, des résultats et de leur usage.

## Auteur et licence

Créé par **Thierry Djebouri** en 4 semaines de codage avec Claude Opus.

Logiciel libre, open source et gratuit, sous [licence MIT](LICENSE). Partout dans le monde, chacun peut le copier, l'utiliser, le modifier et le partager, en conservant la mention de l'auteur.
