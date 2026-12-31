# Recenser les Applications pré-GitOps

Depuis la racine du dépôt, avec Python 3 et kubectl connecté au cluster qui héberge Argo CD, lancer la commande suivante.

```sh
./admin-tools/pre-gitops/inventory.py
```

Le script interroge le namespace `dso-argocd` du contexte courant. Il affiche les Applications par projet Console, puis les cas à vérifier hors décompte. Chaque ligne indique l'environnement, le dépôt, l'Application et la destination. Par défaut, il interroge uniquement Argo CD.

```sh
# Choisir un contexte et un namespace sans changer la configuration courante
./admin-tools/pre-gitops/inventory.py --context mon-contexte -n dso-argocd --json

# Tester le pilote uniquement
./admin-tools/pre-gitops/inventory.py --kubeconfig ~/console-hp-kubeconfig.yaml -l dso/project.slug=pregitops

# Relire un export local
./admin-tools/pre-gitops/inventory.py --stdin < applications.json
```

Pour un inventaire complet, omettre `-l`. Certaines anciennes Applications n'ont pas de label `dso/project.slug`. Répéter la commande pour chaque instance Argo CD.

## Évaluer une zone en réseau isolé

Copier le répertoire `pre-gitops` entier. Les commandes suivantes s'exécutent depuis ce répertoire avec Python 3.10 ou plus récent et kubectl. Elles ne téléchargent rien et n'écrivent dans aucun service. Conserver les rapports dans la zone. Ils contiennent les identifiants, les noms de ressources, les chemins Git et les dépendances des projets.

### Premier passage sur tous les projets

Choisir le contexte Argo CD et une zone. Adapter `default` et les namespaces à l'installation. La commande lit les Applications et AppProjects du contexte courant. Un rapport HTML existant ne contient pas les sources nécessaires. Refaire la collecte pour produire le JSON.

```sh
umask 077
run=$(mktemp -d)
./inventory.py --zone default --console-namespace dso-console \
  --html "$run/inventory.html" --export "$run/inventory.json"
./analyse-migration.py --inventory "$run/inventory.json" --all --output "$run/reports"
echo "$run/reports/migration-overview.html"
```

Si le backend Console est ailleurs ou inaccessible, remplacer `--console-namespace dso-console` par `--console-version VERSION` ou omettre l'option. La lecture automatique utilise le label de version du Deployment `dso-cpn-console-backend`. Les révisions de dso-env et dso-ns proviennent des Applications. Refaire la collecte pour chaque zone ou instance Argo CD. Éviter les sélecteurs, qui peuvent masquer un parent.

L'option `--verify-namespaces "NOM_DESTINATION=/chemin/kubeconfig"` de l'inventaire vérifie aussi la phase et les labels sur un cluster applicatif. La répéter pour chaque destination concernée. Sans elle, la phase reste à confirmer.

Le fichier `inventory.json` suit le format `socle.pre-gitops/v1`. Il conserve les projets, les Applications, les noms des AppProjects, leurs liens, les révisions, les chemins de valeurs ordonnés et les options de synchronisation. Les URL sont remplacées par leur empreinte pour le rapprochement. L'export signale la présence des valeurs et paramètres Helm sans copier leur contenu. `--json` reste la sortie historique des seules candidates.

### Rapprocher Argo CD et la base Console

Pour analyser un inventaire existant de la zone `s1`, lancer ces commandes depuis le répertoire des scripts. Utiliser le contexte du cluster qui héberge la base Console. Remplacer l’URL par celle du groupe GitLab public qui contient les projets, sans le slug du projet. Par exemple, pour `https://git.example.invalid/projects/demo/chart.git`, le groupe parent est `https://git.example.invalid/projects`.

```sh
umask 077
./export-console.py --zone s1 --gitlab-group-root https://git.example.invalid/projects \
  --output console.json
./analyse-migration.py --all --inventory dso-prod.json --console console.json \
  --output revue-console
```

Ouvrir `revue-console/migration-overview.html`. Le rapport indique le mode de chaque projet et recense ses Applications GitOps, même sans Application directe. Dans `applications.html`, filtrer les Applications directes par mode Console. Comparer les dates de collecte. Si les dépôts, les environnements ou les déploiements ont changé, refaire l’inventaire Argo CD.

