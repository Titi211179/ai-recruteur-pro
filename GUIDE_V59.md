# AI Recruteur Pro V80 · V59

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

On peut saisir des couples heures prévues | heures réellement consommées du plus ancien au plus récent pour des exercices comparables. Après trois observations initiales, chaque prévision est corrigée en utilisant uniquement les rapports réel/prévu antérieurs. Si au moins trois comparaisons montrent en moyenne une erreur absolue plus faible, la médiane des rapports est appliquée aux nouvelles charges. Sinon le facteur reste à 1. Ce contrôle interne ne garantit aucun gain sur de futurs dossiers. Conserver un jeu indépendant avant de juger les performances.

## Données et tests

Le fichier rome.csv provient des référentiels ROME de France Travail, édition v460, Licence Ouverte. Conversion en UTF-8 des quatre tables métier, appellation, compétence et savoir. 48 375 entrées, avec recoupements possibles. [Catalogue](https://www.data.gouv.fr/datasets/repertoire-operationnel-des-metiers-et-des-emplois-rome) et [miroir des fichiers utilisés](https://github.com/OdinCedric/Runic-ATS/tree/2e44544a92dc939d0d45fa1b2f476726a1676ff0). Les codes suggérés ne constituent pas une classification exhaustive.

Tests sans connexion après installation depuis le dossier sous Windows

    .venv\Scripts\python.exe -m unittest test_controle test_veille_projection
    .venv\Scripts\python.exe test_v59.py

Les tests synthétiques vérifient le comportement logiciel. Ils ne mesurent pas la performance prédictive en recrutement.
