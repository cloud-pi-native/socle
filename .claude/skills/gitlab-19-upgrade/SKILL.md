---
name: gitlab-19-upgrade
description: Upgrade a socle GitLab from 18.11 (chart 9.11.16, operator 3.1.6) to 19.5.6 (chart 10.5.7, operator 3.5.6) — PostgreSQL 16→17 CNPG major upgrade, bundled Redis→Valkey, MinIO→S3, then 19.2.8 and 19.5.6 (and 19.6.3 via socle v4.16.0). Use when the user wants to start, resume, or review the GitLab 19 upgrade on any socle environment — invoke as soon as "gitlab" and "19"/"upgrade"/"montée de version" come up together.
---

# Upgrade GitLab 18.11 → 19.5.6 (socle)

Procédure validée en conditions réelles sur un environnement de hors-prod les 16-17/11/2026, puis en **prod le 10/12/2026** (18.11.14 → 19.6.3 dans la journée, ~22 min de coupure cumulée sur les paliers 19.x), incidents compris.

## Règles de travail (non négociables)

- **Commits sans `Co-Authored-By`**, ni dans `socle` ni dans les dépôts GitOps rendus.
- **Le rendu (`ansible-playbook install-gitops.yaml`) est lancé par l'utilisateur** : il exige `VAULT_INFRA_TOKEN`, ne jamais le demander ni l'afficher. Ton rôle : checkout du bon commit socle, vérification du dépôt rendu, commit/push, suivi du cluster.
- Le rendu réécrit d'autres apps (ex. console 3.0.1 → 2.4.50 en hors-prod, annotations posées à la main) : **ne commiter que `apps/gitlab/`** sauf demande contraire ; `git checkout -- <autres apps>` et le signaler.
- Avancer **une étape à la fois**, l'utilisateur synchronise Argo CD lui-même ; vérifier le cluster après chaque sync.
- Namespace `dso-gitlab` ; contexte kube = celui de l'environnement (vérifier `kubectl config current-context` avant toute commande, si l’accès a expiré, demander de se reconnecter).

## Branche socle `feat/gitlab-19`

| Étape | Commit | GitLab | Chart | Opérateur | Contenu |
|---|---|---|---|---|---|
| 0 | `48a9945a` | 18.11.14 | 9.11.16 | 3.1.6 | PostgreSQL `jit: off` |
| 1 | `f2da86e0` | 18.11.14 | 9.11.16 | 3.1.6 | PG 17.11-system-bullseye + archive `cnpg-pg17`, Valkey (dépendance Helm `valkey-io/valkey-helm` 0.12.1, mot de passe Vault `apps/gitlab/values#valkeyPassword`), `redis.install: false`, `global.psql.host`, ingress forcé / Gateway API off, backup toolbox S3 |
| 2 | `6ef61734` | 19.2.8 | 10.2.8 | 3.4.2 | MinIO retiré, assert `bucketPrefix`, annotation `gitlab.io/disable-zero-downtime-upgrade` |
| 3 | `115c7955` | 19.5.6 | 10.5.7 | 3.5.6 | |

Vérifier d'abord que ces ids sont toujours ceux de `origin/feat/gitlab-19` (la branche a été réécrite plusieurs fois) : `git -C socle log --oneline origin/feat/gitlab-19 -5`. Sinon, recaler par titre de commit.

### Variante appliquée en prod (10/12/2026)

Les commits d'origine `88999be`/`c18d473` ne portent pas le fix checksums S3 (`02f7391`, chart cluster 0.4.0) : les rendre après l'étape PG17 repasse le chart cluster en 0.3.1 et casse l'archivage WAL PG17 sur ECS. En prod, branche locale rebasée (`feat/gitlab-19-prod`) : PG17 + Valkey **avec** `02f7391`, puis un patch **18.11.15** (chart 9.11.17, opérateur 3.1.7 — qui ne supporte plus 9.11.16, même ordre push → révision → `set image`), puis 19.2.8, 19.5.6, et **19.6.3 directement depuis le tag `v4.16.0`** (opérateur 3.6.4). Ne jamais rendre depuis `main`/une release avant d'avoir passé 19.5. Le patch 18.11.x se fait en rolling sans coupure.

Compatibilité : opérateur 3.1.6 → charts 9.11.16/10.0/10.1 ; 3.4.2 → 10.2.8/10.3/10.4 ; 3.5.6 → 10.3.11/10.4.9/10.5.7. Liste exacte : `curl -s https://gitlab.com/gitlab-org/cloud-native/gitlab-operator/-/raw/<tag>/CHART_VERSIONS`. Chart → GitLab : `appVersion` dans `https://charts.gitlab.io/index.yaml` (10.5.6 = 19.5.5, 10.5.7 = 19.5.6).