- **GitOps par dépôt d’infrastructure**. Sans déploiement dans la zone, la Console utilise les dépôts `isInfra` du projet pour chaque environnement. Le contrôle compare l’empreinte Git, le chemin, la révision et les fichiers de valeurs dans l’ordre après substitution de `<env>`. Le premier déploiement change le mode de tout le projet dans cette zone. Recenser les Applications à conserver avant toute création.
- **Déploiements Console**. Une fiche qui référence le même environnement et le même dépôt indique un risque de doublon. Vérifier les sources et le rendu.
- **Aucun dépôt infra ni déploiement**. Une racine et un namespace GitOps peuvent exister sans que la Console génère une Application métier.
- **Mode à confirmer**. Vérifier la zone, le namespace Argo CD, le slug et les UUID. Sans `--gitlab-group-root`, les UUID permettent de repérer des fiches, mais le contrôle de l’URL reste en attente.

Par défaut, l’export couvre les projets qui ont au moins un environnement dans la zone. Ajouter `--project pregitops` pour limiter la lecture à un projet. Le script cherche le primaire CloudNativePG de `pg-cluster-console` dans `dso-console`, puis exécute psql dans le conteneur postgres avec le rôle postgres. Il faut pouvoir lister les pods et utiliser `pods/exec`. Adapter `--context`, `--kubeconfig`, `--namespace`, `--cluster` ou fournir directement `--pod`. Si Argo CD utilise un autre namespace que `dso-argocd`, préciser `--argo-namespace`.

Pour utiliser un compte de lecture dédié, lancer `./export-console.py --local --zone s1 --database dso-console-db` avec psql local configuré via libpq. Le compte doit pouvoir lire les tables citées dans [console.psql](console.psql). Les deux modes exigent les tables Deployment et DeploymentSource. Une erreur de requête interrompt l’export. La transaction est en lecture seule et finit par `ROLLBACK`.

Conserver `console.json` dans la zone. Le fichier contient les UUID, noms, chemins, révisions et références de fichiers de valeurs. Il exclut les comptes, les secrets de connexion et le contenu des fichiers Helm. Le script calcule les empreintes des URL localement. Choisir un nouveau nom à chaque export.

### Rejouer un inventaire v1 sans revenir sur le cluster

Depuis le répertoire des scripts, les deux commandes suivantes lisent le même export. La première régénère l’inventaire interactif. La seconde recalcule les rapprochements même avec un ancien export qui ne les contient pas. Aucune des deux ne lance kubectl.

```sh
./inventory.py --from-export inventory.json --html revue.html --export revue.json
./analyse-migration.py --inventory inventory.json --all --output revue-projets
```

Ouvrir `revue-projets/applications.html` pour filtrer les Applications directes par projet, par environnement ou par résultat. Le fichier `applications.json` contient les paires et les identités communes. La relecture conserve la date de collecte. Elle récupère aussi les racines sans label de type quand le propriétaire est `ApplicationSet/dso-appset`, l’AppProject est `dso-project` et la source utilise `charts/dso-env`.

| Résultat | Ce que montre l’export |
| --- | --- |
| `candidate` | L’Application déclare des ressources sans correspondance GitOps identifiée dans cet environnement. Vérifier la Console et l’usage avant de proposer une création. |
| `empty` | Aucun équivalent repéré et aucune identité exploitable. Confirmer l’usage avec le projet. |
| `strong` | Une Application enfant suivie vise la même destination avec les mêmes identifiants d’environnement et de dépôt, sources visibles, révisions et identités de ressources. Les politiques et l’état de synchronisation sont à vérifier séparément. |
| `divergent` | Une Application du même dépôt vise la même destination, mais les informations divergent ou manquent. |
| `other-destination` | Le dépôt correspond mais la destination ne concorde pas. Vérifier les deux namespaces avant toute opération. |
| `ambiguous` | Plusieurs correspondances, chevauchement sans dépôt identifié, périmètre filtré ou indices insuffisants. |

La recherche utilise l’identifiant du dépôt ou l’empreinte de l’URL d’une source productrice dans le même projet et environnement. Les valeurs intégrées sont masquées et empêchent un rapprochement fort. Les chevauchements sont recherchés entre toutes les Applications, même hors projet. Le script compare le cluster, le namespace effectif, le groupe API, le type et le nom de chaque ressource hors hooks.

