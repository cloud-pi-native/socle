---
name: keycloak-bitnami-migration
description: Migrate a socle Keycloak deployment off the frozen Bitnami chart (bitnamilegacy/keycloak) onto codecentric/keycloakx (quay.io/keycloak/keycloak). Use when the user wants to start, resume, or review this migration on any socle environment — invoke as soon as "keycloak" and "bitnami"/"keycloakx"/"migration" come up together.
---

# Migration Keycloak — Bitnami (`keycloak`) → `keycloakx`

Runbook adapté aux mécanismes réels de `socle` : rendu Ansible/Jinja, ApplicationSet
ArgoCD partagé (auto-sync + prune codés en dur), secrets Vault/AVP, cluster CNPG géré
via un chart dépendance. Écrit après une migration réelle sur un environnement de hors-prod,
incident de production inclus. À suivre pas à pas — ne pas paralléliser les étapes 7/8,
c'est précisément ce qui a causé l'incident documenté en §7.

**Départ :** chart Bitnami figé — image `bitnamilegacy/keycloak`, marqueur
`global.security.allowInsecureImages: true`.
**Cible :** chart `codecentric/keycloakx` — image `quay.io/keycloak/keycloak`.
**Validé sur :** `26.1.3` → `26.6.4` → `26.7.2` (saut direct 26.1→26.7 impossible, voir §3).

Si le pattern Bitnami figé n'est pas confirmé sur l'environnement visé (vérifier
`repository: bitnamilegacy/keycloak` + `global.security.allowInsecureImages: true`
dans le values.yaml rendu de l'app `keycloak`), ce runbook ne s'applique pas tel quel
— le signaler à l'utilisateur avant de commencer.

## 1. Pré-requis avant de commencer sur un nouvel environnement

- Vérifier que le legacy utilise bien `bitnamilegacy/keycloak` (chart Bitnami figé).
- Inventorier les extensions embarquées (providers/thèmes) : jars téléchargés par
  initContainer (portable) vs image custom (ne suit pas).
- Confirmer que la base est un `Cluster` CNPG dans le même namespace, via une
  dépendance de chart (pas le sous-chart PostgreSQL intégré à Bitnami).
- Relever le nombre de changesets Liquibase
  (`select count(*) from databasechangelog`) et le `kid` de signature réel avant de
  toucher à quoi que ce soit — c'est la seule façon de prouver après coup que rien
  n'a été perdu.
- Vérifier qu'un backup CNPG **récent et fonctionnel** existe
  (`kubectl get backup -n <ns>`), même si vous ne comptez pas vous en servir. Il vous
  sauvera si l'étape 7/8 tourne mal (voir §7).

## 2. Structure de fichiers à répliquer

Même arborescence que `templates/keycloak/`, avec une exception assumée :

```text
templates/keycloakx/
├── Chart.yaml.j2
├── templates/
│   ├── secret-admin.yaml.j2
│   ├── post-conf-job.yaml.j2       (gardé par un flag, ex: dsc.keycloakx.ansibleJobEnabled)
│   ├── secret-ansible.yaml.j2      (idem, nom de secret DISTINCT du legacy)
│   ├── users.yaml.j2               (même nom que le legacy — le pipeline saute
│   │                                 déjà ce fichier tant que celui du legacy existe,
│   │                                 reprise transparente automatique à l'étape 7)
│   └── service-compat.yaml.j2      (voir §5)
└── values/
    ├── 00-main.j2
    ├── 10-affinity.j2
    ├── 10-platform.j2
    ├── 10-registry.j2
    ├── 10-tls.j2
    ├── 100-cnpg.j2
    ├── 200-ansible-job.j2
    └── 300-dso-backup.j2
```

**Ne PAS créer `10-proxy.j2`.** Le rôle `combine`
(`roles/combine/tasks/main.yaml`) fusionne tous les fichiers de `values/` via
`combine(..., recursive=True, list_merge='append')`. Ça ne concatène que les vraies
**listes** YAML. Le chart Bitnami stocke ses env vars dans une liste native
(`extraEnvVars`), donc les splitter entre `00-main.j2` et `10-proxy.j2` fonctionne
(append). Le chart `keycloakx` stocke `extraEnv`/`extraEnvFrom`/`extraInitContainers`/
`extraVolumes`/`extraVolumeMounts` en **string brute** (bloc `|`) — un deuxième
fichier qui redéfinit la même clé **écrase** le premier au lieu de s'y ajouter. Tout
ce qui touche à ces clés doit rester dans un seul fichier.

## 3. Version applicative — ne jamais sauter directement vers 26.7.x

Bug upstream confirmé et largement reproduit :
[keycloak/keycloak#51304](https://github.com/keycloak/keycloak/issues/51304)
(`LazyInitializationException` dans `MigrateTo26_7_0.addOrganizationAdminRoles`).
Un saut direct `26.1.x`/`26.6.x` → `26.7.0`/`26.7.1`/`26.7.2` échoue systématiquement
au démarrage avec :

```text
ERROR: Cannot lazily initialize collection of role 'org.keycloak.models.jpa.entities.RealmEntity.components' ... (no session)
```

**Fix validé** : upgrade en deux temps.

1. `imageVersion: "26.6.4"` d'abord, laisser démarrer et migrer jusque-là.
2. Une fois confirmé sain, `imageVersion: "26.7.2"`.

Ne pas tenter le contournement SQL manuel documenté dans le thread GitHub — le saut en
deux étapes est largement plus simple et sans risque.

## 4. Différences de comportement du chart à anticiper (00-main.j2)

| Point | Bitnami | keycloakx | Conséquence |
| --- | --- | --- | --- |
| Entrypoint | wrapper intelligent, `command`/`args` vides OK | aucun défaut — `kc.sh` sans argument affiche l'aide et crash | Toujours fixer explicitement `command: [/opt/keycloak/bin/kc.sh]` + `args: [start]` |
| Providers custom | montage implicite via volume interne du chart | rien d'implicite | Déclarer `extraVolumes`/`extraVolumeMounts` soi-même, cible `/opt/keycloak/providers` (pas `/opt/bitnami/keycloak/providers`) |
| Anti-affinité | raccourci `podAntiAffinityPreset: soft` | pas de raccourci, seulement une clé `affinity` brute | Écrire le spec Kubernetes à la main (voir `10-affinity.j2`) — le défaut du chart est un anti-affinity **hard** (`requiredDuringScheduling`), plus strict que souhaité |
| Chemin ingress custom | `backend.service.name`/`port.name` imbriqué | `serviceName`/`servicePort` à plat sur chaque `path` | Vérifier contre le template source du chart avant d'écrire quoi que ce soit — une structure imbriquée façon Bitnami ne fait rien, silencieusement |
| Nom du Service | `<fullname>` nu | `<fullname>-http`, codé en dur, pas d'override values | Cf §5 |

## 5. Reprise du nom/host (étape "prod cutover") — le piège du Service renommé

Basculer `fullnameOverride` vers le nom de prod (ex. `keycloak`) déclenche deux
problèmes non documentés dans le runbook générique.

**a) Service applicatif renommé.** Le chart nomme toujours son Service
`<fullname>-http` (`templates/service-http.yaml`, en dur). Tout consommateur
in-cluster qui tapait `keycloak.<ns>.svc.cluster.local` (nom Bitnami) casse
(`ENOTFOUND`). Fix : un Service `ExternalName` de compatibilité temporaire
(`service-compat.yaml.j2`) qui alias `keycloak` → `keycloak-http`, le temps de
repointer les vrais consommateurs. Ne pas le laisser en place indéfiniment.

**b) Certificat cert-manager orphelin.** Quand l'Ingress change de nom d'objet
Kubernetes (conséquence du changement de `fullnameOverride`), cert-manager refuse de
mettre à jour l'ancien `Certificate` :
`certificate resource is not owned by this object. refusing to update non-owned certificate resource`.
Le `Secret` TLS continue de servir un certificat pour l'ancien hôte (host temporaire)
→ `net::ERR_CERT_AUTHORITY_INVALID` côté navigateur.