## 0. Pré-checks de l'environnement (lecture seule)

```sh
kubectl -n dso-gitlab get gitlab gitlab -o jsonpath='{.spec.chart.version} {.status.phase} {.status.version}{"\n"}'
kubectl -n dso-gitlab get cluster pg-cluster-gitlab -o jsonpath='{.status.phase} | {.status.image} | lastBackup={.status.lastSuccessfulBackup}{"\n"}'
kubectl -n dso-gitlab get cluster pg-cluster-gitlab -o jsonpath='{.spec.backup.barmanObjectStore.destinationPath}{"\n"}'
P=$(kubectl -n dso-gitlab get cluster pg-cluster-gitlab -o jsonpath='{.status.currentPrimary}')   # le primaire n'est pas forcément -1 (prod : -4)
kubectl -n dso-gitlab exec $P -c postgres -- df -h /var/lib/postgresql/data
kubectl -n dso-gitlab exec $P -c postgres -- psql -U postgres -d gitlabhq_production -tAc \
  "select status, count(*) from batched_background_migrations group by status order by 1;"
```
- Statuts batched migrations : 0 paused, 1 **active**, 3 finished, 4 **failed**, 5 finalizing, 6 finalized. Feu vert = aucun 0/1/4/5. (Ne pas confondre la colonne statut avec un compte.)
- `gitlab-rails runner` est lent et a planté en 19.x ; préférer SQL direct.
- Dans le DSC / `dsc.yaml` rendu : `global.bucketPrefix` renseigné ? Sinon **migration MinIO → S3 obligatoire** (§MinIO), avant l'étape 2 (le rendu de l'étape 2 échoue sur l'assert).
- `global.backup.cnpg.enabled` ? Si oui, l'archive WAL est concernée (§1).
- Pods qui crashaient déjà avant (ex. `gitlab-runner`) : les noter pour ne pas les imputer à l'upgrade.
- **Avant chaque palier 19.x** : Backup CNPG à la demande (`pre-gitlab19-<date>`, ~7 min en prod) et attendre `completed`.
- **Utilisateurs actifs** (les sessions Valkey ne donnent pas l'utilisateur) : requêtes authentifiées des logs webservice :
  ```sh
  for p in $(kubectl -n dso-gitlab get pod -l app=webservice -o name); do kubectl -n dso-gitlab logs $p -c webservice --since=15m; done \
    | grep -o '{.*' | jq -r 'select(.username!=null and .username!="")|.username' | sort | uniq -c | sort -rn
  ```
  `root` et `*_bot_*` = automates (console, tokens) ; un `widget.json` toutes les ~4 min = onglet MR resté ouvert, pas une activité réelle.
- Proposer à l'utilisateur de **mettre les runners en pause** pendant la fenêtre, et lui rappeler de les réactiver à la fin.

## Étape 0 — JIT off

Rendu sur `48a9945a` → diff attendu : `jit: 'off'` dans `cluster.cluster.postgresql.parameters`. Sync. Vérifier :
```sh
kubectl -n dso-gitlab exec pg-cluster-gitlab-1 -c postgres -- psql -U postgres -tAc 'show jit'   # off
```
Pourquoi : `pg_upgrade` charge le `llvmjit.so` PG16 dans l'image 17 → `libLLVM-13.so.1` absent → échec immédiat.

## Étape 1 — PostgreSQL 17 + Valkey

Rendu sur `f2da86e0`. Diff attendu (app gitlab) : image `17.11-system-bullseye`, `destinationPath .../cnpg-pg17`, dépendance `valkey` dans Chart.yaml, `valkey-secret.yaml` ajouté, `gitlab-redis-servicemonitor.yaml` supprimé (supprimer le fichier si le rendu ne le fait pas : les templates obsolètes ne sont pas nettoyés), `global.redis` → `gitlab-valkey`, `psql.host` pooler. Prérequis : `https://valkey.io/valkey-helm/` joignable depuis Argo CD.

Après sync :
1. Suivre CNPG : arrêt smart des instances (≤180 s), job `pg-cluster-gitlab-1-major-upgrade`, puis primaire en 17.11 (`select version()`), réplicas recréés sous de nouveaux noms (`-4`, `-5`) en `streaming` (`pg_stat_replication`).
2. **Si le job major-upgrade échoue** : revert `imageName` 16.2 dans GitOps → sync. Si les pods repartent en 17 (`FATAL: database files are incompatible with server`, `status.image` coincé) :
   ```sh
   kubectl -n dso-gitlab patch cluster pg-cluster-gitlab --subresource=status --type=merge \
     -p '{"status":{"image":"ghcr.io/cloudnative-pg/postgresql:16.2"}}'
   kubectl -n dso-gitlab delete pod pg-cluster-gitlab-1 pg-cluster-gitlab-2 pg-cluster-gitlab-3
   ```
3. **Réplica en CrashLoop `requested timeline N is not a child of this server's history`** : archive WAL partagée avec les timelines PG16 → vérifier que `destinationPath` finit bien par `cnpg-pg17` (le socle le fait ; si l'env a un chemin custom, le changer). Le réplica repart seul après sync.
4. **Job `gitlab-migrations-*` en Failed** pendant la coupure PG → le supprimer, l'opérateur le relance. Symptôme si on l'oublie : CR bloqué en `Preparing`, ConfigMaps déjà sur `gitlab-valkey` mais Deployments encore sur l'ancien secret → `WRONGPASS` au redémarrage suivant (8 h de panne en hors-prod).
5. Vérifier : `/-/readiness?all=1` tout `ok` (depuis le pod webservice : `curl -s 'http://localhost:8080/-/readiness?all=1'`), page sign_in 200, `kubectl -n dso-gitlab get deploy,pvc gitlab-valkey`.
6. **Nouvelle sauvegarde de base CNPG en 17** (le PITR PG16 est mort) :
   ```sh
   cat <<'EOF' | kubectl apply -f -
   apiVersion: postgresql.cnpg.io/v1
   kind: Backup
   metadata: {name: pg-cluster-gitlab-pg17-initial, namespace: dso-gitlab}
   spec: {cluster: {name: pg-cluster-gitlab}, method: barmanObjectStore}
   EOF
   ```
7. Ancien Redis : StatefulSet disparu, PVC `redis-data-gitlab-redis-master-0` à supprimer **sur accord de l'utilisateur**.

## MinIO → S3 (si pas de `bucketPrefix`)

Avant l'étape 2, chart 9.11 encore en place. Buckets `<prefix>-gitlab-{artifacts,lfs,uploads,packages,mr-diffs,terraform-state,ci-secure-files}`, accès S3 dans les values globales Vault (`backup.s3*`). Copie `mc mirror --preserve` (correspondance : `gitlab-artifacts`, `git-lfs`→`-lfs`, `gitlab-uploads`, `gitlab-packages`, `gitlab-mr-diffs`, `gitlab-terraform-state`, `gitlab-ci-secure-files`), GitLab en maintenance. Puis `global.bucketPrefix` dans le DSC, rendu, sync ; vérifier un artifact, un LFS, une pièce jointe, un package.

## Étape 2 — 19.2.8 (puis étape 3 — 19.5.6, même schéma)

1. Background migrations terminées (SQL ci-dessus).
2. Rendu sur `6ef61734` (étape 3 : `115c7955`). Diff attendu : opérateur (Chart.yaml dependency + version, values `tag`) et `spec.chart.version` du CR. Vérifier la présence de l'annotation `gitlab.io/disable-zero-downtime-upgrade: 'true'` sur le CR (sinon le webhook refuse 9.11 → 10.2 : « one minor release at a time »).
3. Commit/push GitOps, **puis juste avant que l'utilisateur synchronise**, patcher l'opérateur (sinon le diff Argo CD échoue : le webhook de l'ancien opérateur refuse la nouvelle version de chart) :
   ```sh
   kubectl -n dso-gitlab set image deploy/conf-dso-gitlab-operator-controller-manager \
     manager=registry.gitlab.com/gitlab-org/cloud-native/gitlab-operator:<3.4.2|3.5.6>
   kubectl -n dso-gitlab rollout status deploy/conf-dso-gitlab-operator-controller-manager
   kubectl apply --dry-run=server -f <(kubectl -n dso-gitlab get gitlab gitlab -o json | jq '.spec.chart.version="<10.2.8|10.5.7>" | del(.metadata.resourceVersion,.metadata.managedFields,.status,.metadata.annotations["kubectl.kubernetes.io/last-applied-configuration"])')
   ```
   Ne pas patcher trop tôt : un opérateur qui ne supporte pas la version courante du CR l'ignore (`chart version X not found`). Ordre : push → hard refresh Argo → révision cible = nouveau commit (confirmée par l'utilisateur) → `set image`.
   **L'auto-sync peut appliquer le CR tout seul dès que le nouveau webhook l'accepte** (prod, 19.6.3 : CR en 10.6.4 quelques secondes après le `set image`, sans sync manuel) : démarrer le suivi aussitôt.
   Forge GitOps en 502 (Argo ne peut pas lire la révision) : après le `set image`, `kubectl -n dso-gitlab patch gitlab gitlab --type=merge -p '{"spec":{"chart":{"version":"<chart>"}}}'`, puis re-sync Argo quand la forge revient (vu en prod, 18.11.15).
4. Après sync, suivre (Monitor) : CR `Preparing` → jobs `shared-secrets`, `shared-secrets-selfsign`, `migrations-*` → `Running <version>`.
5. **Webservice/Sidekiq — toujours vérifier, quel que soit l'opérateur** : ils restent à `replicas: 0` après les migrations alors que le CR passe `Running` (log opérateur « restoring Webservice and/or Sidekiq replica counts » sans effet ; l'HPA ne remonte jamais depuis 0). Vu avec 3.4.2 (hors-prod, formation), 3.5.5 (hors-prod) et 3.5.6 (formation). Seule exception observée : 3.5.6 en hors-prod a supprimé puis recréé les Deployments (HPA `FailedGetScale` transitoire). Dès que le job migrations est `Complete` :
   ```sh
   kubectl -n dso-gitlab get deploy gitlab-webservice-default gitlab-sidekiq-all-in-1-v2
   kubectl -n dso-gitlab scale deploy gitlab-webservice-default --replicas=2   # prod : 4 (HPA min 4)
   kubectl -n dso-gitlab scale deploy gitlab-sidekiq-all-in-1-v2 --replicas=1  # prod : 2
   ```
   Confirmé en prod avec 3.4.2, 3.5.6 et 3.6.4 : les deux à 0 à chaque palier. Pendant les migrations, filtrer les anciens jobs (même préfixe `gitlab-migrations-*`) pour ne pas prendre un `Complete` d'un palier précédent.
   Le CR peut rester longtemps en `Preparing` après coup (HPA sidekiq qui ajoute/retire des pods pendant la résorption du backlog) alors que `Available=True` : sans gravité.
   Démarrage ~10 min (pull d'image ~5 min + boot Rails ~5 min). Le CR reste `Preparing` jusqu'à ce que tous les pods sidekiq (HPA ↑) soient prêts.
6. Vérifier : readiness tout `ok`, sign_in 200, ingress `gitlab-webservice-default` présent, `kubectl get gateway,httproute -A | grep -i gitlab` vide, image `v19.x.y` attendue.
7. **Background migrations : finaliser au lieu d'attendre** (avec l'accord de l'utilisateur). Au rythme normal (un lot / 2 min, migrations en série), `DeduplicatePipelineIids` (19.2, `ci_pipelines`) annonçait ~5 h en prod. Finalisation synchrone depuis le toolbox de la nouvelle version : script du skill `gitlab-upgrade` (§Finalisation forcée). Prod : 19.2 en 6 min, 19.5 (19 migrations) en 33 s, 19.6 en 3 s, sans coupure. Vérifier ensuite par SQL : aucun 0/1/4/5.
8. **Job backup toolbox en cours pendant la montée** : le cronjob (toutes les 6 h) démarré avec l'image 18.11 plante une fois le schéma 19.x en place (`PG::UndefinedColumn: application_settings…`) et se relance en boucle : il ne peut plus produire de backup cohérent, le supprimer (avec accord). Depuis 4.16 : `concurrencyPolicy: Forbid`, `backoffLimit: 1`.

Durées observées en hors-prod : PG major upgrade ~6 min de coupure ; 19.2.8 ~25 min ; 19.5.x ~25-50 min.
Durées prod (10/12) : PG major ~3 min ; migrations 19.2.8 5 min 38 / 19.5.6 5 min 35 / 19.6.3 4 min 10 ; coupure 8 min / 8 min 30 / 6 min (webservice remonté immédiatement, premier pod prêt ~2 min 30 après le scale, pull workhorse par nœud).

## Après

- `gitlabrunner` en 19.x : chart 0.95.2 dans v4.16.0, commit GitOps séparé `apps/gitlabrunner/`. **Piège quota** : `compute-resources-gitlab` limite `limits.ephemeral-storage` à 4 Gi (runner 2 Gi + `glexporter-redis` 2 Gi) → le rolling update ne peut pas créer le nouveau pod (`exceeded quota`). Contournement : `maxSurge: 0, maxUnavailable: 1` sur `deploy/gitlab-runner` (patch live en prod, à porter dans le socle).
- Supprimer sur accord les PVC orphelins `gitlab-minio`, `redis-data-gitlab-redis-master-0`, `data-gitlab-postgresql-0` (vérifier qu'aucun pod ne les monte).
- Purger les backups PG16 sous `<bucket>/cnpg/pg-cluster-gitlab` après rétention.
- Mettre à jour ce skill avec tout écart constaté.
- Palier suivant 19.8 : quand un opérateur supportera le chart 10.8 (chart 10.6+ exige Kubernetes ≥ 1.30).
