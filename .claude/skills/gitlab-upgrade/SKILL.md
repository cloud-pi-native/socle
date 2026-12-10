---
name: gitlab-upgrade
description: Routine GitLab upgrade in the socle (minor/patch within 19.x, e.g. 19.5.6 → 19.6.1) — pick a compatible chart/operator pair, bump releases.yaml + versions.md, adapt renamed operator/chart values, then roll it out on an environment (background migrations, operator pre-patch, webservice/sidekiq scale-up). Use whenever the user wants to bump, prepare, deploy, or review a GitLab version upgrade in socle ("upgrade gitlab", "montée de version gitlab", "bump gitlab 19.x"). For an environment still on 18.x, use gitlab-19-upgrade first.
---

# Upgrade GitLab (socle, palier courant)

Extrait des montées 19.2.8 → 19.5.6 → 19.6.1 (branches `feat/gitlab-19`, `feat/gitlab-19.6`). Un environnement encore en 18.x passe d'abord par le skill `gitlab-19-upgrade` (PG17, Valkey, MinIO→S3).

## Règles de travail (non négociables)

- **Commits sans `Co-Authored-By`**, ni dans `socle` ni dans les dépôts GitOps rendus. Style : `feat(gitlab): upgrade to GitLab X.Y.Z (chart A.B.C, operator D.E.F)` + corps expliquant contraintes de compatibilité et renommages.
- Une branche `feat/gitlab-X.Y` depuis `main`.
- **Le rendu (`ansible-playbook install-gitops.yaml`) est lancé par l'utilisateur** (exige `VAULT_INFRA_TOKEN`, ne jamais le demander ni l'afficher).
- Le rendu réécrit d'autres apps : **ne commiter que `apps/gitlab/`** dans le dépôt GitOps, `git checkout -- <autres apps>` et le signaler.
- L'utilisateur synchronise Argo CD ; vérifier le cluster après chaque sync. Namespace `dso-gitlab`, vérifier `kubectl config current-context` avant toute commande (accès expiré → demander de se reconnecter).

## 1. Choisir les versions

1. **Paliers obligatoires** : `https://docs.gitlab.com/update/upgrade_paths/` — ne jamais sauter un required stop (19.2, 19.5, 19.8…). Un saut de mineure par montée côté opérateur (sinon annotation `gitlab.io/disable-zero-downtime-upgrade: 'true'` sur le CR, déjà posée par le socle).
2. **Chart → GitLab** : `appVersion` dans `https://charts.gitlab.io/index.yaml` (ex. 10.5.7 = 19.5.6, 10.6.1 = 19.6.1). Prendre le dernier patch de la mineure visée.
3. **Opérateur ↔ chart** : `curl -s https://gitlab.com/gitlab-org/cloud-native/gitlab-operator/-/raw/<tag>/CHART_VERSIONS`. L'opérateur doit supporter **à la fois** la version de chart actuelle de l'env (sinon il ignore le CR : `chart version X not found`) **et** la cible. Piège vu en 3.6.1 : supporte 10.6.1/10.5.9/10.4.11 mais **plus 10.5.7** → un env en 10.5.7 ne peut pas passer directement par 3.6.1 sans patch-up intermédiaire en 10.5.9, ou alors appliquer chart + opérateur dans le même sync (cf. §3.3).
   Historique : 3.1.6 → 9.11.16/10.0/10.1 ; 3.4.2 → 10.2.8/10.3/10.4 ; 3.5.6 → 10.3.11/10.4.9/10.5.7 ; 3.6.1 → 10.4.11/10.5.9/10.6.1 ; 3.6.3 → 10.4.13/10.5.11/10.6.3 (plus 10.6.1 : 10.6.1 → 10.6.3 impose le swap opérateur dans la foulée du sync) ; 3.6.4 → 10.4.14/10.5.12/10.6.4 (prod 09/12 : 10.6.1 → 10.6.4 directement avec 3.6.1 → 3.6.4, ordre §3.3 respecté, sans incident).
4. **Contraintes plateforme** : chart 10.6+ exige Kubernetes ≥ 1.30 (`kubectl version`). PostgreSQL 17 requis depuis 19.0.

## 2. Modifier le socle

Fichiers touchés à chaque montée :
- `roles/socle-config/files/releases.yaml` : `spec.gitlab.chartVersion` et `spec.gitlabOperator.chartVersion`.
- `versions.md` : lignes `gitlab` (app = GitLab, chart) et `gitlabOperator` (app = chart = version opérateur).

