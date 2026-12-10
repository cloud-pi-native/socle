---
name: sonarqube-upgrade
description: Upgrade a socle SonarQube Community Build by bumping sonarqube.chartVersion (e.g. chart 10.8.1 / 24.12 → 2025.6.1 / 25.12 → 2026.1.8 / 26.1 → 2026.5.1005 / 26.10) — DSC change, render, Argo sync, DB migration and plugin checks, one step at a time. Also covers diagnosing a SonarQube pod in CrashLoopBackOff after a restart (JMX javaagent download). Use whenever the user wants to prepare, deploy, resume or review a SonarQube version upgrade ("upgrade sonar", "montée de version sonarqube", "bump sonarqube"), or when SonarQube does not start.
---

# Upgrade SonarQube Community Build (socle)

Référence fonctionnelle : `docs/sonarqube.md` (table des versions, chemin de montée, rendu, retour arrière). Ce skill ajoute le déroulé opérationnel et les incidents vus lors des montées 24.12 → 26.10.

## Règles de travail (non négociables)

- **Commits sans `Co-Authored-By`**, ni dans `socle` ni dans les dépôts GitOps rendus.
- **Le rendu (`ansible-playbook install-gitops.yaml -t apps-files`) est lancé par l'utilisateur** (exige `VAULT_INFRA_TOKEN`, ne jamais le demander ni l'afficher).
- **Ne jamais éditer à la main les fichiers rendus** (`apps/sonarqube/values.yaml`, `Chart.yaml`) : toute modification passe par la DSC ou les templates du socle, puis un rendu.
- Le rendu réécrit d'autres apps : **ne commiter que `apps/sonarqube/`** (+ `apps/global/templates/dsc.yaml` si modifié), `git checkout -- <autres apps>` et le signaler.
- Une étape du chemin à la fois ; l'utilisateur synchronise Argo CD, vérifier le cluster après chaque sync. Namespace `dso-sonarqube`, vérifier `kubectl config current-context` avant toute commande.

## 1. Chemin et versions

Depuis le chart par défaut `10.8.1` (24.12) : `2025.6.1` (25.12.0.117093) → `2026.1.8` (26.1.0.118079) → `2026.5.1005` (26.10.0.133078). Changer d'année impose de passer par la version de décembre, puis par 26.1 (bug 25.12 sur certaines bases).

La version de SonarQube et des trois plugins (`sonar-auth-oidc`, `sonarqube-community-branch-plugin`, `sonar-cnes-report`) est fixée par série de chart dans `sonarqube_community_builds` (`roles/gitops/rendering-apps-files/vars/main.yaml`). Une série absente fait échouer le rendu. Pour une nouvelle série : vérifier d'abord qu'une version du plugin de branches existe pour la version de SonarQube visée (elle doit être **identique**).

## 2. Pré-checks (lecture seule)

```sh
kubectl -n dso-sonarqube get pods
kubectl -n dso-sonarqube get cluster pg-cluster-sonar -o jsonpath='{.status.phase} | lastBackup={.status.lastSuccessfulBackup}{"\n"}'
kubectl -n dso-sonarqube exec sonarqube-sonarqube-0 -- curl -s localhost:9000/api/system/status
kubectl get dsc conf-dso -o jsonpath='{.spec.sonarqube.chartVersion}{"\n"}'
```

- **Sauvegarde CNPG récente et restaurable** : les migrations de schéma ne sont pas réversibles. Comparer `lastSuccessfulBackup` à la date du jour ; au besoin `kubectl cnpg backup -n dso-sonarqube pg-cluster-sonar` et attendre `completed`.
- Hors-ligne : miroir de plugins (`sonarqube.pluginDownloadUrl`) et registre remplis pour **chaque** étape (voir `docs/sonarqube.md`).
- Prévenir les équipes : coupure, scanners en **Java 21** (obligatoire dès 26.8, et dès 25.12 avec `sonar-cnes-report` ≥ 5.0.3), `sonar.token` au lieu de `sonar.password`.

## 3. Pour chaque étape