Fix :

```bash
kubectl delete secret <secretName> -n <ns>
kubectl annotate ingress <nomIngress> -n <ns> force-cert-resync="$(date +%s)" --overwrite
# attendre ~2min (propagation DNS-01), puis vérifier :
kubectl get certificate <secretName> -n <ns> -o jsonpath='{.status.conditions[?(@.type=="Ready")].status}'
```

## 6. Piège de nesting Helm — `mode`/`recovery` du chart CNPG (`100-cnpg.j2`)

Notre dépendance CNPG s'appelle `cluster` (alias dans `Chart.yaml.j2`), et le chart
`cloudnative-pg/cluster` a lui-même un sous-objet interne également nommé `cluster:`
(pour `storage`/`initdb`/`postgresql`). Piège : `mode` et `recovery` sont **top-level**
dans les values du chart CNPG, PAS sous son propre `cluster:` imbriqué.

```yaml
# FAUX — ignoré silencieusement, retombe sur mode: standalone / initdb par défaut
cluster:
  cluster:
    mode: recovery
    recovery: {}

# CORRECT
cluster:
  mode: recovery       # sibling de `cluster.cluster`, pas dedans
  recovery: {}
  cluster:
    storage: {}
    initdb: {}
```

Toujours vérifier avec un `helm template` réel (pas juste relire le values.yaml) que
`bootstrap:` contient bien `recovery:` et non `initdb:` avant de synchroniser quoi que
ce soit sur un cluster de prod.

## 7. ⚠️ INCIDENT RÉEL — perte du `Cluster` CNPG pendant l'étape adoption

### Ce qui s'est passé