Puis lire les changements upstream et les reporter dans les templates :
- **Values du chart opérateur** → `roles/gitops/rendering-apps-files/templates/gitlab/values/00-main.j2` (bloc `gitlab:` = dépendance opérateur). Comparer `values.yaml` entre tags : `git diff` sur `https://gitlab.com/gitlab-org/cloud-native/gitlab-operator/-/raw/<tag>/deploy/chart/values.yaml`. Ex. 3.6.0 : `extraEnvs` → `extraEnv`.
- **Values du chart GitLab** (CR `GitLab`) → `roles/gitops/rendering-apps-files/gitlab/values/*.j2`. Lire `https://docs.gitlab.com/charts/releases/<major>_0/` et le CHANGELOG du chart pour les clés renommées/supprimées/nouveaux défauts. Rappel : seules les clés `global.*` lues par le chart comptent (ex. KAS ne se désactive que via `global.kas.enabled: false`, `gitlab.kas.enabled` est ignoré).
- Après rendu, vérifier sur le dépôt GitOps qu'aucun template obsolète ne traîne (le rendu ne supprime pas les fichiers retirés du socle).

## 3. Déployer sur un environnement

1. **Pré-checks** (lecture seule) :
   ```sh
   kubectl -n dso-gitlab get gitlab gitlab -o jsonpath='{.spec.chart.version} {.status.phase} {.status.version}{"\n"}'
   kubectl -n dso-gitlab get cluster pg-cluster-gitlab -o jsonpath='{.status.phase} | {.status.image} | lastBackup={.status.lastSuccessfulBackup}{"\n"}'
   P=$(kubectl -n dso-gitlab get cluster pg-cluster-gitlab -o jsonpath='{.status.currentPrimary}')
   kubectl -n dso-gitlab exec $P -c postgres -- psql -U postgres -d gitlabhq_production -tAc \
     "select status, count(*) from batched_background_migrations group by status order by 1;"
   ```
      **Backups CNPG** : comparer `lastSuccessfulBackup` à la date du jour (la condition `LastBackupSucceeded` reste verte même bloquée). Un Backup `velero-triggered-*` resté en `started` sans barman bloque toute la file (vu en hors-prod, 13 jours sans backup) : `kubectl -n dso-gitlab get backup -o json | jq -r '.items[]|select(.status.phase=="started" or (.status.phase|not))|.metadata.name'`. Supprimer l'orphelin + la file (un par un, `while read` : zsh ne découpe pas `$var` et un delete groupé dépasse la limite d’URL du proxy d’accès), puis Backup à la demande et attendre `completed` avant le sync.
   Statuts : 0 paused, 1 **active**, 3 finished, 4 **failed**, 5 finalizing, 6 finalized. Feu vert = aucun 0/1/4/5 (indispensable avant un required stop). Préférer SQL direct à `gitlab-rails runner`. Noter les pods déjà en erreur avant l'upgrade.