Un projet mixte peut contenir des environnements sans racine visible. Une racine manquante, des ressources communes ou un dépôt déjà géré imposent une revue avant toute proposition automatique. Pour confirmer les fiches Console, rejouer la seconde commande avec `--console console.json` et un nouveau dossier. Chaque entrée de `deployments` doit fournir `environmentId` et `deploymentSources[].repositoryId`. Le champ `console` vaut `existing` pour une correspondance environnement et dépôt, `absent` si la liste fournie ne contient aucune correspondance et `unknown` si elle est absente ou incomplète. Une correspondance sur le dépôt ne garantit pas que le chemin et les valeurs conviennent.

### Lire les résultats

Ouvrir `migration-overview.html` avec le dossier `projects` à côté. Le bilan JSON compte les projets touchés par chaque constat. Une fiche par projet contient le plan de travail en français, les observations JSON et les différences de rendu. Utiliser un nouveau répertoire de résultats à chaque exécution pour ne jamais récupérer une ancienne proposition.

| Classement | Suite à donner |
| --- | --- |
| `no-direct-app` | Aucune Application directe détectée. Vérifier les cas hors décompte et les éventuels filtres. |
| `blocked` | Le modèle de déploiement étudié ne reproduit pas la configuration telle quelle. Examiner le motif et confirmer la capacité de la version installée. |
| `assisted` | Une adaptation est nécessaire, par exemple externaliser les valeurs Helm. La faisabilité reste à confirmer. |
| `undetermined` | Des preuves manquent sans incompatibilité déjà identifiée. |
| `automatable` | Les contrôles et les validations déclarées permettent de proposer des données de déploiement à relire. |

Un blocage prime sur l'accompagnement, qui prime sur les preuves manquantes. Lire tous les constats. Le modèle évalué est celui de Console au commit `106a1cf3`. La détection de version ne prouve pas qu'une installation possède le même contrat. Aucun appel de création, de synchronisation ou de modification n'existe dans ces outils.

### Compléter les preuves locales

```sh
./analyse-migration.py --inventory "$run/inventory.json" --project monprojet \
  --console console.json --evidence preuves.json --output "$run/revue"
```

- `--console` accepte un projet au format [project.json](fixtures/project.json), une liste de projets ou un objet avec une clé `projects`. Utiliser les UUID réels, la zone, le namespace Argo CD, le groupe GitLab et tous les environnements de cette zone avec leur champ booléen `autosync`. Renseigner `deployments` à partir de la Console. Une liste vide signifie que l'absence de déploiements a été vérifiée. Seul `export-console.py` interroge la base.
- `--evidence` accepte [le format de comparaison](fixtures/evidence.json). Sous `applications[NOM_ACTUEL]`, fournir `targetApplication` issue du générateur GitOps installé, `current` et `target` (tableaux de manifestes). Utiliser `deploymentName` si le nom du dépôt ne convient pas, et `restoreTested` pour une restauration effectivement vérifiée. Ne pas transférer ces fichiers vers une autre zone.
- `--resources UUID_ENV ressources.json` accepte la sortie de `kubectl -n NAMESPACE get resourcequota,pvc -o json` depuis le cluster applicatif. Répéter par environnement. Indiquer le surcoût prévu dans `extra[UUID_ENV][NOM_QUOTA]` du fichier de preuves. Sinon fournir directement `quotas[UUID_ENV]` et `claims[UUID_ENV]` (liste de PVC avec `name`, `uid`, `volume`, vide si aucun après vérification). Le calcul de capacité utilise le module Python `kubernetes` du Socle. Sans lui le calcul reste à faire.
- Sous `projects[UUID_PROJET]` du fichier de preuves, les validations humaines sont `versionsVerified`, `zoneReviewed`, `ownershipTested`, `rollbackTested` et `claimsReviewed` si des PVC existent. Ne déclarer `true` qu'après vérification de la preuve correspondante. Ces attestations ne remplacent pas les différences de rendu ni le rapprochement des sources. Refaire les validations après tout changement de configuration.

Le fichier `proposed-deployments.json` apparaît uniquement si tout le projet passe les contrôles. Les propositions restent soumises à validation. Le premier déploiement peut changer la réconciliation pour toute la zone du projet. Aucun plan ne sélectionne une stratégie ni n'autorise une bascule.

### Simuler le nommage sans exporter les valeurs Helm

Pour un chart Git local, utiliser Git, Helm et PyYAML déjà installés. Fournir l'Application originale sur l'entrée standard juste après l'inventaire. Le contrôle de génération empêche de mélanger deux instantanés. Si la génération change, refaire les deux lectures consécutivement.

