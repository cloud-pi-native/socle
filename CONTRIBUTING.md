# Contribuer au socle Cloud Pi Native (CPIN)

Merci de contribuer au socle de la plateforme Cloud Pi Native. Ce guide
s'applique à toutes les contributions : rôles Ansible, rendu GitOps,
configuration (`DsoSocleConfig`), versions de charts et d'images, dépendances
ou documentation.

## Principes

Le socle installe et maintient les services de l'offre Cloud Pi Native (Argo CD,
GitLab, Keycloak, Vault, Harbor, Nexus, SonarQube, Console, observabilité…) sur
Kubernetes et OpenShift. Il s'appuie sur Ansible et sur un déploiement GitOps
piloté par Argo CD. Il doit garantir des installations reproductibles,
sécurisées et maintenables, y compris en environnement déconnecté (air gap),
et des montées de version sans perte de données.

Avant toute implémentation, une évolution doit montrer qu'elle s'aligne sur
cette vision. Une contribution qui ne sert pas l'offre, son architecture ou sa
feuille de route ne peut pas être acceptée.

## Qualifier le sujet avant de développer

Toute contribution de code ou de configuration doit être liée à une
[issue](https://github.com/cloud-pi-native/socle/issues). L'issue décrit :

- le besoin et son lien avec la vision produit ou la feuille de route ;
- le périmètre fonctionnel et technique, avec les outils et environnements concernés ;
- les critères d'acceptation ;
- les impacts connus sur la sécurité, la configuration `dsc` (nouveaux champs,
  valeurs par défaut modifiées, champs supprimés), les données et sauvegardes,
  l'exploitation (montée de version, interruption de service, retour arrière),
  le mode déconnecté et la documentation.

Pour corriger un bug, l'issue indique de préférence :

- la version du socle ;
- la distribution et la version de Kubernetes ou d'OpenShift ;
- les extraits utiles de la configuration `dsc`, anonymisés ;
- les logs ou événements observés ;
- une procédure de reproduction.

Si ces éléments ne s'appliquent pas, leur absence ne bloque pas la
contribution.

Seules les contributions purement documentaires ou typographiques, sans impact
fonctionnel, peuvent se passer d'issue. Le contrôle de périmètre et les
exigences de qualité s'appliquent quand même, à leur mesure.

## Respecter le périmètre

Une pull request ne contient que les changements nécessaires au sujet de son
issue. Les commits, fichiers ou changements sans rapport direct sont rejetés.
Proposez-les à part, avec leur propre issue.

La description de la pull request présente :

- le comportement modifié ;
- les environnements sur lesquels la modification a été testée ;
- les actions demandées aux exploitants (modification de la configuration
  `dsc`, opération manuelle, ordre de synchronisation Argo CD, interruption de
  service) ;
- la procédure de retour arrière si elle n'est pas triviale.

## Contribuer depuis un fork

Les contributeurs extérieurs à l'organisation proposent leur contribution
depuis un fork. Créez la branche sur le fork, poussez-y vos commits, puis
ouvrez la pull request vers `main`. Gardez la branche à jour avec `main`.

Les workflows déclenchés par un contributeur extérieur peuvent attendre
l'approbation d'un mainteneur. Si votre run reste en attente
(`action_required`), signalez-le dans la pull request : un mainteneur
l'approuvera depuis l'onglet Actions.

## Obtenir les validations requises

L'équipe CPIN doit approuver explicitement, dans tous les cas :

- l'ajout ou la montée de version d'un chart Helm ou d'une image, dans
  `roles/socle-config/files/releases.yaml` ;
- l'ajout, la suppression ou la montée de version d'une dépendance Python
  (`pyproject.toml`, `uv.lock`), d'une collection Ansible ou d'une dépendance
  Node.js (`package.json`, `pnpm-lock.yaml`) ;
- toute modification du schéma ou des valeurs par défaut de la configuration
  `dsc` (`roles/socle-config/files/cr-conf-dso-default.yaml`) ;
- tout autre changement qui touche la chaîne d'approvisionnement, la sécurité
  ou la maintenance.

Une correction de bug ou un changement trivial reste soumis au contrôle de
périmètre, à la revue de code et aux contrôles qualité. Si une correction de
bug ajoute une dépendance ou change une version, l'équipe CPIN doit donc
l'approuver explicitement.

## Respecter l'architecture du socle

Respectez les conventions de la zone que vous modifiez :

- les rôles Ansible sous `roles/` doivent rester idempotents : une seconde
  exécution ne doit rien modifier ;
- les applications sont déployées par Argo CD à partir du rendu GitOps
  (`roles/gitops`). N'introduisez pas de déploiement impératif (`kubectl
  apply`, `helm install`) pour ce qui peut être rendu et synchronisé ;
- tout nouveau paramètre passe par la configuration `dsc`, avec une valeur par
  défaut compatible avec les installations existantes ;
- toute version de chart ou d'image modifiée dans `releases.yaml` doit l'être
  aussi dans [versions.md](versions.md), dans la même pull request ;
- les images et les registres restent configurables, pour le mode déconnecté et
  les registres privés ;
- les modifications restent compatibles avec Kubernetes et OpenShift, sauf
  limitation documentée ;
- aucun secret, certificat ou identifiant ne doit être versionné. Les secrets
  sont générés ou lus dans Vault.

Si un changement exige une opération lors de la montée de version (migration
de données, montée de version majeure de PostgreSQL, ressource à supprimer,
synchronisation dans un ordre précis), documentez la procédure, sauvegarde et
retour arrière compris, dans le [README](README.md) ou dans `docs/`.

## Contrôler la qualité

Avant de soumettre, lancez les contrôles adaptés à votre modification :

```bash
pnpm install && pnpm run lint
ansible-lint
```

La CI exécute `pnpm run lint`. `ansible-lint` est configuré dans le dépôt
(`.ansible-lint`) et fortement recommandé dès qu'un rôle est modifié.

Testez toute modification fonctionnelle sur un environnement hors production :
installation neuve si elle est concernée, et surtout mise à jour d'une
installation existante. Vérifiez le diff Argo CD avant de synchroniser. Vous
pouvez activer les tests d'intégration avec `dsc.tests.installEnabled` (voir
[Tests d'intégration](README.md#tests-dintégration)).

Respectez aussi les hooks Husky (lint-staged, commitlint) et la CI. Les
messages de commit suivent les
[Conventional Commits](https://www.conventionalcommits.org/fr/v1.0.0/) et sont
rédigés en anglais. Release-please s'en sert pour produire le
[CHANGELOG](CHANGELOG.md) et le numéro de version. Ne modifiez donc pas
`CHANGELOG.md` ni la version de `package.json` à la main. Signalez tout
changement qui demande une action de l'exploitant avec `!` ou le pied de page
`BREAKING CHANGE:`.

Rebasez votre branche sur `origin/main` avant de demander la fusion. En cas de
conflit, rebasez la branche sur sa branche cible et intégrez les corrections
dans les commits concernés. N'ajoutez pas de commit de fusion et ne regroupez
pas des commits indépendants. Ne forcez jamais la publication sur `main`. Sur
une branche de pull request rebasée, utilisez uniquement `--force-with-lease`,
après vous être coordonné avec ses autres contributeurs.

## Documents de référence

Consultez les références utiles et citez-les dans l'issue :

- la [documentation publique Cloud Pi Native](https://github.com/cloud-pi-native/documentation),
  notamment l'[introduction de la plateforme](https://github.com/cloud-pi-native/documentation/blob/main/docs/platform/introduction.md)
  et la [feuille de route](https://github.com/cloud-pi-native/documentation/blob/main/docs/platform/roadmap.md) ;
- le [README](README.md), le [guide d'installation](INSTALL.md) et les
  [prérequis du cluster](cluster-requirements.md) ;
- le [tableau des versions](versions.md) ;
- les [conventions de la Fabrique Numérique](https://docs.fabrique-numerique.fr/conventions/nommage.html).

La feuille de route publique est en cours de rédaction. Tant qu'elle n'est pas
disponible, la qualification n'est pas bloquée : l'issue doit alors justifier
brièvement le besoin au regard de la vision produit.