2. **Rendu** sur le commit socle (par l'utilisateur). Vérifier la branche socle : un patch local propre à un env (ex. CRD multizone hors-prod) part dans le `global` des autres envs. Diff attendu dans `apps/gitlab/` : version dépendance opérateur dans `Chart.yaml`, `tag` opérateur dans les values, `spec.chart.version` du CR, + renommages éventuels. Commit GitOps de `apps/gitlab/` uniquement, **sans push** : les apps `*-dso-gitlab` (instance `infra-argo`, cluster exploitation) sont en **auto-sync** (prune, sans selfHeal), le push déclenche le sync.
3. **Pré-patch de l'opérateur juste avant le sync** (sinon le diff Argo CD échoue : le webhook de l'ancien opérateur refuse la nouvelle version de chart) :
   ```sh
   kubectl -n dso-gitlab set image deploy/conf-dso-gitlab-operator-controller-manager \
     manager=registry.gitlab.com/gitlab-org/cloud-native/gitlab-operator:<op-version>
   kubectl -n dso-gitlab rollout status deploy/conf-dso-gitlab-operator-controller-manager
   kubectl apply --dry-run=server -f <(kubectl -n dso-gitlab get gitlab gitlab -o json | jq '.spec.chart.version="<chart-version>" | del(.metadata.resourceVersion,.metadata.managedFields,.status,.metadata.annotations["kubectl.kubernetes.io/last-applied-configuration"])')
   ```
   Dès le `set image`, l'auto-sync peut appliquer le CR seul (prod 10/12, 10.5.7 → 10.6.4) : lancer le suivi immédiatement.
   **Ordre impératif avec l'auto-sync** : `git push` → `kubectl -n infra-argo annotate application <env>-dso-gitlab argocd.argoproj.io/refresh=hard --overwrite` → attendre `.status.sync.revision` = nouveau commit → `set image` opérateur → refresh. Si on change l'image avant que la cible Argo soit le nouveau commit, l'auto-sync réapplique l'ancienne révision (opérateur revient à l'ancienne version) ; et si le nouvel opérateur ne supporte plus la version courante du CR, ce sync de l'ancienne révision boucle en `ComparisonError` (webhook) jusqu'à Terminate manuel (vu hors-prod 08/12, 3.6.1→3.6.3).
4. **Suivi** (Monitor) : CR `Preparing` → jobs `shared-secrets`, `shared-secrets-selfsign`, `migrations-*` → `Running <version>`. Job `migrations-*` en Failed → le supprimer, l'opérateur le relance.
5. **Webservice/Sidekiq — toujours vérifier** : ils restent souvent à `replicas: 0` après les migrations (vu avec 3.4.2, 3.5.5, 3.5.6 et de nouveau avec 3.6.4 en prod ; avec 3.6.3 ils sont remontés seuls ; l'HPA ne remonte jamais depuis 0). Avec 3.6.4 en hors-prod (09/12 ; formation, elle, scalée à 0 comme d'habitude), l'opérateur les a même **supprimés** pendant les migrations (`object deleted` dans ses logs, HPA conservés) puis recréés seuls à la fin : un deployment absent pendant les migrations n'est pas une anomalie. Pendant ce temps, le hook PostSync `*-cpn-ansible-job` part en CrashLoopBackOff (`Connection refused` sur l'API) : normal, il passe seul une fois webservice prêt (`backoffLimit` 60), ne pas le supprimer. Dès que le job migrations est `Complete` :
   ```sh
   kubectl -n dso-gitlab get deploy gitlab-webservice-default gitlab-sidekiq-all-in-1-v2
   kubectl -n dso-gitlab scale deploy gitlab-webservice-default --replicas=2
   kubectl -n dso-gitlab scale deploy gitlab-sidekiq-all-in-1-v2 --replicas=1
   ```
   Démarrage ~10 min (pull ~5 min + boot Rails ~5 min). Le CR peut rester `Preparing` (HPA sidekiq) alors que `Available=True` : sans gravité. Après migration l'HPA monte sidekiq à 3-4 (CPU élevé) ; boot Rails sidekiq ~7 min en hors-prod, la liveness (300 s + 3×60 s) peut le tuer une fois : un restart isolé est normal.
6. **Vérifications** : `kubectl -n dso-gitlab exec deploy/gitlab-webservice-default -c webservice -- curl -s 'http://localhost:8080/-/readiness?all=1'` tout `ok`, page sign_in 200, ingress `gitlab-webservice-default` présent, `kubectl get gateway,httproute -A | grep -i gitlab` vide, image `v<version>` attendue, pas de pods KAS.
7. Attendre la fin des background migrations de la nouvelle version avant tout palier suivant — ou les **finaliser** (ci-dessous).
8. Un job `gitlab-toolbox-backup-*` démarré avec l'ancienne image avant la montée plante ensuite (`PG::UndefinedColumn`) : le supprimer (avec accord).

### Finalisation forcée des background migrations

Rythme normal : un lot toutes les 2 min, migrations en série → des heures sur une grosse table. Avec l'accord de l'utilisateur, finaliser depuis le toolbox de la **nouvelle** version (pod `-l app=toolbox` hors `backup`, il change à chaque palier) : `kubectl cp` du script puis `gitlab-rails runner /tmp/finalize.rb` en arrière-plan, supprimer le fichier ensuite. Prod 10/12 : 19.2 en 6 min (au lieu de ~5 h), 19.5 en 33 s, 19.6 en 3 s, sans coupure.
```ruby
$stdout.sync = true
Gitlab::Database::EachDatabase.each_connection do |conn, db|
  Gitlab::Database::SharedModel.using_connection(conn) do
    Gitlab::Database::BackgroundMigration::BatchedMigration.where(status: [0, 1, 4, 5]).order(:id).each do |m|
      puts "#{Time.now.strftime('%T')} [#{db}] finalize #{m.id} #{m.job_class_name} #{m.table_name}"
      Gitlab::Database::BackgroundMigration::BatchedMigrationRunner.new(connection: conn)
        .finalize(m.job_class_name, m.table_name, m.column_name, m.job_arguments)
      puts "  -> #{m.reload.status_name}"
    end
  end
end
```
Vérifier ensuite par SQL : aucun 0/1/4/5.

Durées observées (hors-prod) : 19.2.8 ~25 min ; 19.5.x ~25-50 min ; 19.6.1→19.6.2 ~25 min (sync → sidekiq prêt), coupure ~15 min. Prod dso-prod 10/12 (18.11.15 → 19.2.8 → 19.5.6 → 19.6.3) : migrations 5 min 38 / 5 min 35 / 4 min 10, coupures 8 / 8,5 / 6 min, webservice 4 + sidekiq 2 remontés à la main à chaque palier. Prod 19.6.1→19.6.3 : migrations ~5 min, webservice/sidekiq remontés à la main, prêts 6 min après le scale ; coupure ~11 min (11:13 → 11:24).

## Après

- `gitlabrunner` : aligner la mineure du runner (`releases.yaml` `spec.gitlabrunner.chartVersion`, commit séparé `feat(gitlabrunner): ...`). Le quota `compute-resources-gitlab` (`limits.ephemeral-storage` 4 Gi) bloque le rolling update du runner → `maxSurge: 0` sur `deploy/gitlab-runner`.
- Rappeler à l'utilisateur de réactiver les runners s'ils ont été mis en pause.
- Mettre à jour ce skill avec les nouvelles compatibilités opérateur/chart et tout incident.