```sh
app=pregitops-dev-todo-6293
kubectl -n dso-argocd get applications.argoproj.io "$app" -o json |
  ./analyse-migration.py --inventory "$run/inventory.json" --project pregitops \
    --console console.json --applications - --kube-version 1.33.0 \
    --helm "$app" "$depot" pregitops-dev-6293-todo-2fae \
    --fullname-override "$app" pregitops-dev-todo-6293-todo-example-app \
    --output "$run/simulation"
```

Le nom de release et la valeur de `fullnameOverride` dans cet exemple concernent uniquement le pilote. Pour plusieurs Applications, passer une liste JSON à `--applications`, utiliser `--all` et répéter `--helm`. Pour un dépôt externe ajouter `--values-repo APP DÉPÔT`. Cette simulation isole le nommage. Faire une seconde analyse avec les rendus complets du modèle cible pour juger de l'équivalence.

## Générer un rapport HTML interactif

Depuis la racine du dépôt, choisir le kubeconfig du cluster qui héberge Argo CD. Le rapport reste sur la machine locale. La commande remplace le fichier HTML indiqué.

```sh
./admin-tools/pre-gitops/inventory.py \
  --kubeconfig "$HOME/cpin-console-prod-kubeconfig.yaml" \
  --html "$HOME/cpin-prod.html"
```

Ouvrir le fichier dans un navigateur. La recherche porte sur les projets, les Applications, les namespaces et les clusters. Le filtre permet d'isoler les projets mixtes ou les erreurs de synchronisation. Les sections se déplient pour montrer les Applications et leurs AppProjects.

Le mode HTML lit les Applications et les AppProjects du namespace Argo CD. Il inclut les projets entièrement gérés par GitOps. Conserver `inventory_report.py` et `inventory.template.html` à côté du script. Le fichier produit fonctionne seul, hors ligne.

Pour vérifier aussi la phase des namespaces, leurs identifiants Console et leur suivi Argo CD, ajouter `--verify-namespaces` pour chaque cluster applicatif autorisé. À gauche du signe égal, utiliser le nom exact de la destination Argo CD. À droite, fournir le kubeconfig dont le contexte courant correspond à cette destination.

```sh
./admin-tools/pre-gitops/inventory.py \
  --kubeconfig "$HOME/console-hp-kubeconfig.yaml" \
  --verify-namespaces "cpin-app-hp=$HOME/cpin-app-hp-kubeconfig.yaml" \
  --html "$HOME/cpin-hp.html"
```

Sans cette option, le rapport indique `Not checked` pour la vérification Kubernetes et conserve le statut de synchronisation fourni par Argo CD. En cas d'échec de kubectl, le script s'arrête avant de remplacer le rapport. Pour relire un export, utiliser `--stdin --html rapport.html` avec une liste d'Applications et d'AppProjects d'un seul namespace.

## Reconnaître une Application directe

L'ancien plugin Argo CD de la Console créait ou mettait à jour les Applications via l'API Kubernetes. Voir `plugins/argocd/src/applications.ts` dans le dépôt Console avant la suppression du générateur au commit `95cc2803`.

Le script retient les Applications marquées `app.kubernetes.io/managed-by=dso-console` avec `dso/project.id`, `dso/project.slug` ou `dso/project` pour le nom, `dso/environment` et `dso/repository`. L'identifiant de projet sert au regroupement. Quand il manque, le script regroupe les anciennes Applications par organisation et nom de projet si les deux labels sont présents. Les premiers formats ne renseignaient pas toujours les identifiants de dépôt et d'environnement.

Le script exclut les types `dso/type` connus de GitOps (`root`, `infrastructure`, `app`), les Applications avec propriétaire Kubernetes et celles portant une annotation `argocd.argoproj.io/tracking-id` renseignée. Il signale les labels incomplets, les types inconnus et les suppressions en cours. Une Application sans marqueur Console identifiable échappe au recensement. Vérifier les résultats si Argo CD utilise un suivi par labels seuls.

## Repérer les dépendances Argo CD

```sh
./admin-tools/pre-gitops/inventory.py --dependencies
```

Cette option ajoute la lecture des AppProjects. Utiliser un seul namespace Argo CD par inventaire. Éviter les filtres par projet pour cette recherche, car les racines et les AppProjects partagés ne portent pas toujours les mêmes labels que leurs enfants. Avec `--stdin`, fournir une liste qui contient les Applications et les AppProjects.

