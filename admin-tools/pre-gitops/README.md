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

`synced` indique qu'Argo CD signale le Namespace comme synchronisé dans cette Application. `sameDestination` indique seulement que les destinations concordent. `missing` signifie que l'inventaire ne contient aucune infrastructure correspondante, notamment si un filtre l'a exclue. Le script ne consulte pas directement les namespaces du cluster applicatif.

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
