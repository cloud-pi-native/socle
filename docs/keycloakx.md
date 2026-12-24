# Keycloak (keycloakx) : passage de 26.7.x à 26.8.x

Le passage de Keycloak 26.7.x à 26.8.x (chart `keycloakx` 7.4.x) modifie le schéma de la base. Il a deux conséquences :

- aucun retour en 26.7 n'est possible sur une base migrée : le retour arrière passe par une restauration ;
- Keycloak ne supporte pas d'avoir des pods 26.7 et 26.8 dans le même cluster : il faut arrêter **tous** les pods 26.7 avant que les manifests 26.8 soient publiés.

Le SSO est coupé entre l'arrêt des pods 26.7 et le démarrage du premier pod 26.8, qui migre la base. Comptez quelques minutes.

Dans les commandes ci-dessous, `<ns>` est le namespace de Keycloak (`dso-keycloak` par défaut), `<sts>` le StatefulSet (`dsc.keycloakx.subDomain`, `keycloak` par défaut) et `<app>` l'application Argo CD `keycloakx` de l'environnement.

## 1. Sauvegardes

Faites les deux sauvegardes ci-dessous. Le dump logique permet une restauration en place, sans recréer le cluster CNPG.

**Backup physique CNPG.** Il n'est possible que si une destination de sauvegarde est configurée : `dsc.global.backup.cnpg.enabled` vaut `false` par défaut. Vérifiez-le d'abord :

```sh
kubectl get cluster -n <ns> pg-cluster-keycloak \
  -o jsonpath='{.spec.backup.barmanObjectStore.destinationPath} | lastBackup={.status.lastSuccessfulBackup}{"\n"}'
```

Si la destination est vide, passez directement au dump logique. Sinon, lancez le backup et attendez qu'il soit `completed` :

```sh
kubectl cnpg backup pg-cluster-keycloak -n <ns> --backup-name pre-kc-26-8-manual
kubectl get backup -n <ns> pre-kc-26-8-manual -w
```

**Dump logique**, à faire dans tous les cas, sur le primaire :

```sh
PRIMARY=$(kubectl get cluster -n <ns> pg-cluster-keycloak -o jsonpath='{.status.currentPrimary}')
kubectl exec -n <ns> "$PRIMARY" -c postgres -- pg_dump -U postgres -Fc -d keycloak > keycloak-pre-26-8.dump
pg_restore -l keycloak-pre-26-8.dump | head   # le fichier doit être lisible et non vide
```

Ne poursuivez pas sans au moins une sauvegarde restaurable.

## 2. Montée de version

1. Préparez le commit GitOps (render du socle), **sans le pousser**.

2. Vérifiez que l'application `<app>` a déjà été synchronisée sur la révision HEAD du dépôt GitOps :

   ```sh
   kubectl get application -n <argocd-ns> <app> \
     -o jsonpath='{.status.sync.revision} {.status.operationState.syncResult.revision}{"\n"}'
   ```

   Les deux révisions doivent être identiques. Si elles diffèrent, lancez un sync manuel sur HEAD (`argocd app sync <app> --revision <HEAD>`) et attendez la fin, job de post-configuration compris.

   Pourquoi : l'ApplicationSet impose `automated.prune: true` à chaque application (le changer sur l'application ne tient pas). Sans `selfHeal`, Argo CD ne resynchronise pas une révision qu'il a déjà synchronisée. En revanche, si la dernière synchronisation porte sur une révision plus ancienne, le premier écart venu (le scale à 0) déclenche un auto-sync qui remet les réplicas. Si `selfHeal` est activé sur l'environnement, suspendez l'auto-sync au niveau de l'ApplicationSet (voir la [documentation Argo CD](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/#temporarily-toggling-auto-sync-for-applications-managed-by-applicationsets)).

3. Arrêtez Keycloak et attendez qu'il ne reste **aucun** pod, y compris en cours d'arrêt :

   ```sh
   kubectl scale sts -n <ns> <sts> --replicas=0
   kubectl wait -n <ns> --for=delete pod -l app.kubernetes.io/name=keycloakx --timeout=5m
   sleep 30
   kubectl get sts -n <ns> <sts> -o jsonpath='{.spec.replicas}/{.status.replicas}{"\n"}'   # attendu : 0/0
   kubectl get pods -n <ns> -l app.kubernetes.io/name=keycloakx                           # attendu : aucun pod
   ```

   Si les réplicas sont remontés, reprenez l'étape 2.

4. Poussez le commit GitOps, puis rafraîchissez l'application. Le sync recrée les pods en 26.8 : le premier migre la base (`Updating database`, puis `Migrating older model to 26.8.x` dans ses logs), puis les autres rejoignent le cluster.

5. Vérifiez :
   - les pods sont Ready et le cluster Infinispan a le bon nombre de membres (`ISPN000094` dans les logs) ;
   - le job de post-configuration a réussi ;
   - l'issuer de `/realms/<realm>/.well-known/openid-configuration` est inchangé ;
   - le SSO fonctionne sur les outils et la console.

## 3. Retour arrière

Gardez Keycloak à l'arrêt pendant toute la restauration : un pod 26.8 qui démarre sur la base restaurée la migrerait à nouveau.

1. Arrêtez Keycloak et attendez qu'il ne reste aucun pod (étape 2.3). Sans nouveau commit, Argo CD ne republie pas les manifests 26.8 (voir l'étape 2.2).

2. Restaurez la base :
   - **depuis le dump logique**, en place :

     ```sh
     PRIMARY=$(kubectl get cluster -n <ns> pg-cluster-keycloak -o jsonpath='{.status.currentPrimary}')
     kubectl exec -i -n <ns> "$PRIMARY" -c postgres -- pg_restore -U postgres -d keycloak --clean --if-exists --no-owner --role=keycloak < keycloak-pre-26-8.dump
     ```

   - **ou depuis le backup CNPG** : recréez le cluster avec un bootstrap `recovery` sur le backup `pre-kc-26-8-manual`. Le cluster restauré doit archiver ses WAL dans une destination distincte de l'ancienne archive, via `dsc.keycloakx.cnpg.backupPath` (voir [#1186](https://github.com/cloud-pi-native/socle/pull/1186)).

3. Poussez le revert du commit GitOps (chart 7.2.3, image 26.7.2). Le sync redémarre Keycloak en 26.7 sur la base restaurée.

4. Validez le SSO et le job de post-configuration avant de reprendre toute autre opération.

## 4. Changements de la 26.8 à connaître

- Depuis la 26.8.2, l'API admin exige le client scope `kc-admin-api`. `admin-cli`, utilisé par le job de post-configuration et par la console, le reçoit automatiquement. Un client d'administration personnalisé doit en revanche se le voir attribuer, sinon ses appels reçoivent une 401.
- Depuis la 26.8.1, STARTTLS est obligatoire quand il est activé (`dsc.global.smtp.starttlsEnabled`) : le relais SMTP doit l'annoncer.
- Depuis la 26.8.0, le nom de nœud Infinispan est aléatoire à chaque démarrage. Le socle le fixe au nom du pod (`KC_CACHE_EMBEDDED_NODE_NAME`).

Voir le [guide de migration Keycloak](https://www.keycloak.org/docs/26.8.4/upgrading/).