Avant GitOps, le plugin Console créait directement un AppProject par environnement et une Application par dépôt d'infrastructure dans cet environnement. Le code historique se trouve dans [functions.ts avant la génération des valeurs GitOps](https://github.com/cloud-pi-native/console/blob/f9e9ecbe1424fc41f2ef106318745666dd615685/plugins/argocd/src/functions.ts#L18-L91). Une racine GitOps et des Applications directes peuvent aujourd'hui coexister dans le même environnement.

Pour chaque projet candidat, lire les liens dans `dependencies`. Le sens du lien dépend de sa source.

| Lien | Preuve |
| --- | --- |
| `owns` | Le champ `ownerReferences` désigne une Application ou un ApplicationSet propriétaire. |
| `manages` | L'annotation de suivi désigne le parent ou son état Argo CD recense la ressource locale. |
| `uses` | L'Application référence un AppProject dans `spec.project`. Plusieurs Applications peuvent l'utiliser. |

Un AppProject partagé ne prouve aucune relation parent-enfant. Un nom terminé par `-root` ne suffit pas non plus. Le script signale hors décompte les candidates qu'un parent local déclare dans son état sans annotation de suivi sur l'enfant. Vérifier la fraîcheur de cet état avant toute décision.

Le rapport indique les ressources hors inventaire. Les ApplicationSets sont identifiés par référence, sans lecture de leurs spécifications. La recherche dans `status.resources` se limite au cluster local identifié par `in-cluster` ou `https://kubernetes.default.svc` et au namespace Argo CD interrogé. Elle ne déduit aucun ordre de démarrage entre les charges applicatives.

## Vérifier le namespace de destination

La Console calcule le nom à partir des UUID de l'environnement puis du projet, encodés en base 36 sans remplissage et séparés par `--`. Le chart `dso-ns` déclare un Namespace de ce nom. Si l'Application vise encore un ancien nom, la synchronisation peut créer un second namespace. Elle ne transfère ni les ressources ni les données de l'ancien.

L'inventaire compare `spec.destination.namespace` à ce calcul. Le champ JSON `namespaceCheck.naming` distingue quatre cas.

| Résultat | Interprétation |
| --- | --- |
| `conformant` | Le nom correspond aux deux UUID. |
| `legacy` | Le nom suit l'ancien format organisation, projet, environnement et empreinte de quatre caractères. |
| `mismatch` | Le nom diffère du calcul et le format historique reste à confirmer. |
| `unknown` | Il manque une destination ou des UUID valides pour conclure. |

Le champ `namespaceCheck.infrastructure` compare séparément la destination de l'Application GitOps de type `infrastructure` pour ce projet et cet environnement. Si l'Application directe ne porte pas l'UUID de l'environnement, le script utilise celui de l'infrastructure uniquement en cas de correspondance unique sur le même cluster.

`synced` indique qu'Argo CD signale le Namespace comme synchronisé dans cette Application. `sameDestination` indique seulement que les destinations concordent. `missing` signifie que l'inventaire ne contient aucune infrastructure correspondante, notamment si un filtre l'a exclue. Seule l'option `--verify-namespaces` interroge le cluster applicatif.

En cas d'écart, comparer le namespace utilisé et les cibles indiquées dans `expected` et `infrastructureNamespace`. Localiser les charges et les PVC avant toute décision de migration.

## Analyse détaillée sur fichiers

Le premier déploiement enregistré dans la Console peut changer la réconciliation de toute la zone du projet. Fournir l'inventaire de tous ses environnements, même pour étudier une seule Application.

Depuis la racine du dépôt, avec l'environnement Python du Socle (PyYAML et kubernetes), lancer l'exemple fictif.

```sh
tool=admin-tools/pre-gitops
.venv/bin/python "$tool/analyse.py" --platform test \
  --project "$tool/fixtures/project.json" \
  --inventory "$tool/fixtures/inventory.json" \
  --evidence "$tool/fixtures/evidence.json" --format md
.venv/bin/python -B -m unittest discover -s "$tool"
```

Sans `--format md`, la sortie standard contient le plan JSON. Le code de sortie zéro indique que l'analyse a abouti. Lire les alertes de la zone, de chaque environnement et de chaque Application. Le plan garde `canApply: false` et `selectedStrategy: null`.

### Préparer les entrées

`analyse.py` travaille sur les fichiers fournis. Conserver les exports hors du dépôt. Retirer les secrets avant analyse, y compris dans les chemins et les révisions. Le rapport cite les identifiants, les chemins et les noms de ressources. Il omet les URL des dépôts, les valeurs Helm et le contenu des manifestes.

