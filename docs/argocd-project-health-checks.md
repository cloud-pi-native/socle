# Health checks Argo CD définis par les projets

Argo CD calcule la santé (cœur vert, jaune ou rouge) des ressources qu'il déploie. Pour une ressource personnalisée (CRD) qu'il ne connaît pas, il n'a aucune règle et la considère saine dès qu'elle existe. Un objet géré par un opérateur peut donc afficher un cœur vert alors que l'opérateur est en échec.

Les projets de la Console peuvent fournir eux-mêmes la règle de santé de leurs ressources personnalisées, sous la forme d'un script Lua, sans modification du socle.

## Côté projet : déclarer un health check

Ajoutez à votre dépôt de déploiement (celui synchronisé par Argo CD) une ConfigMap :

- avec le label `argocd.cloud-pi-native.fr/health-check: "true"` ;
- avec trois clés :
  - `group` : le groupe d'API de la ressource, par exemple `keycloak.hostzero.com` ;
  - `kind` : son type, par exemple `KeycloakRealm`, ou `*` pour tous les types du groupe ;
  - `health.lua` : le script, au [format des health checks Argo CD](https://argo-cd.readthedocs.io/en/stable/operator-manual/health/#custom-health-checks).

Le namespace n'a pas d'importance, et la ConfigMap peut se trouver sur n'importe quel cluster de déploiement du projet. Elle doit en revanche être déployée par une Application Argo CD du projet.

Toutes les 5 minutes, la plateforme collecte ces ConfigMaps et publie les scripts dans la configuration d'Argo CD, qui les prend en compte sans redémarrage. Le résultat est écrit sur la ConfigMap, dans l'annotation `argocd.cloud-pi-native.fr/health-check-status`, visible dans l'onglet *Live manifest* d'Argo CD :

- `applied: <group>/<kind>` : le script est actif ;
- `rejected: <raison>` : le script est ignoré, et la raison indique quoi corriger.

> Un health check s'applique à **toutes** les ressources de ce `group`/`kind` gérées par l'instance Argo CD, y compris celles des autres projets. Écrivez une règle générique, qui ne dépend que de l'objet lui-même.

### Exemple : opérateur Keycloak de Hostzero

Les ressources de l'opérateur [Hostzero](https://keycloak-operator.hostzero.com/) exposent `status.ready` et une condition `Ready`. Ce script les marque :

- *Progressing* tant que l'opérateur n'a pas traité la dernière modification ;
- *Healthy* quand `status.ready` vaut `true` ;
- *Degraded* quand la condition `Ready` vaut `False`, par exemple pour CreateFailed ou UpdateFailed.

```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: health-check-keycloak-hostzero
  labels:
    argocd.cloud-pi-native.fr/health-check: "true"
data:
  group: keycloak.hostzero.com
  kind: "*"
  health.lua: |
    local hs = { status = "Progressing", message = "Waiting for the operator to reconcile" }
    if obj.status == nil then
      return hs
    end
    local ready = nil
    if obj.status.conditions ~= nil then
      for _, c in ipairs(obj.status.conditions) do
        if c.type == "Ready" then
          ready = c
        end
      end
    end
    if ready ~= nil and ready.observedGeneration ~= nil and obj.metadata.generation ~= nil
      and ready.observedGeneration < obj.metadata.generation then
      hs.message = "Latest change not yet reconciled by the operator"
      return hs
    end
    if obj.status.ready == true then
      hs.status = "Healthy"
      hs.message = obj.status.message or "Ready"
      return hs
    end
    if ready ~= nil and ready.status == "False" then
      hs.status = "Degraded"
      hs.message = (ready.reason or "NotReady") .. ": " .. (ready.message or obj.status.message or "")
      return hs
    end
    if obj.status.message ~= nil and obj.status.message ~= "" then
      hs.message = obj.status.message
    end
    return hs
```

### Règles d'acceptation

Une ConfigMap est rejetée dans les cas suivants :

| Cas | Raison |
| --- | --- |
| `group`, `kind` ou `health.lua` absent ou invalide | format |
| `health.lua` dépasse 16 Kio | taille |
| Le groupe est réservé à la plateforme (groupes Kubernetes, `argoproj.io`, `cloud-pi-native.fr`, groupes déjà couverts par un health check du socle, liste `reservedGroups` de la DSC) | groupe réservé |
| La ConfigMap n'est pas déployée par une Application Argo CD d'un projet Console, ou l'Application ne déploie pas sur ce cluster | origine |
| Un autre projet a déclaré un health check pour ce groupe d'API avant vous | groupe déjà géré |
| Un même `group`/`kind` est déclaré deux fois par le projet | doublon |

Un groupe d'API appartient au premier projet qui le déclare : sa ConfigMap la plus ancienne l'emporte. Si plusieurs projets utilisent le même opérateur, un seul doit porter le health check, et il bénéficie à tous. Pour transférer un groupe à un autre projet, supprimez la ConfigMap du projet qui le possède.

### Tester un script avant de le pousser

Avec la CLI Argo CD, sur un export YAML de la ressource :

```bash
cat > argocd-cm.yaml <<'YAML'
apiVersion: v1
kind: ConfigMap
metadata:
  name: argocd-cm
data:
  resource.customizations: |
    keycloak.hostzero.com/*:
      health.lua: |
        -- contenu de health.lua, indenté
YAML
argocd admin settings resource-overrides health ma-ressource.yaml --argocd-cm-path argocd-cm.yaml
```

## Côté plateforme : activer la collecte

Dans la DSC :

```yaml
spec:
  argocd:
    projectHealthChecks:
      enabled: true
      # schedule: "*/5 * * * *"
      # reservedGroups:
      #   - "*.example.com"
```

Le rendu GitOps ajoute à l'application `argocd` un CronJob `cpn-ansible-job` qui exécute `post-install/argocd-health-checks.yaml`. À chaque passage, le job :

1. lit les Applications et les secrets de cluster du namespace Argo CD ;
2. liste les ConfigMaps labellisées sur le cluster d'Argo CD et sur chaque cluster déclaré dans Argo CD, avec les identifiants de ce dernier ;
3. applique les règles ci-dessus et réécrit la clé `resource.customizations` d'`argocd-cm`, uniquement si elle change ;
4. annote chaque ConfigMap avec la décision.

Points d'attention :

- Les health checks du socle restent dans des clés dédiées (`resource.customizations.health.<group>_<kind>`), prioritaires pour Argo CD, et le job n'y touche pas. Le socle ne doit pas utiliser la clé `resource.customizations`, qui appartient au job.
- Seuls les clusters authentifiés par jeton (`bearerToken`) ou par certificat client sont lus. Quand un cluster est injoignable, le job réutilise la dernière collecte réussie de ce cluster, conservée dans la ConfigMap `argocd-project-health-checks-cache` du namespace Argo CD : ses health checks restent publiés.
- Le script s'exécute dans le bac à sable Lua d'Argo CD, sans accès au réseau ni au système de fichiers. Un script en erreur ne rend dégradées que les ressources du `group`/`kind` concerné.
- Le job a besoin de lister les secrets du namespace Argo CD, de gérer `argocd-cm` et sa ConfigMap de cache pour lire les identifiants des clusters, et de lister et annoter les ConfigMaps du cluster d'Argo CD.