1. **DSC** : poser `sonarqube.chartVersion: <version>` dans `apps/global/templates/dsc.yaml` du dépôt GitOps, commit + push, sync de l'app `<env>-dso-global`.
2. **Attendre que la DSC du cluster porte la nouvelle valeur** (`kubectl get dsc conf-dso -o jsonpath='{.spec.sonarqube.chartVersion}'`). Le rendu lit la DSC du cluster : lancé trop tôt, il garde l'ancien chart sans erreur et réécrit `dsc.yaml` sans la `chartVersion`.
3. **Rendu** par l'utilisateur, depuis la branche socle qui porte la table de versions.
4. **Vérifier le diff** avant tout commit : `apps/sonarqube/Chart.yaml` à la version cible (chart + dépendance `sonarqube`), `community.buildNumber` attendu dans `values.yaml`, rien d'autre que `apps/sonarqube` et `dsc.yaml`. Sinon ne pas committer.
5. Commit/push de `apps/sonarqube/`, sync de `<env>-dso-sonarqube`. Le StatefulSet est recréé, pas de redémarrage manuel.
6. **Suivi** : pod `sonarqube-sonarqube-0` (init containers `download-webapp`, plugins, `inject-prometheus-exporter`), puis job post-install qui appelle `/api/system/migrate_db` et attend `/api/system/status`. Migration manuelle possible via `<url>/setup`. Sur 26.8+ (Elasticsearch 9), premier démarrage long : réindexation complète.
7. **Vérifications** :
   ```sh
   kubectl -n dso-sonarqube exec sonarqube-sonarqube-0 -- curl -s localhost:9000/api/system/status      # UP + version attendue
   kubectl -n dso-sonarqube exec sonarqube-sonarqube-0 -- curl -s -u "<token>:" localhost:9000/api/system/health   # GREEN
   kubectl -n dso-sonarqube exec sonarqube-sonarqube-0 -- curl -s -u "<token>:" localhost:9000/api/plugins/installed | jq -r '.plugins[]|"\(.key) \(.version)"'
   kubectl -n dso-sonarqube get pod sonarqube-sonarqube-0 -o jsonpath='{.spec.containers[0].image}{"\n"}'
   ```
   Plugins aux versions de la table (OIDC, branch, cnesreport), connexion SSO OK, interface affichée (un échec de `download-webapp` se voit au démarrage). Le flag `-XX:-UseBASE64Intrinsics` (mitigation CVE) doit rester présent dans les options JVM. Si les métriques sont activées : `/metrics` du port exporter répond 200.
8. Étape suivante seulement quand le statut est `UP` sur la version attendue.

À la fin : une analyse de branche et une analyse de MR avec un scanner Java 21.

## Incidents connus

- **CrashLoopBackOff après un simple redémarrage, charts < 2026.5, mode en ligne** : le chart télécharge le javaagent JMX 0.17.2 depuis `repo1.maven.org` avec `curl -s` sans `--fail` ; un 429 (rate limit) est écrit dans le jar et la JVM refuse de démarrer (`Error opening zip file or JAR manifest missing`). Vérifier la taille/le contenu du jar dans le volume de l'init container `inject-prometheus-exporter`. Correctif socle : `prometheusExporter.downloadURL` pointe vers le miroir Google de Maven Central pour ces charts. Supprimer le pod ne suffit pas tant que Maven renvoie 429. Les charts ≥ 2026.5 téléchargent 1.6.0 depuis GitHub Releases avec `--fail` : plus d'override.
- **OpenShift, pod non créé** : `FailedCreate` sur le StatefulSet (SCC) → l'init container ne doit pas fixer d'UID (`global.platform: openshift`). Un test avec un compte admin passe la SCC `privileged` et masque le problème.
- **Heap** : avec les métriques activées, `SONAR_WEB_JAVAOPTS`/`SONAR_CE_JAVAOPTS` remplacent les tailles de heap par défaut (1/4 de la limite mémoire par JVM) : dimensionner `resources` en conséquence.

## Retour arrière

Le schéma migré n'est pas lisible par une version antérieure : remettre l'ancienne `chartVersion` dans la DSC **et** restaurer la sauvegarde d'avant montée (nouveau cluster CNPG en `recovery` ou `pg_restore`). Les données Elasticsearch (`emptyDir`) sont reconstruites au redémarrage.

## Après

- Mettre à jour `docs/sonarqube.md` et ce skill avec toute nouvelle série de chart ou incident.