- `--project` décrit un projet Console dans une zone. Voir [project.json](fixtures/project.json). Le rapprochement exige l'URL exacte du dépôt, donnée par `repoURL` ou construite avec `gitlabGroup`, le nom interne et le suffixe `.git`.
- `--inventory` contient les Applications Argo CD sous `items`. Conserver les labels, annotations de suivi, propriétaires, spécifications et révisions synchronisées. Voir [inventory.json](fixtures/inventory.json).
- `--baseline` accepte un tableau JSON des Applications initiales avec `name`, `project`, `sameSpec`, `tracking`, `sync`, `health` et `operation`. L'exporteur établit `sameSpec` en comparant la spécification initiale à celle de l'inventaire.
- `--resources` accepte un tableau JSON de ressources initiales avec `kind`, `namespace` et `tracking` issu de l'annotation Argo CD. Un PVC sans namespace demande une vérification manuelle de son rattachement.
- `--evidence` complète l'analyse avec [les quotas et les rendus](fixtures/evidence.json). Pour chaque identifiant d'environnement, fournir les relevés de quota avec `hard`, `used` et le besoin supplémentaire estimé `extra` dans les unités Kubernetes. Le script compare chaque besoin à la marge disponible. Vérifier séparément les contraintes de placement et les LimitRanges.

### Comparer deux rendus

Pour chaque nom d'Application actuelle, `applications` peut contenir l'Application Argo CD simulée dans `targetApplication` et deux tableaux de manifestes dans `current` et `target`. Pour lire deux sorties YAML de Helm à la place de ces tableaux, ajouter `--renders NOM actuel.yaml cible.yaml`. Répéter cette option pour chaque Application.

Pour mesurer l'effet du nom, garder les mêmes révisions résolues, le même namespace, les mêmes versions de Helm et Kubernetes et les mêmes valeurs dans le même ordre. Refaire l'analyse avec la configuration cible complète. Les écarts de politique et de sources proviennent de `targetApplication`, indépendamment des manifestes fournis. Le script ne vérifie pas leur provenance.

La comparaison utilise le groupe API, le type, le namespace et le nom. Elle suppose que les ressources sans namespace appartiennent à celui de la destination. Examiner séparément les ressources de portée cluster et les hooks. Une identité conservée peut cacher un changement de sélecteur. Vérifier aussi les volumes créés par les opérateurs et la restauration des données.

### Simuler le nommage avec Helm hors ligne

Avec Git et Helm dans le PATH, fournir la racine du dépôt local du chart, le nom de release à tester et la version Kubernetes. L'exemple reprend le nommage étudié sur le pilote. Les chemins désignent des exports locaux et un dépôt déjà téléchargé.

```sh
app=pregitops-dev-todo-6293
.venv/bin/python admin-tools/pre-gitops/analyse.py --platform cpin-hp \
  --project "$exports/hp.json" --inventory "$exports/hp-inventory.json" \
  --baseline "$exports/baseline-apps.json" --resources "$exports/baseline-resources.json" \
  --helm "$app" "$depot" pregitops-dev-6293-todo-2fae --kube-version 1.33.0 \
  --fullname-override "$app" pregitops-dev-todo-6293-todo-example-app --format md
```

Le script lance `helm template` avec le nom de release actuel, puis le nom cible. L'option `--fullname-override` ajoute un troisième rendu avec le nom cible et la valeur indiquée. Comparer les deux simulations au rendu actuel. Le tableau compte les sélecteurs uniquement pour les identités conservées. Les hooks figurent à part.

Le commit local doit correspondre à la révision synchronisée ou, à défaut, au SHA complet demandé. Le script refuse les modifications locales dans le chart ou les fichiers de valeurs. Les dépendances du chart doivent déjà être présentes et versionnées. Aucun dépôt distant ni cluster n'est interrogé.

Pour une source externe de valeurs, ajouter `--values-repo "$app" "$depot_valeurs"`. Helm reçoit les fichiers dans l'ordre de `valueFiles`, puis les valeurs intégrées sur l'entrée standard. `valuesObject` prime sur `values`. Pour plusieurs sources de manifestes, des paramètres Helm ou d'autres options non reproduites, utiliser `--renders`.

Le nom cible est une hypothèse fournie par l'équipe. Cette simulation conserve la configuration actuelle. Fournir aussi `targetApplication` dans `--evidence` pour examiner les écarts de configuration du modèle GitOps.
