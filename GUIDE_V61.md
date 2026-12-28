# AI Recruteur Pro V80 · V61

Décompresser toute l’archive dans un dossier distinct. Sous Windows, utiliser Python 3.12 et ouvrir `lancer_controle.bat` pour le contrôle autonome ou `lancer.bat` pour l’application complète. Les scripts .sh servent sous Linux et macOS. Le premier lancement installe les dépendances. Les comptes existants restent dans le dossier de l’ancienne version.

## Parcours de démonstration

Choisir le dossier fictif du contrôle local ou charger `exemple_cv.txt`. Joindre `exemple_attestation.txt` et confirmer le rattachement. Deux fins différentes apparaissent pour la même mission. Les activités simultanées sont admises. Dans l’application complète, ouvrir le Profiler Prédictif, importer un CV et déplier son dossier. Relancer l’analyse après modification des pièces pour actualiser son rapport intégré.

## Recherche à la demande

Les rubriques compétences, outils, logiciels et techniques alimentent une liste de suggestions. Les données extraites peuvent contenir des erreurs. Relire les libellés, supprimer toute donnée personnelle ou confidentielle et sélectionner jusqu’à six expressions. On peut saisir un terme manquant, même en dehors d’une rubrique. Seuls les libellés choisis sont transmis à ESCO, Wikipédia et, pour les noms compatibles, PyPI. Aucun texte de page ne sert d’instruction à une IA. Contrôler le lien, la langue et le domaine avant de retenir un résultat. Un homonyme, une notion voisine ou un paquet ne démontrent pas ce que sait faire une personne.

Les références retenues sont enregistrées dans le dossier personnel de l’utilisateur système, dans .ai-recruteur-pro/vocabulaire.sqlite3. Ce fichier non chiffré est partagé par les sessions de ce même compte système. Le réserver aux termes génériques. La fonction Oublier permet de retirer une entrée. Après 90 jours, le programme demande une nouvelle vérification et suspend son usage automatique. Une référence ajoute le terme littéral au lexique, sans valider une compétence absente. Les termes non résolus restent à clarifier. La recherche dépend du réseau. Les sources et dates figurent dans les exports locaux.

Les consultations facultatives GitHub et SIREN sont déclenchées séparément. Le pseudo public ou le numéro SIREN est alors transmis au service concerné. Ni le registre ni un dépôt n’attestent un emploi ou une maîtrise. Les pièces complémentaires sont recoupées localement. Le Profiler historique peut envoyer les CV et tests à Claude lorsqu’il est activé. Ses hypothèses psychométriques restent non validées et ne permettent pas de diagnostiquer ou de conclure à une fraude. Une divergence justifie une question. Les rapports et leur historique contiennent des données personnelles à protéger.

## Scénarios de pratique

Dans la projection, saisir une ligne par objectif, par ordre de priorité. Estimer les besoins après un exercice initial.

    Python | 24 | Importer un fichier avec gestion des erreurs
    SQL | 18 | Réussir trois jointures sur des données nouvelles

La capacité hebdomadaire est la somme des heures accompagnées et des heures autonomes pondérées par le rendement supposé, multipliée par la disponibilité. À 5 heures par semaine dont une accompagnée, 80 % de disponibilité et 75 % de rendement autonome, on obtient 3,2 heures équivalentes. Les 42 heures ci-dessus demandent alors 92 jours calendaires sans délai initial. Tester ±25 % de charge donne 69 et 115 jours. Il s’agit d’hypothèses de planification. Aucune de ces dates ne garantit la maîtrise. Vérifier les résultats à J+30, 90, 180 et 365. Les heures de formation ne remplacent pas une mise en situation. Les pourcentages historiques produits par Claude restent indicatifs.


## Données et tests