Le `keycloak` (legacy, Bitnami désactivé mais toujours possesseur inconditionnel de la
dépendance `cluster` — pas de `condition:` dessus tant qu'il existe) a pruné le
`Cluster` CNPG au moment où `keycloakx` a brièvement revendiqué la même ressource
(`cluster.enabled: true` synchronisé puis annulé dans la foulée, sans confirmer que
rien n'avait déjà été poussé entre les deux). Séquence probable :

1. `keycloakx` synchronise, pose son tracking-id ArgoCD sur le `Cluster`
2. `keycloak` (toujours `automated: {prune: true}`) fait son sync automatique
   suivant, voit que le `Cluster` ne porte plus son tracking-id → le considère comme
   du drift → prune
3. `Cluster` supprimé → PVC cascade-supprimés

`preserveResourcesOnDeletion: true` (posé sur l'ApplicationSet) protège contre la
suppression de l'`Application` elle-même, **pas** contre un prune normal déclenché
par une autre app qui croit ne plus posséder la ressource.

**⚠️ Deuxième occurrence confirmée (environnement de formation)** : même
résultat (Cluster + pods supprimés), déclenché cette fois par le simple retrait de
l'entrée `keycloak` de `envs.yaml` **seul** — sans double revendication de
`cluster.enabled`, sans que `keycloakx` n'ait jamais touché la ressource. Donc
`preserveResourcesOnDeletion: true` ne protège fiablement **ni** contre le
scénario de double revendication, **ni** contre une suppression d'app isolée.
Ne traiter ce mécanisme comme une garantie dans aucun des deux cas.

### Règle à respecter absolument sur les prochains environnements

Ne jamais faire cohabiter, même une fraction de sync, deux apps qui déclarent la même
ressource `Cluster`/`Cluster`-like avec des tracking-id différents pendant que l'une
des deux a encore `automated: {prune: true}` actif.

**Backup manuel obligatoire avant l'étape 7, sans exception** — pas une précaution
optionnelle, une étape du runbook :

```bash
kubectl cnpg backup pg-cluster-keycloak -n <ns> --backup-name pre-step7-manual-backup
# ou, si le plugin cnpg n'est pas installé :
kubectl apply -f - <<'EOF'
apiVersion: postgresql.cnpg.io/v1
kind: Backup
metadata:
  name: pre-step7-manual-backup
  namespace: <ns>
spec:
  cluster:
    name: pg-cluster-keycloak
  method: barmanObjectStore
EOF
# attendre .status.phase == completed avant de continuer
```

Ordre strict, chaque étape confirmée en vivant sur le cluster avant de passer à la
suivante — pas seulement "corrigé dans le code source" :

1. Backup manuel (ci-dessus), attendre `completed`
2. Retirer l'entrée app `keycloak` de `envs.yaml`
3. Régénérer, pousser, attendre et vérifier via `kubectl` **immédiatement** (pas
   d'attente) que l'`Application` `keycloak` a disparu et que le `Cluster` (avec
   ses pods) existe toujours
4. Seulement à ce moment-là, basculer `cluster.enabled: true` sur `keycloakx`

Si un flip de `cluster.enabled` a été fait puis annulé dans le code source : vérifier
explicitement (`kubectl get events`, tracking-id du `Cluster`) qu'il n'a jamais été
synchronisé, avant de considérer que "revenir en arrière dans le fichier" suffit.

**Si l'utilisateur signale un risque sur cette étape avant de l'exécuter, ne pas
avancer avant qu'il soit explicitement levé — même si l'analyse technique du
moment suggère qu'il est infondé.** C'est exactement ce qui a permis à la
deuxième occurrence de se produire : un avertissement explicite de l'utilisateur
écarté sur la base d'une hypothèse non vérifiée.

### Récupération (si l'incident se reproduit malgré tout)

1. Vérifier que les `Backup` CR (et les données S3 sous-jacentes) ont survécu —
   indépendantes du cycle de vie du `Cluster`/PVC : `kubectl get backup -n <ns>`
2. Bootstrap `mode: recovery` / `method: object_store` (voir §6), en pointant
   `recovery.destinationPath` vers le chemin S3 existant, `clusterName` = nom
   d'origine du cluster (`serverName` barman).
3. `backups.destinationPath` (futurs backups) doit être un chemin **différent** de
   `recovery.destinationPath` — sinon `barman-cloud-check-wal-archive` échoue avec
   `Expected empty archive` (CNPG refuse d'archiver dans un chemin qui contient déjà
   l'historique d'un autre cluster/de la restauration). Ne jamais utiliser
   l'annotation de contournement `cnpg.io/skipEmptyWalArchiveCheck` — documentée par
   CNPG comme pouvant causer une perte de données sévère.
4. Une fois le `Cluster` recréé : le mot de passe applicatif ne correspond plus.
   CNPG régénère un secret (`<cluster>-app`) avec un mot de passe aléatoire neuf au
   moment de la (re)création, alors que la base restaurée contient le mot de passe
   d'origine (celui du moment du backup). Resynchroniser :

   ```bash
   PW=$(kubectl get secret <cluster>-app -n <ns> -o jsonpath='{.data.password}' | base64 -d)
   kubectl exec -n <ns> <pod-primaire> -c postgres -- \
     psql -U postgres -d <db> -c "ALTER USER <user> WITH PASSWORD '${PW}';"
   ```

5. Redémarrer le pod applicatif (`kubectl delete pod <app>-0`) — les variables
   d'environnement sourcées via `secretKeyRef` ne se rechargent pas à chaud dans un
   conteneur déjà démarré, même si le secret change.
6. Vérifier : `kid` de signature identique à avant l'incident, nombre de changesets
   Liquibase identique (pas régressé).

## 8. Le pont temporaire dans `template.yml`

`keycloakx` n'a pas de champ CRD `dsc.keycloakx.cnpg.*` (pas dans le schéma). Toute
surcharge client posée sur `dsc.keycloak.cnpg.values` (ex. désactivation du header de
chiffrement S3 pour un provider qui ne le supporte pas) doit être répercutée
manuellement dans `roles/gitops/rendering-apps-files/tasks/template.yml` via une
branche dédiée `app_name == 'keycloakx'` qui lit `dsc.keycloak.cnpg.values` — pas
`dsc.keycloakx.cnpg.values`. Cette branche est temporaire : elle doit être retirée en
même temps que le bloc `keycloak:` de `config.yaml`/`releases.yaml`, lors du nettoyage
final (une fois toutes les valeurs portées sur `dsc.keycloakx.*` propres).

Avant de basculer `cluster.enabled: true`, toujours diffé le rendu réel (pas juste les
fichiers `.j2` source) entre les deux charts :

```bash
diff <(helm template x keycloak  -f keycloak/values.yaml)  ...cluster.yaml
diff <(helm template x keycloakx -f keycloakx/values.yaml --set cluster.enabled=true) ...cluster.yaml
```

Une divergence sur un champ de `backup.barmanObjectStore.*` (chiffrement, etc.) qui ne
saute pas aux yeux dans le diff `.j2` source peut très bien venir d'une surcharge
client posée uniquement sur le CR live — invisible dans le repo.

## 9. Checklist de clôture (étape 7-8 terminée)

- `keycloak` (legacy) retiré de `envs.yaml`
- Bloc `keycloak:` de `config.yaml`/`releases.yaml` — NE PAS supprimer tant que
  `keycloakx` référence encore `dsc.keycloak.*` (storage size, wal size,
  cnpg.imageName, pluginDownloadUrl, repoSocle...). Le découplage complet vers
  `dsc.keycloakx.*` est un nettoyage séparé, non-bloquant, à faire sans pression.
  Voir §10 pour le périmètre réel (bien plus large qu'il n'y paraît) et le piège
  du `subDomain` qui peut diverger entre environnements.
- Branche `keycloakx` dans `template.yml` (§8) retirée seulement après ce découplage
  complet
- `templates/keycloak/` (dossier chart legacy) supprimé du repo, ainsi que
  `roles/gitops/post-install/keycloak/` et `post-install/keycloak.yaml` (le
  post-install legacy — vérifier qu'un équivalent `keycloakx` existe déjà avant de
  supprimer, voir §11)
- Alias `service-compat.yaml.j2` (§5) retiré une fois tous les consommateurs
  in-cluster repointés vers `<fullname>-http` — **décision distincte** du
  découplage `dsc.keycloak.*` (§10) : ça change une valeur résolue en prod
  (le hostname interne), alors que le découplage bien fait ne change aucune valeur.
  Ne faire les deux dans le même passage que si l'objectif explicite est le cutover
  complet, pas juste la parité de code.
- Vérification finale : `kid`, changesets, âge/restarts des pods CNPG comparés point
  par point à l'état pré-migration
- RBAC `post-conf-job.yaml.j2` : `resourceNames` du Role pointe bien vers
  `keycloakx-admin-secret`, pas `keycloak` (voir §12)
- Mot de passe admin bootstrap : le lookup qui le génère est-il idempotent
  (relit Vault avant de regénérer) ? Sinon chaque déploiement complet le casse à
  nouveau (voir §14) — c'est le bug qui a fait perdre le plus de temps sur les deux
  environnements migrés à ce jour.

## 10. Le vrai périmètre du découplage `dsc.keycloak.*` → `dsc.keycloakx.*`

Bien plus large que "quelques champs CNPG". Grep de référence pour trouver tout le
périmètre sur un environnement donné :

```bash
grep -rln "dsc\.keycloak\." . --include="*.j2" --include="*.yml" --include="*.yaml" \
  | grep -v "dsc\.keycloakx\.\|dsc\.keycloakInfra\."
```

Sur les deux migrations faites à ce jour, ça touche ~25-35 fichiers : admin-tools
(reset password, unlock user, get-credentials, get-versions, pgrestore),
post-install (harbor, vault, pgdump), templates de rendu (console, observability,
sonarqube, awx, harbor, kyverno ×2, global, tests), vault-secrets, et
`roles/socle-config/tasks/{envs,main}.yaml`. Pour la plupart des champs
(`namespace`, `managementRealm`, `applicationRealm`, `pluginDownloadUrl`,
`providerDownloadUrl`, `repoSocle`, `cnpg.imageName`) la valeur est identique entre
`dsc.keycloak.*` et `dsc.keycloakx.*` (souvent copiée telle quelle lors de la mise en
parité CRD, §8) donc le repoint est un pur renommage sans effet sur le rendu.

**Sauf `subDomain` — vérifier au cas par cas, ne jamais supposer.** Sur
un environnement de hors-prod, `dsc.keycloak.subDomain` et `dsc.keycloakx.subDomain` valaient
tous les deux `"keycloak"` (repoint sûr). Sur l’environnement de formation, le legacy valait
`"keycloak"` mais `dsc.keycloakx.subDomain` valait encore `"keycloakx"` — un
placeholder pré-cutover jamais nettoyé, alors que `fullnameOverride`/l'Ingress de
prod étaient **déjà** pointés sur le nom `"keycloak"` en dur. Un repoint aveugle
vers `dsc.keycloakx.subDomain` aurait renommé le StatefulSet/Service vivant et cassé
tous les endpoints OIDC externes. Avant de repointer quoi que ce soit qui dérive de
`subDomain` (`fullnameOverride`, la formule `*_domain` dans `main.yaml`, les
hostnames internes `subDomain.namespace.svc.cluster.local`), comparer les deux
valeurs et, si `keycloakx` diverge, vérifier en live (`kubectl get statefulset -n
<ns>`, `kubectl get ingress -n <ns>`) quelle est la véritable identité de prod avant
de choisir : soit un littéral figé (avec commentaire expliquant pourquoi), soit
aligner `config.yaml`'s `keycloakx.subDomain` sur la réalité (changement de valeur
sûr — vérifier d'abord qu'aucun autre champ, ex. un label de sélection Velero dans
`300-dso-backup.j2`, n'en dépend pour une valeur *différente* et légitime).

Le chemin Vault souffre du même risque de staleness que les champs `dsc.*` — voir
§11, bug distinct et plus dangereux (données silencieusement figées, pas une erreur
de rendu).

## 11. Chemin Vault figé : `apps/keycloak/values` au lieu de `apps/keycloakx/values`

Le chemin KV où `vault-secrets` écrit est dérivé de `argocd_app` (`env/<name>/apps/
<argocd_app>/values`, voir `roles/gitops/vault-secrets/tasks/write.yml`). Dès que
l'entrée `envs.yaml` passe de `argocd_app: keycloak` à `argocd_app: keycloakx`, les
écritures se déplacent — mais tout template qui référence encore le chemin littéral
`apps/keycloak/values` (secrets admin, client OIDC, plugin/provider download,
argocd client id/secret dans grafana/sonarqube/console/vault/keycloakx lui-même)
continue de lire l'ancien chemin, **jamais réécrit après le switch**. Ça ne plante
pas — ça lit silencieusement une valeur figée à la date du cutover, jusqu'à ce
qu'une vraie rotation (reset manuel, §14) révèle l'incohérence via un login qui
échoue.

Grep de détection (à refaire sur tout nouvel environnement, séparément du grep §10
puisque `apps/keycloak/` n'est pas un pattern `dsc.keycloak.*`) :

```bash
grep -rn "apps/keycloak/values" . --include="*.j2" --include="*.yml" --include="*.yaml" \
  | grep -v "apps/keycloakx/\|apps/keycloakInfra/"
```

Fix : remplacer `apps/keycloak/values` par `apps/keycloakx/values` dans tous les
fichiers trouvés. Idem pour toute lecture directe de secret K8s legacy nommé
`keycloak` (Bitnami) plutôt que `keycloakx-admin-secret` — `roles/gitops/
vault-secrets/tasks/main.yaml` a eu ce bug (`kind: Secret, name: keycloak` mort
depuis le cutover), et `roles/gitops/vault-secrets/vars/keycloak-admin-password.yaml`
a eu le même bug côté `argocd_app: "keycloak"` littéral (vars file séparée, pas
touchée par un simple grep sur `dsc.keycloak.`).

## 12. RBAC `post-conf-job.yaml.j2` — `resourceNames` encore sur l'ancien secret

Le `Role` `keycloakx-secret-access-role` (créé par `post-conf-job.yaml.j2`, décrit
au §2) doit autoriser `get`/`list` sur le secret admin **réel** du chart keycloakx,
c'est-à-dire `keycloakx-admin-secret` (nom fixé par `secret-admin.yaml.j2`). Sur les
deux migrations faites à ce jour ce champ était resté à `resourceNames: ["keycloak"]`
— le nom du secret Bitnami, qui n'existe plus. Résultat : le job de post-install
plante en `403 Forbidden` **avant même** d'essayer de s'authentifier contre
Keycloak — un symptôme facile à confondre avec un problème de mot de passe (§14)
puisque la tâche suivante qui échoue s'appelle littéralement "Get Keycloak admin
password". Vérifier :

```bash
kubectl get role keycloakx-secret-access-role -n <ns> -o jsonpath='{.rules[1].resourceNames}'
# doit renvoyer ["keycloakx-admin-secret"], pas ["keycloak"]
```

## 13. Récupération de mot de passe sur l'image officielle : deux pièges distincts

Les scripts admin-tools de reset/unlock (`kc.sh bootstrap-admin user ...` via
`kubernetes.core.k8s_exec`) ont deux bugs séparés sur l'image officielle
`quay.io/keycloak/keycloak`, faciles à confondre :

**a) `kc.sh` pas dans le `PATH`.** Contrairement à l'image Bitnami, `/opt/keycloak/
bin` n'est pas sur le `PATH` (l'image n'a même pas `which`). Toute commande
`kc.sh ...` échoue avec `kc.sh: command not found`. Fix : toujours l'appeler par
chemin complet, `/opt/keycloak/bin/kc.sh`.

**b) `kc.sh bootstrap-admin` entre en conflit de port si exécuté via `kubectl exec`
dans une réplique déjà en vie.** Cette sous-commande boot le runtime Quarkus complet
(listeners HTTP/management) avant de créer l'utilisateur et de quitter. Exécutée via
`k8s_exec` **dans** un pod `keycloak-N` déjà démarré, elle partage le même network
namespace que le processus déjà en écoute → conflit de port ("port already in use").
Le symptôme n'apparaît qu'à l'usage (le fix `kc.sh` du point (a) seul ne suffit pas)
et ne peut pas se corriger en restant dans le même pod. Fix : lancer
`bootstrap-admin` comme son propre Pod jetable (network namespace isolé, donc aucun
conflit possible même sur les mêmes numéros de port), en clonant le spec du
conteneur "keycloak" depuis le StatefulSet vivant (image, env, securityContext —
via `kubernetes.core.k8s_info` sur le StatefulSet, pas en dupliquant le spec à la
main) et en forçant `KC_CACHE: local` pour ne jamais rejoindre le cluster
Infinispan/JGroups des répliques vivantes. Voir
`admin-tools/keycloak-admin-password-reset-isolated-pod.yaml` sur
`chore/migrate-keycloakx` pour l'implémentation de référence. Le pod temporaire doit
utiliser un nom d'utilisateur unique par run (`tmpadm-<timestamp>`, pas `tmpadm` en
dur) — `bootstrap-admin` ne fait qu'ajouter, pas d'upsert, donc un run interrompu
avant son propre nettoyage laisse un `tmpadm` orphelin qui fait échouer tous les
runs suivants avec `user with username exists`.

Le label pod à utiliser pour retrouver la réplique vivante (scripts qui font encore
du `k8s_exec` classique, ex. `keycloak-user-unlock.yaml`) est
`app.kubernetes.io/name=keycloakx` — **pas** `keycloak`, même si le nom du
`StatefulSet`/`Pod` lui-même est littéralement `keycloak` (piège subDomain du §10 :
le label `app.kubernetes.io/name` vient du nom du chart, pas de `fullnameOverride`).
Vérifier en live avant de faire confiance à un script existant :
`kubectl get pod keycloak-0 -n <ns> -o jsonpath='{.metadata.labels}'`.

## 14. Le mot de passe admin bootstrap se régénère à chaque déploiement complet

**Le bug qui a coûté le plus de temps sur les deux migrations.** Keycloak ne lit son
mot de passe admin bootstrap (`KEYCLOAK_ADMIN_PASSWORD`) qu'une seule fois, au tout
premier boot — jamais relu ensuite par l'instance vivante. Mais `envs.yaml` le
génère via `lookup('ansible.builtin.password', '/dev/null', length=24, ...)` : le
chemin `/dev/null` désactive le cache normal de ce lookup (généralement un fichier
qui rend le lookup idempotent d'un run à l'autre), et ce n'est pas un oubli — le job
qui exécute ce playbook tourne dans un pod éphémère sans disque persistant d'un run
à l'autre, donc un vrai fichier de cache n'aurait servi à rien de toute façon. Résultat :
chaque déploiement complet (pas les runs `post_conf_job` légers — ceux-là sautent
l'écriture, voir §15) génère un mot de passe **différent** et l'écrit dans Vault →
AVP → `keycloakx-admin-secret`, sans que ça corresponde jamais au mot de passe réel
de la base. Un reset manuel réussi (§13) se fait donc défaire au déploiement complet
suivant.

Symptôme en logs du job post-install : `invalid_grant: Invalid user credentials` sur
la tâche "Get Keycloak API token" — **pas** une erreur de variable non définie (ce
qui distingue ce bug d'un CR/`dsc` incomplet, voir §17). Le rôle keycloakx a un
fallback intégré (retry avec l'utilisateur `dsoadmin` si `admin` échoue) précisément
parce que ce drift de `admin` est un état "normal" attendu après le tout premier
boot — mais si `dsoadmin` échoue *aussi*, c'est que même le reset manuel n'a jamais
correctement resynchronisé Vault (voir §15 pour le bug qui cause exactement ça).

Fix appliqué (`roles/socle-config/tasks/main.yaml`, juste avant l'inclusion
d'`envs.yaml`) : lire la valeur Vault existante en premier
(`community.hashi_vault.vault_kv2_get` sur `apps/keycloakx/values`, guardé
`when: post_conf_job is not defined` comme `envs.yaml` lui-même), puis dans
`envs.yaml` faire retomber `adminPassword` sur cette valeur si elle existe, et ne
générer une nouvelle valeur aléatoire que si Vault n'a vraiment rien encore (premier
bootstrap, ou lecture en échec) :

```yaml
adminPassword: >-
  {{
    (((current_keycloakx_vault_values.secret | default({})).auth | default({})).adminPassword | default(''))
    or lookup('ansible.builtin.password', '/dev/null', length=24, chars=['ascii_letters', 'digits'])
  }}
```

Testé (hors cluster, via un playbook `set_fact` simulant les 3 cas : Vault a déjà
une valeur / la lecture Vault échoue / Vault a des données mais pas encore cette
clé) avant application — les trois retombent correctement.

**Ce fix rend les futurs déploiements idempotents, il ne corrige pas le mot de passe
déjà dérivé.** Un reset manuel (§13) reste nécessaire une fois pour resynchroniser
l'état courant.

**Le même anti-pattern (`lookup(..., '/dev/null', ...)` pour un mot de passe
bootstrap) existe pour au moins 4 autres apps dans `envs.yaml`** (awx,
`harborAdminPassword`, et deux autres) — jamais confirmé comme causant un problème
actif, mais même classe de bug latent. Pas corrigé à ce jour, hors périmètre de la
migration keycloak — à garder en tête si un symptôme similaire apparaît ailleurs.

## 15. `post_conf_job` / `post_vault_update` / `gitops_local_repo` — les pièges des scripts admin-tools

Trois pièges liés, qui se manifestent en cascade sur tout script `admin-tools/*.yaml`
qui importe le rôle `socle-config` en dehors du pipeline de rendu complet :

**a) `gitops_local_repo` non défini.** `socle-config/tasks/main.yaml` a des tâches
("Store CRD/dsc to local repository") qui écrivent dans le repo GitOps rendu, gardées
par `when: post_conf_job is not defined`. `gitops_local_repo` n'est jamais défini que
par le rôle `gitops/local-config` (lit `GITOPS_REPO_PATH`) — qu'un script
admin-tools autonome n'importe jamais. Sans `post_conf_job: true` explicite en tout
début de playbook, ces tâches se déclenchent et plantent avec `'gitops_local_repo'
is undefined`, avant même d'atteindre la logique métier du script. Tous les
playbooks `post-install/*.yaml` posent déjà ce flag ; les scripts `admin-tools/*.yaml`
plus anciens ne le faisaient pas systématiquement.

**b) `post_vault_update` oublié sur une écriture Vault volontaire.**
`vault-secrets/tasks/write.yml` n'écrit dans Vault que si
`post_conf_job is not defined or post_vault_update is defined`. Un script qui pose
`post_conf_job: true` (pour (a)) **et** qui a besoin d'écrire réellement dans Vault
(ex. un reset de mot de passe) doit aussi passer `post_vault_update: true` sur ce
role import précis, sinon l'écriture est silencieusement sautée ("skipping" dans les
logs) même quand `Compare vault values` détecte un vrai diff. Piège concret vécu :
deux copies quasi-identiques d'un même script de reset (`keycloak-admin-password-
reset.yaml` et sa variante `-isolated-pod.yaml`) ont divergé sur ce point précis lors
d'une copie — l'une avait le fix, l'autre pas, et rien dans les logs ne le signale
clairement (pas d'erreur, juste une tâche qui "skip").

**c) Ces deux flags rendent le patch K8s direct trompeur.** Ces scripts patchent
souvent le `Secret` K8s directement (immédiat, visible tout de suite) *et* tentent
d'écrire dans Vault (durable). Si (b) échoue silencieusement, le patch direct donne
l'impression que le reset a marché — jusqu'au prochain sync ArgoCD, qui re-rend le
`Secret` depuis Vault (annotation `avp.kubernetes.io/...`, chemin `<path:...>`) et
écrase le patch avec l'ancienne valeur. Toujours vérifier les DEUX (le `Secret` K8s
*et*, si possible, la valeur Vault elle-même) avant de déclarer un reset réussi — un
login qui marche juste après le run ne suffit pas à prouver que ça va tenir.

## 16. `hvac` manquant en local → écriture Vault potentiellement destructive

`community.hashi_vault.vault_kv2_get`/`vault_kv2_write` dépendent du package Python
`hvac`, absent par défaut d'une installation `ansible` locale (Homebrew, etc.) —
contrairement à l'image `ghcr.io/cloud-pi-native/git-ansible:1` utilisée par les
jobs en cluster, qui l'a. Si un script de reset est lancé **localement** (pas depuis
un job en cluster) sans `hvac` installé, la tâche "Retrieve current vault secret"
échoue silencieusement (`ignore_errors: true` + `no_log: true` masquent l'erreur
réelle — visible seulement en retirant `no_log` temporairement ou en inspectant
`result.msg` sans logger le body complet). `current_vault_values.secret` retombe
alors sur `{}` (vide) au lieu du contenu réel — et comme Vault KV v2 remplace tout
le blob de données à l'écriture (pas un patch partiel), une écriture qui suit dans
cet état **efface silencieusement** tout ce qui existait déjà à ce chemin (secrets
clients OIDC, URLs de plugins, etc.), pas seulement le champ qu'on voulait changer.

Avant tout run local d'un script qui écrit dans Vault : `python -m pip install hvac`
dans l'interpréteur Python utilisé par `ansible-playbook`
(`head -1 $(which ansible-playbook)` donne le chemin exact), **puis** vérifier que
la lecture réussit réellement (`failed: false`) et retourne les clés attendues
avant de laisser l'écriture se faire pour de vrai.

## 17. Le `dsc` effectif = defaults + CR live, pas le CR live seul

`socle-config/tasks/main.yaml` construit `dsc` en fusionnant (`combine(...,
recursive=True)`) `releases.yaml`, puis `config.yaml` (les deux lus depuis le repo
`socle`), puis le CR `DsoSocleConfig` live sur le cluster — le CR live a la
précédence par champ, mais tout champ absent du CR retombe silencieusement sur
`config.yaml`. **Ne pas paniquer si `kubectl get dsc <name> -o jsonpath='{.spec.
keycloakx}'` renvoie vide** : ça ne veut pas dire que `dsc.keycloakx.*` est cassé
dans le rendu, juste que rien n'a jamais surchargé ces champs sur ce CR précis — ils
viennent entièrement de `config.yaml`. Vérifié concrètement : `ansibleJobEnabled:
true` posé uniquement dans `config.yaml` (jamais sur le CR live) a bien produit un
`cpn-ansible-job.enabled: true` dans le rendu Helm final.

Corollaire utile pour diagnostiquer un `undefined variable` sur un champ `dsc.*` :
avant de soupçonner ce mécanisme de fusion, vérifier que le champ existe bien **dans
`config.yaml`** (la vraie source du défaut) — un champ manquant à la fois du CR et
de `config.yaml` plante bel et bien (cas vécu : `dsc.keycloakx.usersGitOpsEnabled`
absent des deux, alors que le bloc legacy `dsc.keycloak.usersGitOpsEnabled: false`
existait — la mise en parité CRD, §8, avait ajouté le champ au schéma sans lui
donner de valeur par défaut dans `config.yaml`).

## 18. Après une écriture Vault manuelle, ArgoCD peut servir un rendu en cache

Le mécanisme de secours intégré à `write.yml` ("Argo application hard refresh and
sync", déclenché après une écriture Vault) est **désactivé par construction** dans
les scripts de reset admin-tools : `argo_infra_ns_check: {failed: true}` posé en dur
dans leurs `vars:` fait échouer la condition `not argo_infra_ns_check.failed` quoi
qu'il arrive. Conséquence observée en vivant sur l’environnement de formation : une écriture
Vault confirmée correcte (diff propre dans "Compare vault values", login `kcadm.sh`
réussi juste après) n'empêche pas le `Secret` `keycloakx-admin-secret` de continuer
à servir l'ancienne valeur au sync ArgoCD suivant — y compris après un déclenchement
manuel de sync. **Un "hard refresh" côté ArgoCD ne suffit pas forcément non plus** :
observé un cas où, même après un hard refresh explicite, le `Secret` en cluster
n'avait toujours pas bougé plusieurs dizaines de secondes après. À creuser sur la
prochaine migration (l'hypothèse la plus probable est un cache de rendu de
manifeste côté `repo-server`/plugin AVP qui n'est pas automatiquement invalidé par
un changement de contenu Vault seul, puisque rien côté Git n'a changé) — **ne pas
supposer qu'un mot de passe re-vérifié comme correct dans Vault est nécessairement
déjà appliqué en cluster** ; toujours revérifier le `Secret` K8s et retester un
login après toute action de sync/refresh, pas seulement après l'écriture Vault
elle-même.

Item de suivi pour la prochaine migration si ce point n'est toujours pas
élucidé : identifier comment forcer un rendu non mis en cache (au pire, un vrai
commit/no-op sur le repo `socle` pour changer la révision Git que ArgoCD observe,
ce qui invalide plus surement le cache que Vault seul).

## 19. Démarrer sur un tout nouvel environnement, en partant de `main`

Contrairement aux deux premières migrations (branches déjà en place, travail déjà
commencé), démarrer un troisième environnement **depuis `main`** (aucune trace de
keycloakx) est le cas le plus propre : `git checkout chore/migrate-keycloakx -- <paths>`
suffit pour porter les fichiers agnostiques de l'environnement (chart entier,
rôle `roles/gitops/post-install/keycloakx/`, `post-install/keycloakx.yaml`, script de
reset isolated-pod) — mais **la branche de référence est déjà en post-cutover**, donc
plusieurs fichiers copiés tels quels y contiennent des valeurs de PRODUCTION qui
casseraient tout sur un premier déploiement en parallèle. À vérifier et corriger
systématiquement avant de committer :

- **`values/100-cnpg.j2`** : la branche de référence y a le bootstrap `mode: recovery`
  de SON incident (§7), avec `enabled: true`. Ne JAMAIS copier tel quel — ça ferait
  immédiatement revendiquer la ressource `Cluster` CNPG partagée que `keycloak`
  (legacy) possède encore, le exact scénario de double-ownership du §7. Réécrire avec
  `enabled: false` (garder la sous-structure `cluster: {storage, postgresql, ...}`
  pour plus tard, mais sans bootstrap) et un commentaire renvoyant à ce paragraphe
  plutôt que de rédiger un nouveau roman à chaque fois.
- **`values/00-main.j2`** (`KC_HOSTNAME`, `ingress.rules[].host`) et **`values/10-tls.j2`**
  (TLS SAN) : la branche de référence pointe déjà sur le domaine de production
  (`jsonPath {.keycloak}`). Grep de détection :
  `grep -rn "jsonPath {\.keycloak}" roles/gitops/rendering-apps-files/templates/keycloakx/`
  — tout ce qui ressort doit passer sur `jsonPath {.keycloakx}` (domaine temporaire,
  voir §10) pour ce premier déploiement en parallèle. Sinon l'Ingress keycloakx
  revendique le même host que l'Ingress legacy déjà vivant, dès le premier rendu.
- **`values/200-ansible-job.j2`** : le `git clone -b <branche>` est codé en dur sur le
  nom de la branche de référence. Le repointer vers le nom de **cette** branche, sinon
  le job en cluster (une fois `ansibleJobEnabled` activé) testera le mauvais code.
- **`values/300-dso-backup.j2`** : utilise `dsc.keycloakx.subDomain` pour le nom du
  workload — laisser tel quel, c'est correct puisque ce champ va bien correspondre au
  `fullnameOverride` réel de CET environnement (contrairement au piège du §10 sur
  l’environnement de formation, où les deux avaient divergé).
- **Schéma CRD** (`crd-conf-dso.yaml`), **`config.yaml`**, **`releases.yaml`**,
  **`envs.yaml`** : rien n'existe encore sur `main` pour keycloakx (pas de bloc CRD, pas
  de config, pas d'entrée `envs.yaml`) — il faut porter les QUATRE, pas seulement
  `config.yaml`/`releases.yaml` comme sur les environnements qui avaient déjà une
  partie du travail. Insérer le bloc CRD keycloakx entre `keycloakInfra:` et
  `kyverno:` (mêmes voisins que dans la branche de référence). `main.yaml` a aussi
  besoin de sa propre entrée `keycloakx_domain` (absente si jamais ajoutée) et
  `envs.yaml` de la clé `keycloakx:` dans le bloc `domain:` global — sinon
  `jsonPath {.keycloakx}` (voir point précédent) ne résout à rien.
- **`config.yaml`** : `subDomain: keycloakx` (temporaire, pas `keycloak`),
  `replicas: 1` (ne sert pas encore de trafic), `ansibleJobEnabled: false`
  (provisioning différé), `postgresPvcSize`/`postgresWalPvcSize` alignés sur la
  taille réelle des PVC live (`kubectl get pvc -n <ns>` — inerte tant que
  `cluster.enabled: false`, mais à avoir juste pour plus tard).
- **`releases.yaml`** : `imageVersion: "26.6.4"` (palier obligatoire, §3) — **jamais**
  `26.7.x` directement dès qu'il existe un historique Liquibase réel derrière (ce qui
  est systématiquement le cas puisque keycloakx se connecte à la même base que le
  legacy).
- Porter aussi de façon proactive le fix mot de passe idempotent (§14, la tâche
  `community.hashi_vault.vault_kv2_get` dans `main.yaml` + le fallback dans
  `envs.yaml`) — inutile de laisser un troisième environnement redécouvrir ce bug.

Avant toute autre chose : relever `kid` et nombre de changesets Liquibase (§1) —
facilement manqué quand on se concentre sur le code. Commandes qui marchent en
pratique (testées sur un environnement où l'image officielle a bien `curl`, à
revérifier par image puisque §13 documente le cas inverse) :

```bash
# Nombre de changesets (dans le pod Postgres, pas Keycloak)
kubectl exec -n <ns> <primary-pg-pod> -c postgres -- \
  psql -U postgres -d keycloak -c "select count(*) from databasechangelog;"

# kid de signature actif (endpoint public, aucune authentification requise)
kubectl exec -n <ns> <keycloak-pod> -c keycloak -- \
  curl -sk http://localhost:8080/realms/master/protocol/openid-connect/certs
# -> chercher l'entrée avec "use":"sig" (pas "use":"enc") pour le kid de signature
```

## 20. Le vrai déclencheur ArgoCD n'est pas le tag ansible utilisé

Piège de raisonnement vécu en direct : croire qu'exécuter `install-gitops.yaml` avec
`--tags apps-files` (rendu des templates) puis, séparément, `--tags dso-app`
(régénération de `applicationSets/dso-appset-wave-{N}.yaml`) donnait une frontière de
sécurité entre "juste rendre" et "déclencher le déploiement". **Faux** — vérifié dans
`roles/gitops/dso-app/templates/dso-appset.yaml.j2` : l'`ApplicationSet` (une par
sync-wave, créée une seule fois) utilise un générateur `matrix` qui combine :

1. un générateur `git` qui surveille **`{{ dsc.global.gitOps.repo.path }}/envs/{{
   dsc_name }}/{{ dsc_name }}.json`** (généré par `generate_dsc_json.yml`, exécuté
   pendant `rendering-apps-files` — donc `--tags apps-files`, PAS `--tags dso-app`) ;
2. un générateur `list` qui matrice sur `.apps` (le contenu de ce même JSON), filtré
   par `key: enabled, value: "true"` et `key: syncWave`.

Autrement dit : si une sync-wave donnée a déjà une app active (cas quasi certain pour
la wave du legacy `keycloak`), l'`ApplicationSet` de cette wave **existe déjà** et n'a
besoin d'aucune modification pour matricer une nouvelle Application dès que le JSON
surveillé liste la nouvelle app avec `enabled: true`. Le rôle `gitops/dso-app`
(régénération des fichiers `dso-appset-wave-*.yaml`) est donc souvent un no-op pour
l'ajout d'une app sur une wave existante — **le vrai déclencheur est le JSON produit
pendant le rendu des templates**, pas un rôle séparé qu'on pourrait mettre à l'écart
pour gagner en sécurité.

Conséquence pratique : le split par tag ansible ne protège de rien. La seule vraie
frontière de sécurité est **le commit/push vers le repo GitOps rendu**
(le dépôt GitOps de l’environnement, celui que `dsc.global.gitOps.repo.url` désigne) — tant que rien
n'y est poussé, aucun rendu local n'a d'effet, quel que soit le tag utilisé pour le
produire.

## 21. Phasage réel : par commit dans le repo GitOps rendu, pas par tag ansible

Pour retrouver la discipline "une étape à la fois, vérifiée avant la suivante" malgré
le constat du §20 (mettre `installEnabled: false` empêche même le rendu des fichiers
du chart — inutile pour relire son contenu), le levier qui marche est le **commit
sélectif** dans le clone local du repo GitOps rendu :

1. Rendre tout localement (`ansible-playbook install-gitops.yaml`, avec
   `GITOPS_REPO_PATH` pointé sur le clone local du dépôt GitOps de l’environnement — le
   retrouver via `kubectl get dsc <name> -o jsonpath='{.spec.global.gitOps.repo}'` si
   pas déjà cloné). Rien n'est encore vivant, tout est dans le clone local.
2. **Phase 1** : committer/pousser uniquement les fichiers du chart
   (`envs/<dsc_name>/apps/keycloakx/*`) — **sans** le fichier `{{ dsc_name }}.json`
   (celui que le générateur `matrix` surveille, voir §20). Le chart atterrit dans le
   repo, relisable par un tiers, sans que ArgoCD ne matricie quoi que ce soit.
3. Vérifier que rien n'a été créé côté cluster (`kubectl get application -n
   <argocd-ns>` — si visible depuis ce contexte, sinon se fier à l'absence de
   nouveaux pods/Ingress).
4. **Phase 2**, séparée et explicite : committer/pousser le `{{ dsc_name }}.json`
   (et le reste du rendu si pas déjà fait). **C'est ce push précis, et lui seul, qui
   fait apparaître la nouvelle Application ArgoCD et déclenche le déploiement réel.**
   Backup CNPG manuel obligatoire avant cette phase (même logique que le "backup
   manuel obligatoire avant l'étape 7" du §7 — toute création de ressource nouvelle
   sur un environnement de production mérite ce filet, pas seulement l'adoption du
   `Cluster`).

## 22. `install-gitops.yaml` — ce que chaque rôle touche vraiment

Avant de lancer ce playbook (même partiellement via `--tags`) sur un environnement de
production, savoir ce qu'il fait réellement (rôles sans tag `never` = exécutés par
défaut) :

| Rôle | Tag | Effet réel |
| --- | --- | --- |
| `gitops/local-config` | `always` | Lit `GITOPS_REPO_PATH`, aucun effet cluster |
| `socle-config` | `always` | Calcule `dsc` (merge config.yaml + CR live, §17), lecture seule |
| `check-prerequisite` | `always` | Vérifications non-bloquantes (`ignore_errors: true`) |
| `kyverno`/`cloudnativepg`/`cert-manager` | `never` | **Ne tournent PAS par défaut** - besoin de `--tags` explicite |
| `infra/keycloak-infra`, `infra/vault-infra`, `infra/argocd-infra` | spécifique, conditionnel | Généralement `installEnabled: false` sur les environnements DSO classiques - à vérifier, pas à supposer |
| `gitops/vault-secrets` | `vault-secrets` (pas `never`) | **Tourne par défaut.** Écrit dans Vault pour TOUTES les apps `installEnabled`, pas seulement celle qu'on migre - déjà le comportement normal de tout déploiement sur ce repo, pas un risque nouveau introduit par la migration keycloak |
| `gitops/rendering-apps-files` | `apps-files` (pas `never`) | **Tourne par défaut.** Rend les templates + génère `{{ dsc_name }}.json` (voir §20) |
| `gitops/watchpoint` | conditionnel (`watchpointEnabled`) | Génère un message d'info, pas de mutation |
| `gitops/dso-app` | pas de tag `never` | **Tourne par défaut.** Régénère les fichiers `dso-appset-wave-*.yaml` - souvent un no-op pour une app sur une wave déjà existante (§20) |

Le fait que `vault-secrets` touche toutes les apps (pas seulement keycloakx) n'est PAS
une raison de paniquer ou de vouloir absolument le scoper — c'est le comportement
attendu de ce playbook sur ce repo depuis toujours. La vraie vigilance porte sur la
phase 2 du §21 (le commit/push du JSON), pas sur quels rôles ansible tournent.