Le fichier rome.csv provient des référentiels ROME de France Travail, édition v460, Licence Ouverte. Conversion en UTF-8 des quatre tables métier, appellation, compétence et savoir. 48 375 entrées, avec recoupements possibles. [Catalogue](https://www.data.gouv.fr/datasets/repertoire-operationnel-des-metiers-et-des-emplois-rome) et [miroir des fichiers utilisés](https://github.com/OdinCedric/Runic-ATS/tree/2e44544a92dc939d0d45fa1b2f476726a1676ff0). Les codes suggérés ne constituent pas une classification exhaustive.

Tests sans connexion après installation depuis le dossier sous Windows

    .venv\Scripts\python.exe -m unittest test_controle test_veille_projection
    .venv\Scripts\python.exe test_v59.py

Les tests synthétiques vérifient le comportement logiciel. Ils ne mesurent pas la performance prédictive en recrutement.

## V60 · Ce que l’on peut mesurer

Le graphe relie des mentions communes aux missions du CV délimitées par « Organisation | rôle | date ». Il couvre au plus sept lignes consécutives par mission, quarante missions par terme, trois paires par terme et soixante rapprochements. Vérifier les lignes et le sens des termes, notamment les homonymes. Des mentions dans deux missions ne prouvent aucun transfert. Les missions sans date, les tableaux et les mises en page complexes nécessitent une relecture. Les intitulés de rubriques chronologiques usuels sont exclus du contrôle des dates.

Tester la même tâche sur des cas nouveaux, avec critère de réussite fixé avant le test. Comparer les trois premiers et les trois derniers essais. À partir de six essais, si la différence absolue est inférieure à deux réussites, le modèle propose un intervalle central à 90 % sur le taux de réussite de la tâche (4 000 tirages, loi bêta de paramètres 1 + réussites et 1 + échecs). Cette règle de prudence ne démontre ni stabilité ni indépendance. Suivre séparément la répétition différée et le transfert. Aucun test ne donne de bonus automatique.

## Choix de la durée

Entrer les couples prévu | réalisé en heures, en ordre chronologique pour des tâches comparables. Après trois cas initiaux, comparer la charge brute, la médiane des ratios réel/prévu et la médiane des cinq derniers ratios. Dès trois erreurs comparables, une correction est admissible si son gain médian est positif, son gain total reste positif en retirant le meilleur écart et ses trois derniers écarts ont un gain cumulé positif. Retenir la plus petite erreur absolue moyenne admissible. Laisser la durée brute si le facteur sort de [0,25 ; 4], si l'écart à 1 ne dépasse pas le maximum entre 0,05 et la dispersion absolue médiane, ou si la sélection séquentielle a perdu sur ses cinq derniers essais cumulés (trois minimum). Seuils exploratoires. Les erreurs de sélection et du témoin portent sur les mêmes cas ultérieurs, chaque décision est prise avant de voir la durée réelle.

Les quantiles 10, 50 et 90 portent sur 5 000 scénarios simulés reproductibles, lois triangulaires indépendantes sur la charge et la disponibilité, bornées par les curseurs. Les autres hypothèses restent fixes. La sensibilité modifie une seule hypothèse à la fois. Si une capacité nulle est possible, les quantiles de durée sont suspendus. Les heures de pratique ne garantissent pas la validation d'un objectif.

## Reproduire les essais

    python -m unittest test_controle test_veille_projection test_v60
    python test_v59.py
    python benchmark_v60.py

Erreur absolue moyenne en heures, 100 séries synthétiques par famille et 19 prévisions séquentielles par série, graines 500 à 599. Le scénario de rupture passe d'un rapport réel/prévu de 1,5 à 0,8. Les observations d'une série sont liées. Aucune mesure de performance professionnelle réelle.

| Série | Brut | V59 | V60 |
|---|---:|---:|---:|
| Stable | 0,741 | 0,766 | 0,744 |
| Biais constant | 9,236 | 1,199 | 1,235 |
| Rupture | 5,388 | 6,831 | 2,845 |
| Valeur extrême isolée | 3,864 | 3,892 | 3,868 |
| Bruit | 3,243 | 3,350 | 3,271 |

Le calcul local est indépendant des anciens rapports IA. Les estimations historiques de personnalité ou de compatibilité affichées ailleurs dans le logiciel ne sont pas validées par ces essais.

## Transfert entre contextes

Dans le contrôle local ou le dossier du Profiler, importer le CV. Les deux épreuves sont indépendantes de la projection en heures. Les données saisies sont incluses dans les exports locaux HTML et JSON. Sauvegarder le rapport avant de quitter la session ou de changer de dossier. Il n’existe pas de réimport automatique des essais différés.

**Tester une méthode dans un domaine inédit.** Choisir deux contextes différents avec la personne. Le premier doit être familier. La nouveauté du deuxième est déclarée, jamais déduite d’un silence du CV. Faire résoudre les trois bilans avant de dévoiler les corrections. Le troisième cas exige une conversion de lots. Vérifier la justification et les aides reçues. Les nombres sont aléatoires, les variantes ne sont pas étalonnées. Ne pas comparer des candidats sur des variantes différentes. Cette tâche peut mobiliser une compétence arithmétique déjà acquise. Elle ne démontre ni causalité, ni potentiel général.

**Construire une épreuve métier sur mesure.** Partir d’une mention commune à deux missions ou d’une méthode au choix. Fixer un critère et quatre situations distinctes avant de relever les résultats. Exemple pour un diagnostic de panne, exiger une mesure qui distingue deux causes possibles. Passer d’une panne de convoyeur à un tri de colis, retirer un capteur dans le troisième cas puis proposer un exemple inédit quelques jours plus tard. Garder la dernière observation vide jusqu’à sa réalisation. Les observations et dates sont saisies par l’évaluateur. Une trace est obligatoire pour chaque observation. Vérifier que les situations sont comparables et que le contexte a réellement changé.

Aucune décision d’embauche ou note de personnalité n’est produite par ces épreuves. Les résultats du benchmark V60 ci-dessus concernent uniquement les durées. Les tests de V61 vérifient le calcul, les conditions d’abstention et les exports.

    python -m unittest test_controle test_veille_projection test_v60 test_v61
