# Changelog

## [4.17.1](https://github.com/cloud-pi-native/socle/compare/v4.17.0...v4.17.1) (2026-12-29)


### Bug Fixes

* **console:** upgrade dso-env chart 1.9.8 ([527ffcb](https://github.com/cloud-pi-native/socle/commit/527ffcbf9087028ca489332da7dd2fc54493bb8f))

## [4.17.0](https://github.com/cloud-pi-native/socle/compare/v4.16.0...v4.17.0) (2026-12-24)


### Features

* **console:** upgrade cpn-console chart to 3.0.9 (console v10) ([de07970](https://github.com/cloud-pi-native/socle/commit/de079704c8f6573722c410bdc50d7b059229b175))
* **gitlab:** upgrade to GitLab 19.6.4 (chart 10.6.5, operator 3.6.5) ([c65906c](https://github.com/cloud-pi-native/socle/commit/c65906c96170e087fdfb267818f8690c4fc5b9fe))
* **keycloakx:** bump Keycloak to 26.8.4 ([dab3220](https://github.com/cloud-pi-native/socle/commit/dab32202fa19bd58ffe2bfbdd3ce9d557a9356e7))
* **keycloakx:** upgrade Keycloak to 26.8.3 (chart 7.4.1) ([c3f367c](https://github.com/cloud-pi-native/socle/commit/c3f367cb2de4df5163ae2034384f81398a73fa5f))


### Bug Fixes

* **console:** drop legacy server and strangler config after chart v3 ([984457a](https://github.com/cloud-pi-native/socle/commit/984457a8f7f8ea6d4e7756102df2669a4680b20f))
* **keycloakx:** pass the platform proxy to the Keycloak container ([e9aca7e](https://github.com/cloud-pi-native/socle/commit/e9aca7e814d5ed925c758e3062796d998952a669))

## [4.16.0](https://github.com/cloud-pi-native/socle/compare/v4.15.1...v4.16.0) (2026-12-10)


### Features

* **gitlabrunner:** upgrade chart 0.95.2 (runner 19.6.2) ([b5ccbae](https://github.com/cloud-pi-native/socle/commit/b5ccbae0d203c713018520a768881b8f8a79e5c1))
* **gitlab:** upgrade to GitLab 19.6.2 (chart 10.6.3, operator 3.6.3) ([e587d01](https://github.com/cloud-pi-native/socle/commit/e587d01b9e2ae1c3b7fd428a143df93bf2b0157f))
* **gitlab:** upgrade to GitLab 19.6.3 (chart 10.6.4, operator 3.6.4) ([96c3fd6](https://github.com/cloud-pi-native/socle/commit/96c3fd67ccac0e7cce1ca387ed35649ff97f8643))
* **keycloakx:** add adminIngressBlocked to block /admin ingress ([4b3e255](https://github.com/cloud-pi-native/socle/commit/4b3e2552417d797d4763011890a80d778a9c73b9))
* **sonarqube:** pin Community Build per chart series and support 26.10 ([ac5af2e](https://github.com/cloud-pi-native/socle/commit/ac5af2e0f1a0b7a494838ae36b3d7a77ece7d51e))
* **sonarqube:** render Community Build values for chart &gt;= 2025.6.0 ([c7273cc](https://github.com/cloud-pi-native/socle/commit/c7273cced6efe8e3f5f685b26fcbb2e0c032090e))


### Bug Fixes

* **sonarqube:** download the branch plugin webapp with curl through the proxy ([f213e97](https://github.com/cloud-pi-native/socle/commit/f213e97b86a5ddb53e5151c644f02ee229ff89f1))
* **sonarqube:** download the JMX javaagent from the Google Maven mirror for charts &lt; 2026.5 ([70f7f6f](https://github.com/cloud-pi-native/socle/commit/70f7f6fb111ad4c40bc482c730a0088bf9d34c9c))
* **sonarqube:** let OpenShift assign the download-webapp init container UID ([aa7539d](https://github.com/cloud-pi-native/socle/commit/aa7539d095c5b8491dc86b182ba0bb181f1dd110))

## [4.15.1](https://github.com/cloud-pi-native/socle/compare/v4.15.0...v4.15.1) (2026-11-24)


### Bug Fixes

* **cnpg:** disable default S3 checksums for barman-cloud (cluster chart 0.4.0) ([02f7391](https://github.com/cloud-pi-native/socle/commit/02f7391afcbc4023e07628ca9ab14bcbab2a7d9c))

## [4.15.0](https://github.com/cloud-pi-native/socle/compare/v4.14.1...v4.15.0) (2026-11-24)


### Features

* **cnpg:** make the CNPG backup path configurable for every application ([8ab42e2](https://github.com/cloud-pi-native/socle/commit/8ab42e2c3b6ac60572ed892bd78aabf5f1dd5333))
* **gitlab:** prepare GitLab 19 prerequisites on 18.11 ([8229fc8](https://github.com/cloud-pi-native/socle/commit/8229fc80e9a23fe00dac93fa8882d5f031b252e8))
* **gitlabrunner:** upgrade chart 0.94.3 (runner 19.5.3) ([65a2e13](https://github.com/cloud-pi-native/socle/commit/65a2e136c7fc4fbc5e14abf33c3957585b676a4f))
* **gitlab:** upgrade to GitLab 19.6.1 (chart 10.6.1, operator 3.6.1) ([99966e9](https://github.com/cloud-pi-native/socle/commit/99966e9f60ebfe79a15cf9014936355b52d2989a))
* **keycloakx:** make the CNPG backup path configurable ([1c868c5](https://github.com/cloud-pi-native/socle/commit/1c868c525ac5af4522be0cc4d40b0c410f570141))
* upgrade gitlab 19.2.8 ([88999be](https://github.com/cloud-pi-native/socle/commit/88999beff422a21ecfbfc02e4829ab498307c9f2))
* upgrade gitlab 19.5.6 ([c18d473](https://github.com/cloud-pi-native/socle/commit/c18d4734a10e5cb8a297f02f89f2173f90c9add5))


### Bug Fixes

* **gitlab:** disable PostgreSQL JIT before the PostgreSQL 17 major upgrade ([3ce8b46](https://github.com/cloud-pi-native/socle/commit/3ce8b46287dc342c74a12c9cddc6efbf070f2581))
* **gitlab:** make the toolbox backup succeed with external object storage ([d927fbf](https://github.com/cloud-pi-native/socle/commit/d927fbfd78d5191f1ca64efc8c4154c678f4057b)), closes [#1188](https://github.com/cloud-pi-native/socle/issues/1188)
* **gitlab:** really disable KAS with global.kas.enabled ([0181a0e](https://github.com/cloud-pi-native/socle/commit/0181a0ec902cff34076f869a86da6e85790bc202))

## [4.14.1](https://github.com/cloud-pi-native/socle/compare/v4.14.0...v4.14.1) (2026-11-18)


### Bug Fixes

* **security:** mitigate CVE-2026-114938 (Java4Shell) on Keycloak, Nexus and SonarQube ([d8b26c5](https://github.com/cloud-pi-native/socle/commit/d8b26c58957bf8edf86f8809879d819a5b9da9e8))

## [4.14.0](https://github.com/cloud-pi-native/socle/compare/v4.13.0...v4.14.0) (2026-11-04)


### Features

* **console:** upgrade dso-ns chart 1.1.6 ([2a6ec79](https://github.com/cloud-pi-native/socle/commit/2a6ec79a9b152519a0b2fca88b1a5e70ef3c5162))
* **gitlab:** use external S3 storage when bucketPrefix is set ([3c96ddb](https://github.com/cloud-pi-native/socle/commit/3c96ddba59009094f10fca92ab0f961e2ad17261))
* upgrade gitlab 18.11.13 ([f74b021](https://github.com/cloud-pi-native/socle/commit/f74b021089ec34e14fb5beb5e7df8f25c40ce827))
* upgrade gitlab 18.11.14 ([b85217f](https://github.com/cloud-pi-native/socle/commit/b85217f483e55b56bb3c3f3167b3610fe87f2ffa))
* upgrade gitlab 18.8.10 ([5458f72](https://github.com/cloud-pi-native/socle/commit/5458f72da8612a109eeaf3c366cc063e06d6b9dc))

## [4.13.0](https://github.com/cloud-pi-native/socle/compare/v4.12.1...v4.13.0) (2026-10-15)


### Features

* **gitlab:** upgrade chart 9.5.5 (18.5.5), operator 2.7.1, runner 0.82.0 ([c163680](https://github.com/cloud-pi-native/socle/commit/c16368073396d04b7b40dbd3d9798aac29ee1601))


### Bug Fixes

* **argocd:** set metadata.namespace on repo-creds secrets so they land in the ArgoCD namespace ([df5d0cd](https://github.com/cloud-pi-native/socle/commit/df5d0cdf34ba42807b9175af8e4f1b4c504b4051))
* **gitlab:** replace minio mc with rclone in backup helper ([ec5a344](https://github.com/cloud-pi-native/socle/commit/ec5a3447b65c0bdd2b0a7da474acd074b1b96d3a))

## [4.12.1](https://github.com/cloud-pi-native/socle/compare/v4.12.0...v4.12.1) (2026-10-05)


### Bug Fixes

* bump console chart version ([f6a1080](https://github.com/cloud-pi-native/socle/commit/f6a108051b826fc5854acbe7de2649e7b1e90a5c))

## [4.12.0](https://github.com/cloud-pi-native/socle/compare/v4.11.0...v4.12.0) (2026-10-05)


### Features

* bump console chart version ([d44c54a](https://github.com/cloud-pi-native/socle/commit/d44c54aae2ff5924a962ec084f49069ff2fc22f3))


### Bug Fixes

* **admin-tools:** make install-zone-argocd work with ArgoCD 10.x chart and multi-namespace manifests ([ea8bc89](https://github.com/cloud-pi-native/socle/commit/ea8bc896f3062dd89871ef8b4367cd88002ac9aa))

## [4.11.0](https://github.com/cloud-pi-native/socle/compare/v4.10.5...v4.11.0) (2026-10-01)


### Features

* bump console chart version ([a152117](https://github.com/cloud-pi-native/socle/commit/a1521171a23af4bdcc2e30301311f10fff8f85a3))
* **console:** add ARGOCD_SHARED_SOURCE_REPOSITORIES with harbor oci url templated per project ([c9b3799](https://github.com/cloud-pi-native/socle/commit/c9b3799352565ca22401350dfecd76b891749d6c))
* **gitlab:** use quay.io for minio image ([81b658f](https://github.com/cloud-pi-native/socle/commit/81b658f7aa0becc378306b625ea3b830eeabfa0e))


### Reverts

* feat(gitlab): use quay.io for minio image ([353c4d4](https://github.com/cloud-pi-native/socle/commit/353c4d4270a8da979d2bc707279bf80c6fa6481a))

## [4.10.5](https://github.com/cloud-pi-native/socle/compare/v4.10.4...v4.10.5) (2026-09-09)


### Bug Fixes

* bump console chart version ([5689c78](https://github.com/cloud-pi-native/socle/commit/5689c783b345e99197ef48e7c45bd5cc8f8909fa))

## [4.10.4](https://github.com/cloud-pi-native/socle/compare/v4.10.3...v4.10.4) (2026-09-07)


### Bug Fixes

* bump console chart version ([ff7054d](https://github.com/cloud-pi-native/socle/commit/ff7054dc499422ed3c82eb3b7180b401ee8f38c1))

## [4.10.3](https://github.com/cloud-pi-native/socle/compare/v4.10.2...v4.10.3) (2026-09-03)


### Bug Fixes

* **argocd:** trust private CA in argocd repo-server for oci helm deps ([ceb5cb2](https://github.com/cloud-pi-native/socle/commit/ceb5cb2e165c850aa666fe00d9c8afeaaf848c1d))
* bump console chart version ([52f5434](https://github.com/cloud-pi-native/socle/commit/52f54343b3929da1055028b1934ba8f90ac0e263))
* harbor oci url fix for argocd creds ([e2743fa](https://github.com/cloud-pi-native/socle/commit/e2743fa7efc989eb8f5695d179745b1aacd5ff32))
* Switch off reset_password_allowed ([a667f40](https://github.com/cloud-pi-native/socle/commit/a667f4002dbcfbdb8f612d191dd37cee7f0e16fa))
* upgrade ds-backup version ([05cfa0c](https://github.com/cloud-pi-native/socle/commit/05cfa0cecebf93aad288876e7559a823298b7aa4))

## [4.10.2](https://github.com/cloud-pi-native/socle/compare/v4.10.1...v4.10.2) (2026-08-19)


### Bug Fixes

* bump console chart version ([064f102](https://github.com/cloud-pi-native/socle/commit/064f102a20f472263ccad89987af3a42a4eda950))

## [4.10.1](https://github.com/cloud-pi-native/socle/compare/v4.10.0...v4.10.1) (2026-07-24)


### Bug Fixes

* bump console chart version ([fbfca32](https://github.com/cloud-pi-native/socle/commit/fbfca320c27ac6e108f6af8ca2301d439fb31631))

## [4.10.0](https://github.com/cloud-pi-native/socle/compare/v4.9.2...v4.10.0) (2026-07-21)


### Features

* add harbor oci repo cred to Argo CD ([ccd0b38](https://github.com/cloud-pi-native/socle/commit/ccd0b38b99b36cfa4d85ff59c903b220f855fd39))
* enable velero backup ([504cff7](https://github.com/cloud-pi-native/socle/commit/504cff7bc2b34479d971b0ab23b56a317690c351))
* update console related charts ([bc233f4](https://github.com/cloud-pi-native/socle/commit/bc233f46aa81997213dfa02e5d04c4c4b94d7d3a))
* upgrade harbor ([3f3b929](https://github.com/cloud-pi-native/socle/commit/3f3b929c70addc2e6aa441492c686b8b7fc67fda))
* upgrade nexus ([f1c98e5](https://github.com/cloud-pi-native/socle/commit/f1c98e50b348547c251bbe6e189d20eafb797523))


### Bug Fixes

* for trivy cleaner use a kubectl image with bash ([b0ee155](https://github.com/cloud-pi-native/socle/commit/b0ee155be915ba7ab263cdc78cb4e6b761696f7e))
* use rancher kubectl image for trivy cleaner ([091f735](https://github.com/cloud-pi-native/socle/commit/091f73509f0c68fd751d9d261a5d58bb658b38a3))

## [4.9.2](https://github.com/cloud-pi-native/socle/compare/v4.9.1...v4.9.2) (2026-06-29)


### Bug Fixes

* console backend healthcheck ([2200fb1](https://github.com/cloud-pi-native/socle/commit/2200fb13b376cef4bee06419a47485d9cd08b55c))

## [4.9.1](https://github.com/cloud-pi-native/socle/compare/v4.9.0...v4.9.1) (2026-06-24)


### Bug Fixes

* hard coded dsc_name in Argo CD Vault plugin's path ([24378e4](https://github.com/cloud-pi-native/socle/commit/24378e4d617bd4ed33f2b16c44b5972228df0553))
* skip long cert-manager checks when install disabled ([47fcb07](https://github.com/cloud-pi-native/socle/commit/47fcb0715e39c1cd5ad1ee138b4389f40cf58ce0))

## [4.9.0](https://github.com/cloud-pi-native/socle/compare/v4.8.0...v4.9.0) (2026-06-24)


### Features

* **opencds-mockoon:** add deploy script in admin-tools ([7b91297](https://github.com/cloud-pi-native/socle/commit/7b91297cb5d5d6f918a88349a3541c94824cbf3f))
* **opencds-mockoon:** add deploy script in admin-tools ([8e7e147](https://github.com/cloud-pi-native/socle/commit/8e7e147e97a64767c6e2280ea79675ff5ba68bed))
* Update console chart version to 2.4.18 ([1acd1a1](https://github.com/cloud-pi-native/socle/commit/1acd1a157b8705d4d30803c1680071132597e240))


### Bug Fixes

* :bug: awx deploy ([f396985](https://github.com/cloud-pi-native/socle/commit/f396985bc08f77d229dfe4e5b458311d0b60455d))
* **console:** client security context runAsUser fix for nginx alpine ([cdb03b1](https://github.com/cloud-pi-native/socle/commit/cdb03b139a0c8e6f37b01437ebe0eb1f0fe9b24b))

## [4.8.0](https://github.com/cloud-pi-native/socle/compare/v4.7.0...v4.8.0) (2026-04-20)


### Features

* add backend and strangler config to the console app ([6381ad3](https://github.com/cloud-pi-native/socle/commit/6381ad3d51dd620e9f0978ceaf37000df378749e))
* use static version for helm charts ([f12a331](https://github.com/cloud-pi-native/socle/commit/f12a331caa87145771533f4fd06799a6f0c1feb2))


### Bug Fixes

* dso charts version fix ([53505ad](https://github.com/cloud-pi-native/socle/commit/53505ad6ea8acbb458e6bf37e3df8573ebc9090a))
* gitlab cnpg connection params ([35628e8](https://github.com/cloud-pi-native/socle/commit/35628e880c7707b1d7a82417fbc16bb4ed5ac643))
* harbor admin password format fix ([b0e8f7f](https://github.com/cloud-pi-native/socle/commit/b0e8f7fd5a64b91a414ee5875678061e43a3001a))
* override nexus label ([e03901f](https://github.com/cloud-pi-native/socle/commit/e03901fee1400d3cbbc6ce148f0edb3297967303))

## [4.7.0](https://github.com/cloud-pi-native/socle/compare/v4.6.0...v4.7.0) (2026-03-30)


### Features

* add install Zone Argo CD script ([a6fb8f5](https://github.com/cloud-pi-native/socle/commit/a6fb8f5d1b49288f227ae44792e479086c0f88a0))
* **gitlab-postinstall:** disable gitlab prometheus metrics ([65b3233](https://github.com/cloud-pi-native/socle/commit/65b3233be293e2ef0316a312b10b6bb8bf7715e4))
* update Argo CD oidc configuration to support multizones ([514e84a](https://github.com/cloud-pi-native/socle/commit/514e84a02bfd0a9127429b05b9f2775c8d81176e))


### Bug Fixes

* duplication of custom CAs for gitlab fix ([e00dad6](https://github.com/cloud-pi-native/socle/commit/e00dad6f374c8f97b9e1da87ea2a7d7046a5aacf))
* rendering argocd ingress values indentations fix ([7ec1e02](https://github.com/cloud-pi-native/socle/commit/7ec1e02341430bb30db65085f0dc53cd3e49830d))

## [4.6.0](https://github.com/cloud-pi-native/socle/compare/v4.5.1...v4.6.0) (2026-02-23)


### Features

* :sparkles: add cloudProvider for specificity ([a7ba9e1](https://github.com/cloud-pi-native/socle/commit/a7ba9e16d1c70d5faf168fddce1874ded48109d7))
* :sparkles: make socle repository url and revision configurable ([ce5dbe7](https://github.com/cloud-pi-native/socle/commit/ce5dbe7623621a8f088f120b72151a00f6401953))
* :sparkles: use internal Nexus url in Maven config file ([7e5bd7b](https://github.com/cloud-pi-native/socle/commit/7e5bd7b6ed245e3c061538d4fee659c803dbdce3))
* **#921:** :zap: increase request concurrency from 1 to 4 ([311a3bb](https://github.com/cloud-pi-native/socle/commit/311a3bbd4acf4e9bd80e6f832f06888feb82cf25))
* image pull secrets gitops ([158fbba](https://github.com/cloud-pi-native/socle/commit/158fbba686eab3d01a080425686a5288f5d725bc))
* Move dashboard and alert to helm-charts repo ([a2b571f](https://github.com/cloud-pi-native/socle/commit/a2b571fef42f203f91aacc1d317e852c6faa9476))
* override cnpg values from the dsc ([7458754](https://github.com/cloud-pi-native/socle/commit/74587548039b9d800d9944b2f31d3b75b144a127))


### Bug Fixes

* :bug: make repoSocle configuration separate for each service ([35ffc89](https://github.com/cloud-pi-native/socle/commit/35ffc894bf55f2823e67eed11eea5c4ec30ba980))
* :bug: mattermost secret reference path ([4811547](https://github.com/cloud-pi-native/socle/commit/48115474adf26b8523751373343aa54cdab2033c))
* bump version to non destructive values on error ([e4bbe25](https://github.com/cloud-pi-native/socle/commit/e4bbe25b2cbbf36cc872ed38d6913c8be83b1d39))
* combine with user supplied values task fixes ([9a942c1](https://github.com/cloud-pi-native/socle/commit/9a942c1983a79ca93192f70d60008f521a1c1d0c))
* delete unused grafana instance ([3067e24](https://github.com/cloud-pi-native/socle/commit/3067e24e209b0959d45e0c019db2dd907a508899))
* disable gitlab public search ([624c2b1](https://github.com/cloud-pi-native/socle/commit/624c2b1d80085a306fcb0608d1f15486776905e0))
* mvn config internal url no proxy fix ([4bfccec](https://github.com/cloud-pi-native/socle/commit/4bfccec1e6dbe136736b9c06972779bb3f8f48d2))
* nexus values override from the dsc ([d14f72d](https://github.com/cloud-pi-native/socle/commit/d14f72db662b80b72a9ae58d94f658011328b96d))
* preview environment ansible job rolebinding ns ([ef583a5](https://github.com/cloud-pi-native/socle/commit/ef583a5e980a75f0aa1d41e31409c74ee9984f20))
* revert add cloudProvider for specificity ([d66d966](https://github.com/cloud-pi-native/socle/commit/d66d966732b3b1ffed9055b00c2c5ec53e5b0a73))

## [4.5.1](https://github.com/cloud-pi-native/socle/compare/v4.5.0...v4.5.1) (2026-01-26)


### Bug Fixes

* keycloak user as gitops - dont update the password of inactivated user ([ff607b5](https://github.com/cloud-pi-native/socle/commit/ff607b5dceee26348ac2106cc105b7f8a1c36b53))

## [4.5.0](https://github.com/cloud-pi-native/socle/compare/v4.4.2...v4.5.0) (2026-01-19)


### Features

* enable ssl for keycloak smtp client ([f7b6a62](https://github.com/cloud-pi-native/socle/commit/f7b6a629e956a6a2a6d3f2b29055da5ec40ff588))


### Bug Fixes

* gitlab internal url port ([ed91317](https://github.com/cloud-pi-native/socle/commit/ed9131798083ee4077fb3bf3d11e9b444b7584ec))
* use gitlab internal url for runner adn glexporter ([729b962](https://github.com/cloud-pi-native/socle/commit/729b9628fa500a02e3e19102d16026351b520600))

## [4.4.2](https://github.com/cloud-pi-native/socle/compare/v4.4.1...v4.4.2) (2025-12-23)


### Bug Fixes

* delete unused task which stop the playbook ([050e90a](https://github.com/cloud-pi-native/socle/commit/050e90a81a636ed6c6ef204b50c970f36370ba94))

## [4.4.1](https://github.com/cloud-pi-native/socle/compare/v4.4.0...v4.4.1) (2025-12-19)


### Bug Fixes

* :bug: DSC annotations ([8280e4f](https://github.com/cloud-pi-native/socle/commit/8280e4fa848ace82df4308ddc1633772f7d6d615))

## [4.4.0](https://github.com/cloud-pi-native/socle/compare/v4.3.1...v4.4.0) (2025-12-19)


### Features

* :sparkles: Add Keycloak custom provider for ProConnect ([05545b5](https://github.com/cloud-pi-native/socle/commit/05545b56e21f7b27dabf3c96d9215d174140e098))
* :sparkles: Add socleVersion annotation to crd and dsc ([6adcc6c](https://github.com/cloud-pi-native/socle/commit/6adcc6cd74c3145d6389d16c59960732f3017647))
* :sparkles: CRD and dsc versionning via GitOps ([422ea3e](https://github.com/cloud-pi-native/socle/commit/422ea3ead67be9077dc946984eaf585ea07e125e))
* :sparkles: Introducing credentials-to-vault admin tool ([58ca77e](https://github.com/cloud-pi-native/socle/commit/58ca77e6626bcaebe14c18596284cad38b97b2b6))
* :sparkles: Introducing credentials-to-vault admin tool ([ca4465f](https://github.com/cloud-pi-native/socle/commit/ca4465f2224bd669d0d6f16be674010e766a178b))
* upgrade cnpg controller ([34cbb5e](https://github.com/cloud-pi-native/socle/commit/34cbb5eed400e3b7a856817b5da9017588bdc611))


### Bug Fixes

* :bug: Argo CD admin password ([50519fe](https://github.com/cloud-pi-native/socle/commit/50519febfd3026703ebc409055d4ae21a14655ac))
* :bug: avoid block execution for post-conf job ([cc52d3c](https://github.com/cloud-pi-native/socle/commit/cc52d3c9979a40d8089cbb831bfe5256492f18c5))
* :bug: internal url for nexus ([9389bd1](https://github.com/cloud-pi-native/socle/commit/9389bd1d37f6ac1c835b744c5d10ea0923ddded7))
* :bug: Keycloak infra registry values ([07f97f0](https://github.com/cloud-pi-native/socle/commit/07f97f0e7af8541af96ac07b0fa51b37767518af))
* :wrench: add ARGOCD_INTERNAL_URL environment variable ([ef0060e](https://github.com/cloud-pi-native/socle/commit/ef0060e38bb8b2ce7a2c6a914180ac6a69c4da98))
* :wrench: add HARBOR_RULE_COUNT environment variable ([81f7729](https://github.com/cloud-pi-native/socle/commit/81f77296a2ab3f8f0e4a4f69a40da7ab50a37440))
* add missing entry for keycloak sts spec ([3ae065d](https://github.com/cloud-pi-native/socle/commit/3ae065d76a406331023e77f794d8f8e9c2b178fa))
* fix gitlab cronjob backup s template ([17bcd6e](https://github.com/cloud-pi-native/socle/commit/17bcd6eeff906454bf164c5bb4d5f29ea9b74f82))
* fix harbor ingress annotation ([1865584](https://github.com/cloud-pi-native/socle/commit/1865584cea6f4b626224206635e792e651461df6))
* move ansible-job rolebinding to console app ([7588070](https://github.com/cloud-pi-native/socle/commit/7588070786a2b74f0610bde3e9a12dca7643e2e3))
* use argocd-vault plugin syntax without double quote ([9870d4a](https://github.com/cloud-pi-native/socle/commit/9870d4ac0e18b4a7a0952fe2a09b9122ecdeae87))

## [4.3.1](https://github.com/cloud-pi-native/socle/compare/v4.3.0...v4.3.1) (2025-12-01)


### Bug Fixes

* :bug: keycloak users loop ([bbf86c4](https://github.com/cloud-pi-native/socle/commit/bbf86c48d3b6da9d83b26e12a552e5d5e386465d))
* :bug: revert to public url for nexus ([f02e672](https://github.com/cloud-pi-native/socle/commit/f02e6721d39a134b6a8b46eddba12e4aee4faa3c))

## [4.3.0](https://github.com/cloud-pi-native/socle/compare/v4.2.0...v4.3.0) (2025-12-01)


### Features

* :sparkles: add the root application to deploy applications as driven by the Console gitlab repository ([acb8898](https://github.com/cloud-pi-native/socle/commit/acb8898e8bc360f176ee52a06706de6492336d69))
* :sparkles: check ca certificate presence ([c98f06a](https://github.com/cloud-pi-native/socle/commit/c98f06aa5e73c31ec25d0eac8eff2c05a4ccd504))
* :sparkles: reorganise retrieval of vault infra unseal keys and root token ([75d4d97](https://github.com/cloud-pi-native/socle/commit/75d4d979f72f992b38d77de80cc950c550062086))
* **#464:** :passport_control: enforce MFA for applicative realm users ([a094d53](https://github.com/cloud-pi-native/socle/commit/a094d53cda61ce36482d82dbd42e167c57a08877))
* Deactivate auto sync for argocd zone app ([7b38949](https://github.com/cloud-pi-native/socle/commit/7b389490ec47e6d7e526f819ba8903693c4faea4))
* enabling kyverno install ([b9390aa](https://github.com/cloud-pi-native/socle/commit/b9390aa920dd885c262f36779609cb6f67bcc2c0))


### Bug Fixes

* :art: Adapt code for Ansible 12 compliance ([1bdce51](https://github.com/cloud-pi-native/socle/commit/1bdce514b5d3127a764d0acd8215f9f582425a14))
* :art: Keycloak alerting rules ([7b79969](https://github.com/cloud-pi-native/socle/commit/7b79969cfb16445fbfaff47c5ffec6a4521d1927))
* :bug: Adding some missing conditions ([b684bec](https://github.com/cloud-pi-native/socle/commit/b684bec2f2ef963f6f83cbc5a138d914edfc48da))
* :bug: awx missing ansible-secret ([2b4e7e5](https://github.com/cloud-pi-native/socle/commit/2b4e7e51a1d61ff5985b0e84d41ff261e8f586ea))
* :bug: delete non and empty rendered files from gitops local repo after rendering ([636eb92](https://github.com/cloud-pi-native/socle/commit/636eb92ce1d3ee3d8090e045b4b6d0a617016f08))
* :bug: internal url suffix for gitlab, sonarqube, nexus and vault ([9f5222e](https://github.com/cloud-pi-native/socle/commit/9f5222e41abe4be0eb51149507ed32d434fe3562))
* :bug: nexus admin username Vault value absent for console helm values ([0484aaf](https://github.com/cloud-pi-native/socle/commit/0484aaf189d8b647abb5aa399701765fabaace8b))
* :bug: remove encryption ([d3d02bb](https://github.com/cloud-pi-native/socle/commit/d3d02bb5c01e1f50bdd289f60032ad3c589456f6))
* :bug: remove encryption ([b9a0ac8](https://github.com/cloud-pi-native/socle/commit/b9a0ac81fe5d4cda1a96afcbb9c47590ef70b939))
* :bug: remove useless wait task ([9d1b333](https://github.com/cloud-pi-native/socle/commit/9d1b3339e35456668f9c9be93dc1f36f0647b3da))
* :bug: sonar token update logic ([21388f8](https://github.com/cloud-pi-native/socle/commit/21388f8a41f7c6d4b6a6ea8ed98abb3c3739bf06))
* :bug: support Helm version range for obsevability plugin ([d0a20c0](https://github.com/cloud-pi-native/socle/commit/d0a20c01a4c25f7f7fa66ef9b58bab52336cda96))
* :bug: tls condition ([59ca761](https://github.com/cloud-pi-native/socle/commit/59ca7618e26edac1a200ac5d649ddb64d9326b67))
* :bug: use of vault infra token before retrieval ([79dfc1b](https://github.com/cloud-pi-native/socle/commit/79dfc1bab765d92a43d8c18d6c2b59136f5d23bd))
* :pencil2: fixing CRD typos ([787fbba](https://github.com/cloud-pi-native/socle/commit/787fbbaaf16ccf720e670712d0a1d2d21b96988c))
* :wrench: add custom argo health check to avoid GrafanaDashboard infinite progressing ([45f3e65](https://github.com/cloud-pi-native/socle/commit/45f3e65d12c12eeccf1398eed25d164a421f9913))
* :wrench: add empty template case ([9a50d1b](https://github.com/cloud-pi-native/socle/commit/9a50d1b0b9f345424e4be54794b00d15955752a5))
* :wrench: hardcode sonarqube internal url suffix ([556075b](https://github.com/cloud-pi-native/socle/commit/556075b46fc1c7c3a442d8877c1d2c0e5821aad9))
* :wrench: no MFA for development environment ([49378be](https://github.com/cloud-pi-native/socle/commit/49378bed14f03c6c8f45e2e79feafe265a18228d))
* add http proxy to obervatorium if enabled ([b9bd9c1](https://github.com/cloud-pi-native/socle/commit/b9bd9c1f58c48b0448ba5357d75dcdd7c300b316))
* awx post install ([8fd1b44](https://github.com/cloud-pi-native/socle/commit/8fd1b445a11c5d14c0f787598f284584e55c67b3))
* cert manager image ([bd3a4b9](https://github.com/cloud-pi-native/socle/commit/bd3a4b9d0c4203bca902eb4efb5677895342f7fb))
* keyloak infra password generation excluding apostrophes and quotes + fix broken conditional for ansible 2.19 ([5a91b26](https://github.com/cloud-pi-native/socle/commit/5a91b267d97b9d6a407a7a64b5e145b5252d1f1e))


### Performance Improvements

* :zap: scale down backoffLimit for playwright job ([16beed3](https://github.com/cloud-pi-native/socle/commit/16beed3bb0ecab6bc7ae385da7bfd2a3d633c480))

## [4.2.0](https://github.com/cloud-pi-native/socle/compare/v4.1.0...v4.2.0) (2025-10-23)


### Features

* :sparkles: Enhance Harbor alerting ([31e68bd](https://github.com/cloud-pi-native/socle/commit/31e68bdbfb2fbaa0493e007730aa97893e25dbe5))


### Bug Fixes

* :art: Alerting rules ([15ddb21](https://github.com/cloud-pi-native/socle/commit/15ddb21c40f1a221de7c68e083b8097457c367c9))
* :art: ansible lint ([f1c525a](https://github.com/cloud-pi-native/socle/commit/f1c525a4de0b02e34978ca472b7bd5e6b190b668))
* :bug: add configuration for observatorium reverse proxy bug workaround ([1fb2380](https://github.com/cloud-pi-native/socle/commit/1fb238067f88798d770e0ac296401905716442c6))
* :bug: add customCA for observatorium ([8b4e7fa](https://github.com/cloud-pi-native/socle/commit/8b4e7fa88e194bc208845b40a6b756c670cb9e33))
* :bug: add missing cert-manager installation ([4fe29f9](https://github.com/cloud-pi-native/socle/commit/4fe29f96d102e9923bf15a6eb34b44515a79a20e))
* :bug: avoid empty yaml key ([2faca9c](https://github.com/cloud-pi-native/socle/commit/2faca9c35f953a92438efe5fc68a73b723bcdf0a))
* :wrench: add missing config for certificate validation ([105f948](https://github.com/cloud-pi-native/socle/commit/105f948f93e53f86a1c71c4531ae82ff3a100197))
* :wrench: fix tls secretName for Observatorium ([35b7769](https://github.com/cloud-pi-native/socle/commit/35b77695902480ceef49fa97a9756a2b892b7c30))
* :wrench: openshfit config ([ae9c57d](https://github.com/cloud-pi-native/socle/commit/ae9c57da12c6cfec2ffc4568673a617804b192c2))

## [4.1.0](https://github.com/cloud-pi-native/socle/compare/v4.0.0...v4.1.0) (2025-10-10)


### Features

* :arrow_up: Upgrading  Argo CD to 8.5.6 Helm chart version ([0f1751b](https://github.com/cloud-pi-native/socle/commit/0f1751b9fa8ee92494928a6a6cae109ca1c5642b))
* :art: Update dashboards ([f5ba284](https://github.com/cloud-pi-native/socle/commit/f5ba2843f7a29f0ecbc9391052d3995401eed899))
* :sparkles: introduce playwright job ([7e4d411](https://github.com/cloud-pi-native/socle/commit/7e4d4112a35305f45c305b5b3f9b00471288bd72))


### Bug Fixes

* :ambulance: Argo CD infra plugin config ([5732c37](https://github.com/cloud-pi-native/socle/commit/5732c378bb472fb880b6ba03c51364620ca6eb3d))
* :art: Argo CD logs RBAC ([da3e611](https://github.com/cloud-pi-native/socle/commit/da3e61110289f15122a537174a060c0d6a8a859d))
* :art: Vault serverTelemetry values ([438ea4f](https://github.com/cloud-pi-native/socle/commit/438ea4f9cc9700bd6c0ad79a27c6c9e30e460139))
* :bug: Ansible stdout format ([448ab44](https://github.com/cloud-pi-native/socle/commit/448ab4401eeb3559c1fe4dbc4ccbcad73ba53e24))
* :bug: Argo CD metrics scraping ([abf2c6e](https://github.com/cloud-pi-native/socle/commit/abf2c6e55aaab980047e340ffc01d37a0f9fabd1))
* :bug: force update ansible modules in install requirements ([9f23c2d](https://github.com/cloud-pi-native/socle/commit/9f23c2d3879224df38c6b0daa39febd86afa9dcb))
* :bug: Keycloak metrics and ServiceMonitor ([9271dc7](https://github.com/cloud-pi-native/socle/commit/9271dc73b86bcdd07c5f172940a5dab72c9fc30a))
* :bug: missing default values ([8c59a19](https://github.com/cloud-pi-native/socle/commit/8c59a199fdc49628d87435012df7f75f4aca5304))
* :bug: Nexus ServiceMonitor ([900050f](https://github.com/cloud-pi-native/socle/commit/900050f45b7cd8df3a79291f9cd98c30813df0be))
* **#746:** :wrench: remove vault patch tasks ([43ab4eb](https://github.com/cloud-pi-native/socle/commit/43ab4ebfb66042530beb8cb0d8c66f96f48b6fa3))
* awx post install ([11f4d7c](https://github.com/cloud-pi-native/socle/commit/11f4d7c871517c442b20903cd74b80e9f7dd2c07))

## [4.0.0](https://github.com/cloud-pi-native/socle/compare/v3.18.0...v4.0.0) (2025-09-23)


### ⚠ BREAKING CHANGES

* remove legacy installation : [documentation for migrating to GitOps deployment mode](https://github.com/cloud-pi-native/socle/tree/main?tab=readme-ov-file#migration-vers-le-d%C3%A9ploiement-gitops)

### Features

* :boom: remove legacy code ([ca16404](https://github.com/cloud-pi-native/socle/commit/ca16404881a33afa45fd0ebf4bfac886c030bb9a))
* **795:** Override default keycloak image to the legacy one ([d3f6330](https://github.com/cloud-pi-native/socle/commit/d3f633026a85734e6db8f5d824fbfe260ffe7085))


### Bug Fixes

* :ambulance: ClusterRoleBindings names for dual install ([df9e254](https://github.com/cloud-pi-native/socle/commit/df9e25416278c077974ce667b6b7d748800abb2b))
* :ambulance: Secrets and templates generation ([36589c2](https://github.com/cloud-pi-native/socle/commit/36589c290677c34bad4569f502dbc2385ff5505d))
* :bug: harbor-exporter missing service account ([6e16bac](https://github.com/cloud-pi-native/socle/commit/6e16bac8c2ab3abf4ed6dbf2c0de2bb5520f241b))
* :bug: Request a new keycloak token before the expiration of the first one ([ae305a7](https://github.com/cloud-pi-native/socle/commit/ae305a7eaab516092677a08a5975b369c43a56cf))
* :bug: s3cmd put command ([a46159b](https://github.com/cloud-pi-native/socle/commit/a46159baef6ad2bb402c27f4486e55618503bc8a))
* :bug: setup cnpg for gitops mode to be used by keycloak ([d6216a7](https://github.com/cloud-pi-native/socle/commit/d6216a7090b14d47f94e5858476f0532a6fe2022))
* :coffin: remove nexus orphan volume ([2dd8045](https://github.com/cloud-pi-native/socle/commit/2dd804549531d332aa3a9efd3d3898b261a685a3))
* :wrench: switch kyverno copy policy from default to global namespace ([3d9b0f2](https://github.com/cloud-pi-native/socle/commit/3d9b0f232ffea504bd4cf682d9e3cdc8cdeeb5a5))

## [3.18.0](https://github.com/cloud-pi-native/socle/compare/v3.17.1...v3.18.0) (2025-09-19)


### Features

* :sparkles: allow specific domain naming ([25aace9](https://github.com/cloud-pi-native/socle/commit/25aace9b2434f308c849388c1f7f5f6225a3b3dc))


### Bug Fixes

* :bug: add missing rbac for custom ca ([a1bb397](https://github.com/cloud-pi-native/socle/commit/a1bb397f509aaa9abd1b6deda3bc17ba7278fd60))
* :bug: imagePullSecrets key ([b09298b](https://github.com/cloud-pi-native/socle/commit/b09298be452e2c3d6b8135beaa3736d74f2f3268))
* :bug: missing harbor s3ImageChartStorage custom CA ([01fd6c0](https://github.com/cloud-pi-native/socle/commit/01fd6c09e8a1478906cdfbf5d7ed865edb4ff431))

## [3.17.1](https://github.com/cloud-pi-native/socle/compare/v3.17.0...v3.17.1) (2025-09-18)


### Bug Fixes

* :bug: Adapt some alerting rules ([0f2013d](https://github.com/cloud-pi-native/socle/commit/0f2013dc8475e33760b432549fba3a867b0dd08a))
* :bug: Alert rules files path ([ad5828d](https://github.com/cloud-pi-native/socle/commit/ad5828da0e5ec7f04966f8e06199845b1d26325b))
* :bug: Infra Argo CD configmap for grafana dashboards ([a4ee0e1](https://github.com/cloud-pi-native/socle/commit/a4ee0e16840435d55a92e44a5deed3b6f20f1fe7))
* :bug: nexus openshift compatibility ([e81d563](https://github.com/cloud-pi-native/socle/commit/e81d563c30b3b73c26e91fbb5ff4648928b6c644))
* :bug: vault no-proxy ([ce5557a](https://github.com/cloud-pi-native/socle/commit/ce5557a55deef34b34a66d2e734b5be0142f6db6))
* :bug: Vault post-install serviceMonitors patching ([b6adece](https://github.com/cloud-pi-native/socle/commit/b6adece237bdd8b83a4091fd8956dd5bc3d7238c))
* :bug: Vault ServiceMonitor and telemetry value ([d8c16e9](https://github.com/cloud-pi-native/socle/commit/d8c16e976cda1c7bea7e69d702965f669e2d2625))
* :wrench: duplicate ca role call ([9618782](https://github.com/cloud-pi-native/socle/commit/9618782e3128449100b772693c72b7c8909221f5))
* :wrench: miscellaneous values ([516676d](https://github.com/cloud-pi-native/socle/commit/516676ddf10cd2d0bfa8ccb7939b11fbf839a9b6))
* activating post conf mode for awx post conf job ([53dbaa9](https://github.com/cloud-pi-native/socle/commit/53dbaa9713134c026c7d11ed5f2a2bd260302c98))
* argocd-infra initContainers ([4012e8f](https://github.com/cloud-pi-native/socle/commit/4012e8f7ccf2f437943b2d568fd12946272f7007))
* changing targetRevision from main to dsc configured value ([467e154](https://github.com/cloud-pi-native/socle/commit/467e15485b6046c1d454fb55a9a7965d1cc7dada))
* missing quotes on version range ([f1c4bca](https://github.com/cloud-pi-native/socle/commit/f1c4bcaf56f57656f6037de7728bd0c614d339b5))

## [3.17.0](https://github.com/cloud-pi-native/socle/compare/v3.16.0...v3.17.0) (2025-09-09)


### Features

* :sparkles: admin-tools role for keycloak users extraction ([9662da9](https://github.com/cloud-pi-native/socle/commit/9662da960a09e92d99085561c1568cdb5098c241))


### Bug Fixes

* :bug: allow non-authentication and no-tls ([456728b](https://github.com/cloud-pi-native/socle/commit/456728b4fa0df8a729591ab5a762e6ed7d592d6a))
* :bug: Missing Vault serviceMonitor ([1612545](https://github.com/cloud-pi-native/socle/commit/161254583192c5a73af4bed9f8b3cbe0a27a5bcd))
* :wrench: disable task if not installEnabled ([16eca3e](https://github.com/cloud-pi-native/socle/commit/16eca3e72a5993874489c3eb9be20d61443517ec))
* Update image value paths to match correct usage ([7210d08](https://github.com/cloud-pi-native/socle/commit/7210d08e190c0b9d4d38c6b282fdfc0b795455a2))

## [3.16.0](https://github.com/cloud-pi-native/socle/compare/v3.15.0...v3.16.0) (2025-09-01)


### Features

* :lock: disable master realm exposition ([ef35c68](https://github.com/cloud-pi-native/socle/commit/ef35c68287a007c2837fa82a7afa7dfc4c38958f))
* :sparkles: introduce pgdump cronjob ([e178262](https://github.com/cloud-pi-native/socle/commit/e178262d95d9f172e059d3e63e4796a3ff1df551))
* :sparkles: openshift compatibility and miscellaneous configurations ([3ee93be](https://github.com/cloud-pi-native/socle/commit/3ee93bee8a72e9967c0a317eed5e44d3fe81fb99))
* :technologist: admin-tools pgrestore playbook ([7c8370d](https://github.com/cloud-pi-native/socle/commit/7c8370d1425380dcb2f9b93ffc6004d112eeda94))
* gitops awx ([5451db5](https://github.com/cloud-pi-native/socle/commit/5451db5a2b841ed1b89b08beaf7a000bf1ced6a2))
* Upgrade to Console version 9.4.0 (chart 2.1.11) ([771668e](https://github.com/cloud-pi-native/socle/commit/771668e01600fa1e63cb12f3156b15b0ce26a07b))


### Bug Fixes

* :bug: add missing dockerAcount.enabled condition ([d200c28](https://github.com/cloud-pi-native/socle/commit/d200c28e5a1a6a1f812c829cee90c05b0d24f961))
* :bug: missing cnpg backup ca option ([d3aa9db](https://github.com/cloud-pi-native/socle/commit/d3aa9db3f529715bf5e8fc0a455099afb7f8cf68))
* :bug: missing configmap for private ca ([7a0327e](https://github.com/cloud-pi-native/socle/commit/7a0327e5b02b171d07929540092eabb9f1af8f69))
* :bug: Missing CRD parameter for Console DSO ([91b85fe](https://github.com/cloud-pi-native/socle/commit/91b85fe816e97016281ce48a13035d1187e9ee9e))
* :bug: Vault Infra ca may be independent ([171952f](https://github.com/cloud-pi-native/socle/commit/171952fa3626812259e37aff13572246dc8cbcf5))
* :lock: Add no_log parameter to sensitive task ([0c45090](https://github.com/cloud-pi-native/socle/commit/0c45090810910e788d807e591a2568a58ad36a91))
* **#751:** :bug: nexus job config outofsync ([34750e6](https://github.com/cloud-pi-native/socle/commit/34750e63123a0e0c5826054e34aa8c85f8d1f8bd))
* **#751:** :wrench: nexus job-config hook deletion ([23e4aed](https://github.com/cloud-pi-native/socle/commit/23e4aed80441101a43b346a8bd9df512d02eaa13))
* **#768:** :bug: infra-keycloak cnpg deployment ([16ce599](https://github.com/cloud-pi-native/socle/commit/16ce59910eda97f9462a2b66858efd5bcdab0d2d))

## [3.15.0](https://github.com/cloud-pi-native/socle/compare/v3.14.0...v3.15.0) (2025-08-13)


### Features

* :sparkles: migration to official cnpg cluster chart ([bd25124](https://github.com/cloud-pi-native/socle/commit/bd25124fa6a1de1dd206b9f18f2f4da6381368b1))
* :technologist: add default for namespacePrefix ([5a502ac](https://github.com/cloud-pi-native/socle/commit/5a502acc810f55bdb8d013daf85a7c6dc1e094a8))
* **#664:** :sparkles: GitOps for Socle Dashboards ([adb31bb](https://github.com/cloud-pi-native/socle/commit/adb31bb49a5f4ab6faaddd5c77444d1952350f25))


### Bug Fixes

* :bug: avp plugin trigger and incorrect check condition ([5505cc6](https://github.com/cloud-pi-native/socle/commit/5505cc63f1e2094202399960e03f0e7ad579b975))
* :bug: ensure directory existence ([7ad38b1](https://github.com/cloud-pi-native/socle/commit/7ad38b1cb0bcec2c50340bda93ab4fc7a59df7e4))

## [3.14.0](https://github.com/cloud-pi-native/socle/compare/v3.13.3...v3.14.0) (2025-08-06)


### Features

* :sparkles: add gitlab instance custom health check ([0f87d4b](https://github.com/cloud-pi-native/socle/commit/0f87d4bc06b6fcc73e8dd78ee4e016d31032c636))
* :sparkles: adding Application and ApplicationSet health checks ([741fd1f](https://github.com/cloud-pi-native/socle/commit/741fd1f77a8d1ecb8585f1149c675d249fcbb4b8))
* :sparkles: split applicationsets by sync waves ([580f35b](https://github.com/cloud-pi-native/socle/commit/580f35b73d4ae789af80fe0f0ad28cab498e38be))
* :sparkles: use a wildcard to consume multiple applicationSets ([eddfdee](https://github.com/cloud-pi-native/socle/commit/eddfdeed5d3a14e0b0a82dbd845633a390224162))
* :sparkles: use avp plugin when deploying application sets ([0d32406](https://github.com/cloud-pi-native/socle/commit/0d3240609e1338aa8c48d4296def04fb03be12ec))
* :zap: Adding job timeout conf ([951c839](https://github.com/cloud-pi-native/socle/commit/951c839703baf42e5ff30fb18a9d4d11c6b339f6))
* :zap: vault pod auto-unseal v0 ([d617a80](https://github.com/cloud-pi-native/socle/commit/d617a8013c197f506e605c091bad3baf7436c177))
* ⚡ GitOps jobs for Vault post-configuration ([b179171](https://github.com/cloud-pi-native/socle/commit/b179171df37e920ec81d9417356b8469b9ae186a))
* ✨ Add CNPG Operator in GitOps mode ([22e812b](https://github.com/cloud-pi-native/socle/commit/22e812b3ed60755e997fbf8c15d058bc5d9c191b))
* ✨ Add config for cnpg in envs file ([3809140](https://github.com/cloud-pi-native/socle/commit/3809140b6f1df8d06b6e5a7e729644cd9f52593b))
* Use cnpg secret instead of Vault generated password ([098fe0b](https://github.com/cloud-pi-native/socle/commit/098fe0bfa9962f3d1381fc70447f8d7edd15af78))


### Bug Fixes

* :ambulance: Keycloak default adminUser name ([47bee00](https://github.com/cloud-pi-native/socle/commit/47bee00d6580cfdf6122962a52b3c952250543d1))
* :ambulance: Post conf RBAC ([e743c50](https://github.com/cloud-pi-native/socle/commit/e743c50a7cc6f8e1bec48afbca9f2cd289f6fa98))
* :ambulance: Post conf RBAC ([f97d75f](https://github.com/cloud-pi-native/socle/commit/f97d75f166229ece95716b8409cbff0385aebb09))
* :bug: Add dscName parameter to post-conf job ([001a6bb](https://github.com/cloud-pi-native/socle/commit/001a6bbb8bb55e77beb07823056f17d5d946104a))
* :bug: add missing client scopes ([2282011](https://github.com/cloud-pi-native/socle/commit/228201108cf8af5858dbd7e745e107c1a0751c73))
* :bug: Add missing prefix parameter to dsc CRD ([4956ea0](https://github.com/cloud-pi-native/socle/commit/4956ea099a5b80cb4f3daf05a88bd2be1183f8e3))
* :bug: add missing service account for harbor ([13329f0](https://github.com/cloud-pi-native/socle/commit/13329f0bea2eb6a53f586e0c28569f9c39e273cb))
* :bug: begin with project creation ([9dc9cd4](https://github.com/cloud-pi-native/socle/commit/9dc9cd4e4425aa346c59e069efb8d5aa733dd2de))
* :bug: break update loop on keycloak admin password updates ([af2af57](https://github.com/cloud-pi-native/socle/commit/af2af571c7978d17ea847fa2f67dbe4d2d78bc69))
* :bug: cannot read other namespace secrets in vault post-conf job ([f67670c](https://github.com/cloud-pi-native/socle/commit/f67670c720fdb7f34549eeb123393653de04c393))
* :bug: custom namespace prefix ([14202bb](https://github.com/cloud-pi-native/socle/commit/14202bbf7d6d77408100a8dd1955d405203d26e0))
* :bug: GitLab and GitLab Operator user values ([f646db5](https://github.com/cloud-pi-native/socle/commit/f646db597dabc0367c250a7e94a641009f57383d))
* :bug: GitLab and GitLab Runner post-install ([6d70377](https://github.com/cloud-pi-native/socle/commit/6d70377c2ec88e94753bef4af37104283c171820))
* :bug: GitLab token retrieval ([9497b36](https://github.com/cloud-pi-native/socle/commit/9497b361495b36f83143a66217b42995314fa180))
* :bug: Keycloack chart ref and name ([ca7587c](https://github.com/cloud-pi-native/socle/commit/ca7587c0e80622c95fc0f176b00b12e22f817e07))
* :bug: Missing default envs values ([7345b7d](https://github.com/cloud-pi-native/socle/commit/7345b7d213af75b21cde34714fac3035bee83f34))
* :bug: Missing GitLab post-conf RBAC ([04313d8](https://github.com/cloud-pi-native/socle/commit/04313d8dd96aab67613274f4e6f9668ded767925))
* :bug: missing value in vault ([807645e](https://github.com/cloud-pi-native/socle/commit/807645edda986d7a3cdfa0d67447699624951b79))
* :bug: retrieved_token_pass fact ([8dc859b](https://github.com/cloud-pi-native/socle/commit/8dc859b88b497b1ef152858570892aee6b992c2a))
* :bug: SonarQube admin password setting ([aa91bf6](https://github.com/cloud-pi-native/socle/commit/aa91bf6fa10bd1c3581e5f2a070faa3beb111c46))
* :bug: SonarQube adminPassword ([5250819](https://github.com/cloud-pi-native/socle/commit/5250819fcdb98acd62ea7778c952865e693a450c))
* :bug: SonarQube post-conf ([0b95986](https://github.com/cloud-pi-native/socle/commit/0b95986038cffce27bd4a622d84799739775352e))
* :bug: SonarQube post-install reset admin task ([28f79ac](https://github.com/cloud-pi-native/socle/commit/28f79ac633aff99b50f0aad92fa360167e287e80))
* :bug: SonarQube post-install reset admin token ([b328014](https://github.com/cloud-pi-native/socle/commit/b32801470e180e50c0ce17886d29a1354a81cad0))
* :bug: use db url from existing cnpg secret ([e371e02](https://github.com/cloud-pi-native/socle/commit/e371e028bc93d908aad7f30e673eae209414cb7b))
* :bug: with global.backup options not defined (gitlab and s3) ([f586cd5](https://github.com/cloud-pi-native/socle/commit/f586cd50f1799bcf94950b9e5fbd58ab0d25d494))
* :wrench: cnpg gitops values ([165bbc5](https://github.com/cloud-pi-native/socle/commit/165bbc59a96783a92fbfc9697ffa1d31fc96667d))
* **#729:** :bug: missing when condition ([fd4b4ab](https://github.com/cloud-pi-native/socle/commit/fd4b4ab55db1e2574b4aa0a5bbe30ed8e40a13d5))
* **#731:** :bug: sync-wave order ([46f6277](https://github.com/cloud-pi-native/socle/commit/46f627718ef26a960c40bbabf9e417d167a9e27d))

## [3.13.3](https://github.com/cloud-pi-native/socle/compare/v3.13.2...v3.13.3) (2025-07-11)


### Bug Fixes

* :bug: Argo CD Vault infra paths ([bd22cb5](https://github.com/cloud-pi-native/socle/commit/bd22cb568224df7a54a2a821258c736eba315643))

## [3.13.2](https://github.com/cloud-pi-native/socle/compare/v3.13.1...v3.13.2) (2025-07-11)


### Bug Fixes

* :arrow_up: Upgrade GitLab to 18.1.2 ([0f53e0f](https://github.com/cloud-pi-native/socle/commit/0f53e0f6ec96ea7843552b6f0b61c9d0d11eba11))
* :bug: GitLab Runner post-install ([0ce0d0a](https://github.com/cloud-pi-native/socle/commit/0ce0d0a90db9f248a3686ea86ac458200bb2166d))
* :bug: post-conf envs set_fact ([ad9ed53](https://github.com/cloud-pi-native/socle/commit/ad9ed53aa3a88f0ee33bd0e30908701c097410f1))
* :bug: Renaming infra Vault path for global values ([de9fb25](https://github.com/cloud-pi-native/socle/commit/de9fb252f597d28981668379799b52d117f17f4a))

## [3.13.1](https://github.com/cloud-pi-native/socle/compare/v3.13.0...v3.13.1) (2025-07-09)


### Bug Fixes

* :bug: post-conf job ([116ee75](https://github.com/cloud-pi-native/socle/commit/116ee75d7c936121f99444e58ce727f0ba66b833))

## [3.13.0](https://github.com/cloud-pi-native/socle/compare/v3.12.0...v3.13.0) (2025-07-08)


### Features

* :arrow_up: Upgrade GitLab to 18.1.1 ([ec556bc](https://github.com/cloud-pi-native/socle/commit/ec556bc3066776350b90cbdd47e633b6edc3bf00))
* :art: Adapt observability for DSO grafana ([1305322](https://github.com/cloud-pi-native/socle/commit/1305322b24e4a217a44dabf6fd8e6e4ef21a74d1))
* :bricks: enable preferred podAntiAffinity ([aa31721](https://github.com/cloud-pi-native/socle/commit/aa31721d7384a59f6305c5f07aaa2539e1d46d98))
* :sparkles: GitOps deployment for Gitlab ([bd92a28](https://github.com/cloud-pi-native/socle/commit/bd92a28d9ea78c70967e7d60a33b0e0de2cf79f9))
* :sparkles: Gitops for Gitlab-ci-catalog job ([2372667](https://github.com/cloud-pi-native/socle/commit/2372667578c775f3d80a4ee812b991f42a803317))
* :zap: add gitlab-runner tolerations ([00cc788](https://github.com/cloud-pi-native/socle/commit/00cc788c39231e36f08548dd0f332b9a568dd190))
* :zap: GitOps jobs for Gitlab post-configuration ([5ad6df0](https://github.com/cloud-pi-native/socle/commit/5ad6df0a2299cf10d57e44ec3ec513a886221fd2))
* :zap: GitOps jobs for Gitlab-runner post-configuration ([a81d337](https://github.com/cloud-pi-native/socle/commit/a81d337dffb7f74922356284b9cc4f4b3c70431a))
* :zap: GitOps jobs for Harbor post-configuration ([92be39a](https://github.com/cloud-pi-native/socle/commit/92be39a06eea8fb3cd56c6efda06fd3bc5dd9c52))
* :zap: GitOps jobs for Keycloak post-configuration ([d1b2ef9](https://github.com/cloud-pi-native/socle/commit/d1b2ef996a1ac7517641e5cbb77ddedcef780225))
* :zap: GitOps jobs for Sonarqube post-configuration ([5e10768](https://github.com/cloud-pi-native/socle/commit/5e1076885842d011b3bcfc721dff0264856e95bd))
* ✨ Add Kyverno in GitOps mode ([9af1182](https://github.com/cloud-pi-native/socle/commit/9af1182fdc9a4cf7963436f3956a481086e0def0))
* automate the generation of the {{ dsc_name }}.json ([973dbaf](https://github.com/cloud-pi-native/socle/commit/973dbaf90b06f0f429c56d7f8ae5870c1fb2c874))
* gitops console deployment ([1802764](https://github.com/cloud-pi-native/socle/commit/1802764d6b10574f390c897558e5085574fca3a2))
* remove update inventory task from post-install ([9e6ab59](https://github.com/cloud-pi-native/socle/commit/9e6ab5923ee114c8e564ee312d477381fd45b5b9))


### Bug Fixes

* :art: GitLab runner generation ([58c0151](https://github.com/cloud-pi-native/socle/commit/58c0151fff6d6a44889c3c71a393244548115e9d))
* :art: JSON conf generation ([e21b186](https://github.com/cloud-pi-native/socle/commit/e21b186eabc8ffee455a324d01243575f7e5cfcc))
* :art: Missing or bad observatorium global values ([488039b](https://github.com/cloud-pi-native/socle/commit/488039b7d570735fcb60326eb3df821c120c3ee9))
* :bug: add missing mapper in generic client scope ([448c5c4](https://github.com/cloud-pi-native/socle/commit/448c5c43e6419fec048736909f67a6d7cfd3b8c1))
* :bug: GitLab metrics additionalLabels ([81ceb68](https://github.com/cloud-pi-native/socle/commit/81ceb682759513d782661a116ea13320b8121537))
* :bug: gitOps post-conf ([4a4d857](https://github.com/cloud-pi-native/socle/commit/4a4d857f76386cd6107b85a86c8802aabd20d302))
* :bug: kaniko config used the wrong url ([ca37f0a](https://github.com/cloud-pi-native/socle/commit/ca37f0a6f46d2927a7a32fd8452d9b9cc95ccc34))
* :bug: proxy wrong required installEnabled ([f312177](https://github.com/cloud-pi-native/socle/commit/f312177161a1b8e6e6dcd6bcab11568255b1d506))
* :bug: remove grafana required installEnabled ([7753292](https://github.com/cloud-pi-native/socle/commit/77532928991c8de2789ce6425fabc5353296844c))
* :bug: Wrong GitLab Operator repository value ([3e40bbe](https://github.com/cloud-pi-native/socle/commit/3e40bbee6721e246c3d0ccad287b763ae9a60385))
* :fire: Remove needs update check ([e44b0d6](https://github.com/cloud-pi-native/socle/commit/e44b0d65132237be4a686ef42f0525e1d6e0df98))

## [3.12.0](https://github.com/cloud-pi-native/socle/compare/v3.11.1...v3.12.0) (2025-06-13)


### Features

* :arrow_up: Upgrade GitLab Operator and GitLab ([3743711](https://github.com/cloud-pi-native/socle/commit/37437113d1bfb880e452d42dc7697b071598ebef))
* :arrow_up: upgrade grafana dashboards ([62689cf](https://github.com/cloud-pi-native/socle/commit/62689cfdbea4dae34c21161ca0820482fdec466d))
* :lipstick: prefix argo Application with environment name ([e162171](https://github.com/cloud-pi-native/socle/commit/e162171ed80576b04da36999217d7571973d9dfe))
* :lipstick: suffix argo Application with environment name ([cc63780](https://github.com/cloud-pi-native/socle/commit/cc6378081790ec5acd38ecff69ac47910cbf9ca6))
* :rocket: add external GitOps repo config ([5d3ff39](https://github.com/cloud-pi-native/socle/commit/5d3ff39d44d40850b5c60d39ff56e615475cae92))
* :sparkles: Add certmanager GitOps ([cc34f1e](https://github.com/cloud-pi-native/socle/commit/cc34f1e10fd68bea3d2df50798070f4266877368))
* :sparkles: allow GitOps infra variables override ([cd4a325](https://github.com/cloud-pi-native/socle/commit/cd4a32503513c1132b6ed852e281ff62185c4637))
* :sparkles: Argocd GitOps deployment ([0a2e688](https://github.com/cloud-pi-native/socle/commit/0a2e688fc17067cbfb95d1e618a9004f2fc082a9))
* :sparkles: Gitlab-ci pipelines exporter GitOps deployment ([da67ab9](https://github.com/cloud-pi-native/socle/commit/da67ab9a97f46a027d1f21fcb9b290d4154c7a1d))
* :sparkles: Gitlab-runner GitOps deployment ([28f776f](https://github.com/cloud-pi-native/socle/commit/28f776f9d6b9f40638a92a81b9088e743979d680))
* :zap: prefix kv name with dso- ([a79f6dd](https://github.com/cloud-pi-native/socle/commit/a79f6dd79470716cca7140e1b2faf8e0d70bb1e7))
* gitops nexus deployment ([80879b4](https://github.com/cloud-pi-native/socle/commit/80879b4ff141a42cb4ff6499f59905954c46040c))


### Bug Fixes

* :bug: Adapt get-credentials admin tools ([ec302c9](https://github.com/cloud-pi-native/socle/commit/ec302c93fc73842d9105c7588c5e6a656d6d331a))
* :bug: add missing prefix in secret name ([06ed67f](https://github.com/cloud-pi-native/socle/commit/06ed67f5d405a8306af8303645843fe1bc1a470c))
* :construction: report missing refactoring on Nexus values ([9023019](https://github.com/cloud-pi-native/socle/commit/902301971ea197767485901da5171585ae082201))
* :wrench: ": |" rendering values ([6602560](https://github.com/cloud-pi-native/socle/commit/6602560fc6d31aacc47f372e6bf0019c26f3bd35))
* :wrench: escape $ character ([255802f](https://github.com/cloud-pi-native/socle/commit/255802f12435998e8fc027759c5c5c7c09b75b9a))
* :wrench: existing secrets retrieval for migration ([b719144](https://github.com/cloud-pi-native/socle/commit/b719144cc43fa363797dbd8608cb8828ef6e9b89))
* :wrench: tasks execution condition ([459c5e8](https://github.com/cloud-pi-native/socle/commit/459c5e8f0aff5ffd1339457711553a5506031930))
* :wrench: vault post-install order ([f02eb13](https://github.com/cloud-pi-native/socle/commit/f02eb13d02d54bcfa44fa415d277ae7b4b25432f))
* 🐛 Change registry for certmanager ([7147af4](https://github.com/cloud-pi-native/socle/commit/7147af4ff5022923b22eb1e9b1a90a3def1deb3e))
* 🐛 Change registry for certmanager ([c28c41b](https://github.com/cloud-pi-native/socle/commit/c28c41b9c4b67deadf021cb6c174c8784203040c))
* 🐛 Override fullname ([7147af4](https://github.com/cloud-pi-native/socle/commit/7147af4ff5022923b22eb1e9b1a90a3def1deb3e))
* adding kubeinfra var before checks ([02e2a66](https://github.com/cloud-pi-native/socle/commit/02e2a66ebb201850753c39a1b9782d7b0bc5adbd))
* need allowInsecureImages with vault path ([68ed760](https://github.com/cloud-pi-native/socle/commit/68ed760de8cb22e666eaacf6c3e1afa096915472))

## [3.11.1](https://github.com/cloud-pi-native/socle/compare/v3.11.0...v3.11.1) (2025-05-15)


### Bug Fixes

* :wrench: avoid failure with missing harbor ([436396e](https://github.com/cloud-pi-native/socle/commit/436396eb36d6b1bfe2ace0f9ac38ecb5bd852c3d))
* :wrench: missing conditions for infra tools ([72b2de3](https://github.com/cloud-pi-native/socle/commit/72b2de3df56900d3591aa1b6ca4f833d3e7cc114))
* add root domain var to gitlab ci variables ([2b462b6](https://github.com/cloud-pi-native/socle/commit/2b462b6a5d879fba62987d33238209fff724c1bd))

## [3.11.0](https://github.com/cloud-pi-native/socle/compare/v3.10.0...v3.11.0) (2025-05-12)


### Features

* :arrow_up: Upgrade GitLab to 17.11.2 version ([83de0b7](https://github.com/cloud-pi-native/socle/commit/83de0b7b8a0d862fb6332c56a36935ecfbea1f54))
* :construction: adding the gitlab token in Vault ([3a8a902](https://github.com/cloud-pi-native/socle/commit/3a8a9026df9ce6020c8962547db556bd3baa461f))
* :sparkles: add vault update secret ([963507e](https://github.com/cloud-pi-native/socle/commit/963507ee304510a8da3af6d8ffeab22ae6d46703))
* :sparkles: Grafana instances GitOps install ([53dc04c](https://github.com/cloud-pi-native/socle/commit/53dc04c08a1a7fc74f0cee6bfa6d35ed747dc4b3))


### Bug Fixes

* :bug: GitOps Sonar db username ([bf3d1bb](https://github.com/cloud-pi-native/socle/commit/bf3d1bb84b45c5b30966a18b5e98cb9b90a8554d))
* :bug: missing repo-creds ([5369c95](https://github.com/cloud-pi-native/socle/commit/5369c956f730dbffc710dfbc44ffee81e71fddf7))

## [3.10.0](https://github.com/cloud-pi-native/socle/compare/v3.9.1...v3.10.0) (2025-04-29)


### Features

* :sparkles: enable registry-1.docker.io argo login ([f62a90c](https://github.com/cloud-pi-native/socle/commit/f62a90c20a61ecc544d57604d5a387114311f6c3))
* :sparkles: Harbor GitOps install ([7d78602](https://github.com/cloud-pi-native/socle/commit/7d78602fa66090169cbc44629890675d6af88734))
* :sparkles: Vault Gitops deployment ([14c4a0e](https://github.com/cloud-pi-native/socle/commit/14c4a0e3bedbbc9dfd1e49e3b2da1ea245e2df44))


### Bug Fixes

* :bug: fixing generated yaml for observatorium ([b48cd44](https://github.com/cloud-pi-native/socle/commit/b48cd448688278d35a4465321fafc1b453393fc4))
* :wrench: fullnameOverride ([4ca8dba](https://github.com/cloud-pi-native/socle/commit/4ca8dbae831d2117291f5d75e90a0247dba81138))
* **1580:** Fix Ephemeral storage issue ([f0e9efa](https://github.com/cloud-pi-native/socle/commit/f0e9efa73a8f454d22344ba905e563f9a611586c))

## [3.9.1](https://github.com/cloud-pi-native/socle/compare/v3.9.0...v3.9.1) (2025-04-25)


### Bug Fixes

* :bug: Missing CRD property type ([#540](https://github.com/cloud-pi-native/socle/issues/540)) ([83a7c2c](https://github.com/cloud-pi-native/socle/commit/83a7c2c62d4c88f64c23ca472a56aa28d4e97089))
* :wrench: duplicate changelog entries ([#539](https://github.com/cloud-pi-native/socle/issues/539)) ([83a7c2c](https://github.com/cloud-pi-native/socle/commit/83a7c2c62d4c88f64c23ca472a56aa28d4e97089))

## [3.9.0](https://github.com/cloud-pi-native/socle/compare/v3.8.0...v3.9.0) (2025-04-25)


### Features

* :sparkles: add observatorium deployment ([#485](https://github.com/cloud-pi-native/socle/issues/485)) ([32ea268](https://github.com/cloud-pi-native/socle/commit/32ea26876b9653e6df02eb6216efe8ca51133c7b))
* :sparkles: use helm values for service and pod monitor label ([5e720b1](https://github.com/cloud-pi-native/socle/commit/5e720b1ee3fc704dbb671939ec7ec6e91e72990c))

## [3.8.0](https://github.com/cloud-pi-native/socle/compare/v3.7.1...v3.8.0) (2025-04-24)


### Features

* :recycle: Adapt GitLab Operator install to non cluster scoped ([6f49175](https://github.com/cloud-pi-native/socle/commit/6f491757d894538969c65a0d197f2538e3c7f15b))
* :sparkles: add post-install vault-secrets ([48a98d6](https://github.com/cloud-pi-native/socle/commit/48a98d6eafdec3e8e3664140d1c2f49f9cd688fe))
* :sparkles: Sonarqube GitOps install ([48f6a73](https://github.com/cloud-pi-native/socle/commit/48f6a73a7294bbc55de10feecaab40e5e2b47308))


### Bug Fixes

* :arrow_up: Upgrade GitLab Operator and GitLab ([ebfbc99](https://github.com/cloud-pi-native/socle/commit/ebfbc9979f03efac2eb734805621c83befba1552))

## [3.7.1](https://github.com/cloud-pi-native/socle/compare/v3.7.0...v3.7.1) (2025-04-07)


### Bug Fixes

* :bug: Gitlab Runner resources overwrite condition ([45a4dfe](https://github.com/cloud-pi-native/socle/commit/45a4dfee8cf3ecceb10ca7fa95e44e9e57acbcfc))

## [3.7.0](https://github.com/cloud-pi-native/socle/compare/v3.6.0...v3.7.0) (2025-04-07)


### Features

* :arrow_up: Upgrade GitLab ([39d4335](https://github.com/cloud-pi-native/socle/commit/39d4335f555f43c74d0ad25f86713c3186305866))
* :memo: Update README with GitOps part ([db4e3f9](https://github.com/cloud-pi-native/socle/commit/db4e3f9d8a05b54399d0c20af0f0e2b30500468a))
* :sparkles: Add GitOps watchpoint and adapt apps files rendering ([6b28d11](https://github.com/cloud-pi-native/socle/commit/6b28d1180d65c7b8bd02d59bb5545f514bbca6ec))
* :sparkles: enable registry choice ([1bf8278](https://github.com/cloud-pi-native/socle/commit/1bf82780d78ebe0be88f2c1c5535753b973926fd))
* :sparkles: Introducing GitOps install (base + keycloak) ([0da06a0](https://github.com/cloud-pi-native/socle/commit/0da06a0bfc8e25db078e99d4ca50aeac9422718a))


### Bug Fixes

* :adhesive_bandage: Adapt some README parts + add content ([984e5b4](https://github.com/cloud-pi-native/socle/commit/984e5b4ade70cb06f341540b876b5fb52bef6fd5))
* :adhesive_bandage: GitOps message ([a9c11a0](https://github.com/cloud-pi-native/socle/commit/a9c11a0aa4aa4c5040f1ff7b18b0af4403f98eb0))
* :art: Set targetRevision to develop ([d87a1e0](https://github.com/cloud-pi-native/socle/commit/d87a1e0bfbd07bf9b6fbfcb694e07eef2c652320))
* :bug: eslint "ignores" pattern ([fe2f69b](https://github.com/cloud-pi-native/socle/commit/fe2f69bef230b9d2371c5e1d4405c0bd191a37c0))
* :bug: GitOps watchpoint message ([b55de26](https://github.com/cloud-pi-native/socle/commit/b55de26451d5c177563f7976c73bc7dc2e96b050))
* :bug: Vault backups (DSO + infra) ([3f9601d](https://github.com/cloud-pi-native/socle/commit/3f9601d8736c81d99638f6aa852e60cafa00e598))
* :rotating_light: Exclude README from linter ([d372165](https://github.com/cloud-pi-native/socle/commit/d372165f3b09d0b8a679ad983e9447e869edb541))
* :wrench: gitops proxies rendering ([c7d8ee4](https://github.com/cloud-pi-native/socle/commit/c7d8ee462125d13faef1b66e88744dabccd3c057))
* :wrench: keycloak infra validate_certs ([40c9092](https://github.com/cloud-pi-native/socle/commit/40c909208af9ec283e0290f965af5cbbd6a62d17))
* :wrench: keycloak pod label ([4f602bd](https://github.com/cloud-pi-native/socle/commit/4f602bd8e2aaae8ea8ac0457775d0cf0f0f67f4c))
* :wrench: keycloak pod label ([c7e7efd](https://github.com/cloud-pi-native/socle/commit/c7e7efd2f9a3f6358c8a2c3341fbb016ff475d88))
* :wrench: keycloak validate_certs ([25b1d54](https://github.com/cloud-pi-native/socle/commit/25b1d548c6ed68f8ca2ecfbee01e39608e5d53d9))
* :wrench: keycloak validate_certs and CRD parameter ([8dde28f](https://github.com/cloud-pi-native/socle/commit/8dde28f1d31f04545609bac2b7f7e54cc6c24788))
* :wrench: update helm registry and fix install tasks ([9bd9ff4](https://github.com/cloud-pi-native/socle/commit/9bd9ff44bc255a85a658932e96608585d280b17a))

## [3.6.0](https://github.com/cloud-pi-native/socle/compare/v3.5.1...v3.6.0) (2025-03-24)


### Features

* :zap: activation of cnpg Pooler (BgBouncer) for Gitlab database ([ec62b6a](https://github.com/cloud-pi-native/socle/commit/ec62b6a0e2c59244886de4305adfc22199444e10))
* :zap: activation of cnpg Pooler (PgBouncer) for Gitlab database ([e4c084c](https://github.com/cloud-pi-native/socle/commit/e4c084c4b97a160055a90baaa18eb0eb2b42ef6a))


### Bug Fixes

* :art: securityContext settings + replicaCount ([7613c59](https://github.com/cloud-pi-native/socle/commit/7613c5988ff556f99234e370379ed2033bdce06b))

## [3.5.1](https://github.com/cloud-pi-native/socle/compare/v3.5.0...v3.5.1) (2025-03-14)


### Bug Fixes

* :bug: Fix dso-config initialization ([2dfdaf9](https://github.com/cloud-pi-native/socle/commit/2dfdaf9ba1c03555b7122b30070c8fe820a161af))

## [3.5.0](https://github.com/cloud-pi-native/socle/compare/v3.4.0...v3.5.0) (2025-03-13)


### Features

* :arrow_up: Upgrade GitLab to version 17.9.2 + adapt some values ([21c5647](https://github.com/cloud-pi-native/socle/commit/21c56474aee4f0ebc1c31b760b0a3d40be5cdec5))


### Bug Fixes

* :bug: GitLab value indentation ([3698627](https://github.com/cloud-pi-native/socle/commit/3698627aa8d18f0ff9ea1f51ea04d6b7fa325f26))
* :bug: remove duplicate spec: ([83c77d2](https://github.com/cloud-pi-native/socle/commit/83c77d286ef0d407d4e499a8bfd4ec184a1b1606))

## [3.4.0](https://github.com/cloud-pi-native/socle/compare/v3.3.1...v3.4.0) (2025-03-05)


### Features

* :arrow_up: Upgrade Keycloak to version 26.1.2 ([8bfef6d](https://github.com/cloud-pi-native/socle/commit/8bfef6d389fe4b4e38b23c3304e568d29c337791))
* :sparkles: Add Console server restart tasks and messages ([7ee5b95](https://github.com/cloud-pi-native/socle/commit/7ee5b95b6a6999a9dae5cfe603b57cfdb273182f))
* :sparkles: Add keycloak admin reset playbook ([da2a596](https://github.com/cloud-pi-native/socle/commit/da2a59663154e6c4cc3a6ea78df78bb4b4794a62))
* :sparkles: Add keycloak user unlock playbook ([129b34e](https://github.com/cloud-pi-native/socle/commit/129b34e09e052b18ab0f2fd4ac6b661b1c2a18dc))
* :sparkles: introduce gitlab backup ([6f95582](https://github.com/cloud-pi-native/socle/commit/6f95582f380783bfa66be2979d8a9d52a950eaf7))
* :sparkles: Upgrade Keycloak to 26.1.3 version ([773adbd](https://github.com/cloud-pi-native/socle/commit/773adbdd9174ecb27f699ddd895fbee7c581a3ef))


### Bug Fixes

* :rotating_light: Comments indentation ([58a0263](https://github.com/cloud-pi-native/socle/commit/58a02633eae32d131bea752d4910beaec9fc1f90))
* :wrench: forgot validate_certs ([74ebc12](https://github.com/cloud-pi-native/socle/commit/74ebc12f559cf64eb3383daf31fd9a43edc329eb))

## [3.3.1](https://github.com/cloud-pi-native/socle/compare/v3.3.0...v3.3.1) (2025-02-20)


### Bug Fixes

* :bug: Keycloak set kc_access_token ([36b0460](https://github.com/cloud-pi-native/socle/commit/36b0460b8ca43b116d64127a1f2937f2a520c1b1))

## [3.3.0](https://github.com/cloud-pi-native/socle/compare/v3.2.2...v3.3.0) (2025-02-20)


### Features

* :arrow_up: upgrade console chart to v2 ([d6384c2](https://github.com/cloud-pi-native/socle/commit/d6384c2305fa173306c53823f3bf8e01f6b9a5ce))
* :sparkles: add wal parallelism when restoring cnpg db ([5c17325](https://github.com/cloud-pi-native/socle/commit/5c17325195f15a7769e32393571a4e0fdd29e0fc))
* :zap: improve gitaly availability ([f320927](https://github.com/cloud-pi-native/socle/commit/f320927a089d0cfb132b3dd89e9ab4a7318bbbe3))


### Bug Fixes

* :bug: ignore proxy in kaniko args if not in dsc ([63b929f](https://github.com/cloud-pi-native/socle/commit/63b929f90d9fcaf167f890ac0ed8df8a4a132879))
* :bug: Reset Keycloak admin fact and API token ([3137c69](https://github.com/cloud-pi-native/socle/commit/3137c69b0cfc4e2fed1d127be5371fbf7610a2b0))
* :bug: Set Keycloak permanent admin user ([bddceeb](https://github.com/cloud-pi-native/socle/commit/bddceeb79528e27bf0e7442d237cdd73c6f0d91e))
* :wrench: platform security context ([5fc5921](https://github.com/cloud-pi-native/socle/commit/5fc592143e77ebe5c66afc7f69fdf39d3edde98b))


### Performance Improvements

* :art: Add when condition ([6209903](https://github.com/cloud-pi-native/socle/commit/62099031fe41fd5d71fb4a73e0bf8f289b3fc95d))

## [3.2.2](https://github.com/cloud-pi-native/socle/compare/v3.2.1...v3.2.2) (2025-02-07)


### Bug Fixes

* :bug: add proxycache into gitlab-ci kaniko args ([a270f68](https://github.com/cloud-pi-native/socle/commit/a270f687196052a92dd2dac2664ceddb08fa606b))
* :bug: Install Kyverno task ([9deeb17](https://github.com/cloud-pi-native/socle/commit/9deeb17f01521f5e37f00ca96098a5f36cb9a0b1))
* :bug: update argo-cd default admin group ([716828b](https://github.com/cloud-pi-native/socle/commit/716828b7efca71c1db94ff6fe9d67397fa3bd566))
* :bug: when two or more argocd installed argocd need labelKey ([c7bd96a](https://github.com/cloud-pi-native/socle/commit/c7bd96ab6aaa24e0ee59146c081b57952e9aae9d))

## [3.2.1](https://github.com/cloud-pi-native/socle/compare/v3.2.0...v3.2.1) (2025-02-04)


### Bug Fixes

* :bug: Fix Harbor ingress values ([d4dc82d](https://github.com/cloud-pi-native/socle/commit/d4dc82de3fecb0be75b61875d0c15b0b03f23fde))


### Performance Improvements

* :zap: improve argo-cd resource exclusions ([59010df](https://github.com/cloud-pi-native/socle/commit/59010df7673dc4521a9bd10c6cb3c63d94f78eb1))

## [3.2.0](https://github.com/cloud-pi-native/socle/compare/v3.1.0...v3.2.0) (2025-01-27)


### Features

* :sparkles: Upgrading GitLab to v17.8.1 ([cef49de](https://github.com/cloud-pi-native/socle/commit/cef49de47bfbec88d50f9766b3d75a57c669219f))


### Bug Fixes

* :bug: add missing keycloak default client scope ([ae50ee2](https://github.com/cloud-pi-native/socle/commit/ae50ee2c5f5fa5e35788752b6f8d42c0de63d795))

## [3.1.0](https://github.com/cloud-pi-native/socle/compare/v3.0.0...v3.1.0) (2025-01-13)


### Features

* :arrow_up: upgrade keycloak dsfr theme to v2.1.4 ([ace8896](https://github.com/cloud-pi-native/socle/commit/ace88966d2a9960a1ed6fd073358e68420b0147b))
* :arrow_up: upgrade sonarqube to v10.8.1 ([a4acb05](https://github.com/cloud-pi-native/socle/commit/a4acb050294a78e932b84cdd4983e0764e08761e))


### Bug Fixes

* :bug: correctly handle branch protection on catalog ([044ec00](https://github.com/cloud-pi-native/socle/commit/044ec00a6fa5373f7c7fb4c4abe58f8d56117ab9))
* :bug: correctly handle console installation ([a7c0983](https://github.com/cloud-pi-native/socle/commit/a7c098332ae5b4b86e1c6d75003bc4904c7def26))

## [3.0.0](https://github.com/cloud-pi-native/socle/compare/v2.14.0...v3.0.0) (2025-01-09)


### ⚠ BREAKING CHANGES

* :boom: Upgrade Nexus version to 3.76.0

### Features

* :boom: Upgrade Nexus version to 3.76.0 ([db44dfd](https://github.com/cloud-pi-native/socle/commit/db44dfda0f5c5cd54169cf4921ce364603d1b4e8))


### Bug Fixes

* :bug: Add first install check to prevent failures on upgrades ([e1cc7b3](https://github.com/cloud-pi-native/socle/commit/e1cc7b30ba249bb12fe1017aecf9fad457095b25))


## [2.14.0](https://github.com/cloud-pi-native/socle/compare/v2.13.0...v2.14.0) (2024-12-10)


### Features

* :arrow_up: upgrade argo-cd to v2.13.1 ([975db7d](https://github.com/cloud-pi-native/socle/commit/975db7d97322fa7d38692b5a60d169d3c33edb49))
* :arrow_up: upgrade harbor to v2.12.0 ([35d9487](https://github.com/cloud-pi-native/socle/commit/35d94872737615841a9f5ccf1004e2de0e851856))
* :arrow_up: upgrade sonarqube to v10.7.0 ([466f60c](https://github.com/cloud-pi-native/socle/commit/466f60c20ef70877b2b4943ddafd013a68f038f9))

## [2.13.0](https://github.com/cloud-pi-native/socle/compare/v2.12.4...v2.13.0) (2024-12-10)


### Features

* :arrow_up: upgrade keycloak to v26.0.5 ([2c1401e](https://github.com/cloud-pi-native/socle/commit/2c1401efdbf9f3424310bc637c94bbf9057b7236))
* :arrow_up: Upgrade Vault version from 1.14.0 to 1.18.1 ([a2bb7c0](https://github.com/cloud-pi-native/socle/commit/a2bb7c082672d6421e9bba33111d4fb0dd9d3ac9))
* :sparkles: add sonar cnes report allowing exports ([8021d91](https://github.com/cloud-pi-native/socle/commit/8021d91b6c7d6676f50165bfb385add55035fe4c))
* :sparkles: handle CNPG cluster images override ([a28088e](https://github.com/cloud-pi-native/socle/commit/a28088efd7f4b1f4ba7f6ea3eeec10148613bcb0))


### Bug Fixes

* :art: Add missing Argo CD ingressClassName ([bc39fe0](https://github.com/cloud-pi-native/socle/commit/bc39fe0e768c480e92483ffdc313367dfeada16f))
* :bug: correctly handle imageName variable ([db04671](https://github.com/cloud-pi-native/socle/commit/db04671d8819bf5ee2b17c6cd813e2d0c8b6c3ea))
* :bug: Fix some alert rules (missing namespace label) ([6a91a7f](https://github.com/cloud-pi-native/socle/commit/6a91a7fc0f768aeb800924044c33b8a576317768))
* :pencil2: ansible-lint ([5278669](https://github.com/cloud-pi-native/socle/commit/527866962aa6cfac688806ca4088a9ce8fedd546))
* :pencil2: grammar, description's 76 char width and full stop, fix urls, remove ref to bitnami for argocd & sonarqube ([f57aceb](https://github.com/cloud-pi-native/socle/commit/f57aceb8ecb36a10bf602fc121a98c418dfa6758))
* :pencil2: https links ([80412d6](https://github.com/cloud-pi-native/socle/commit/80412d6328325e7425da78a820c24562fbd15634))
* :pencil2: typos, grammar, double/end-of-line spaces ([fa8fecb](https://github.com/cloud-pi-native/socle/commit/fa8fecbadb1db692fa8bec66dc9131ff862162bc))
* :rotating_light: eslint ([16492de](https://github.com/cloud-pi-native/socle/commit/16492de973f50d488f4975ccc9f4f5144e7541d5))


### Reverts

* :rewind: CHANGELOG.md ([7483100](https://github.com/cloud-pi-native/socle/commit/7483100310ac8959b677df0cae6270d3cbbd543a))

## [2.12.4](https://github.com/cloud-pi-native/socle/compare/v2.12.3...v2.12.4) (2024-10-28)


### Bug Fixes

* :recycle: improve customization for ingress annotations ([d15fc30](https://github.com/cloud-pi-native/socle/commit/d15fc30596ebc661ba90c0576340884985b572fb))

## [2.12.3](https://github.com/cloud-pi-native/socle/compare/v2.12.2...v2.12.3) (2024-10-22)


### Bug Fixes

* :bug: add default values for nexus and gitlab-ci-pipelines-exporter ([58895d5](https://github.com/cloud-pi-native/socle/commit/58895d510aea666c0ede255f9cf4029d6e48f3dd))

## [2.12.2](https://github.com/cloud-pi-native/socle/compare/v2.12.1...v2.12.2) (2024-10-21)


### Bug Fixes

* :bug: configure nexus docker proxy only if enabled in dsc ([f7546cf](https://github.com/cloud-pi-native/socle/commit/f7546cf2de6f01d2950d69f1998f4f57746194bb))
* :bug: handle proxies for gitlab-ci-pipeline-exporter ([63e66b1](https://github.com/cloud-pi-native/socle/commit/63e66b13cfe94da9e12bc04001bb13a3b44db190))

## [2.12.1](https://github.com/cloud-pi-native/socle/compare/v2.12.0...v2.12.1) (2024-10-18)


### Bug Fixes

* :bug: always b64 encode exposed_ca_pem because it is decoded ([2237f93](https://github.com/cloud-pi-native/socle/commit/2237f9395d33c78513a2c2bde5eb6e6f96ef9e9b))

## [2.12.0](https://github.com/cloud-pi-native/socle/compare/v2.11.2...v2.12.0) (2024-10-18)


### Features

* :sparkles: Add gitops observability ([bbe43f6](https://github.com/cloud-pi-native/socle/commit/bbe43f6bd916c28dffe3a5ca86cb657d9b29d7c6))
* :sparkles: Improve PVC alerting ([2ada7d7](https://github.com/cloud-pi-native/socle/commit/2ada7d741c0a4ad7066ab6c9b11bd06aee8cc44b))


### Bug Fixes

* :bug: argocd controller needs proxy envVar ([c6c2a65](https://github.com/cloud-pi-native/socle/commit/c6c2a65326e963be654d13123517946e749edb50))
* :bug: handle minio cli extra args from dsc ([d89f278](https://github.com/cloud-pi-native/socle/commit/d89f2780e15334e058876b86a9227184b581d76f))

## [2.11.2](https://github.com/cloud-pi-native/socle/compare/v2.11.1...v2.11.2) (2024-10-16)


### Bug Fixes

* :bug: fix compression on cnpg clusters ([5998632](https://github.com/cloud-pi-native/socle/commit/59986327ae1646b563ea3a4f0d9f749675c15316))

## [2.11.1](https://github.com/cloud-pi-native/socle/compare/v2.11.0...v2.11.1) (2024-10-16)


### Bug Fixes

* :lock: Upgrade GitLab due to CVE-2024-9164 ([25dfeff](https://github.com/cloud-pi-native/socle/commit/25dfeff420e00f17105ab5229cc8b37c984509df))

## [2.11.0](https://github.com/cloud-pi-native/socle/compare/v2.10.1...v2.11.0) (2024-10-14)


### Features

* :zap: Add postgresWalMaxSlotKeepSize parameter ([780834a](https://github.com/cloud-pi-native/socle/commit/780834a229d5c04bfde69d9f149f8a1a4a810aaa))


### Bug Fixes

* :bug: disable cnpg backup on restore mode ([96d13c0](https://github.com/cloud-pi-native/socle/commit/96d13c06c630734f35930b93cef7111fe3bf6756))
* :bug: fix argocd install with proxy ([ba8d833](https://github.com/cloud-pi-native/socle/commit/ba8d83349b932103ed42b9c883f991879c9b8c09))

## [2.10.1](https://github.com/cloud-pi-native/socle/compare/v2.10.0...v2.10.1) (2024-10-04)


### Bug Fixes

* :bug: backup system using ansible and dsc ([d8dd0a6](https://github.com/cloud-pi-native/socle/commit/d8dd0a6fb48b5a091566ae8abca3f5452b37026e))

## [2.10.0](https://github.com/cloud-pi-native/socle/compare/v2.9.0...v2.10.0) (2024-10-02)


### Features

* :sparkles: handle cnpg compression and dedicated wal pvc ([25436b5](https://github.com/cloud-pi-native/socle/commit/25436b5ecd4f7428b3f2b59b973fa1b6d8375d4f))


### Bug Fixes

* :bug: correctly handle certs on vault oidc config ([f476694](https://github.com/cloud-pi-native/socle/commit/f476694782c869aa74cf26f4c510b83ea69de7f4))
* :bug: Fix certmanager install failure when values are empty ([b2ee1be](https://github.com/cloud-pi-native/socle/commit/b2ee1bee76d2e85362db3b8a6d1f489b83cb9192))
* :bug: postgresWalPvcSize definition check ([168ff03](https://github.com/cloud-pi-native/socle/commit/168ff03f94afc9aeff682365408fdbb9e42b1fbf))
* :wrench: add default dictionary values for certmanager ([5f5d5a0](https://github.com/cloud-pi-native/socle/commit/5f5d5a07bbb26150fa573fad255b41358fe2bc92))
* :wrench: add kube-apiserver clusterIP in no_proxy ([2f072ec](https://github.com/cloud-pi-native/socle/commit/2f072ec6b95c57b242715e5f6a0d80363dab4433))

## [2.9.0](https://github.com/cloud-pi-native/socle/compare/v2.8.0...v2.9.0) (2024-09-24)


### Features

* :arrow_up: Upgrade GitLab Operator and GitLab instance ([c538677](https://github.com/cloud-pi-native/socle/commit/c538677d45d207cefeb6f7e7c39d4cfc91735ee4))


### Bug Fixes

* :wrench: add .conf-dso-vault-internal in no_proxy ([61e1423](https://github.com/cloud-pi-native/socle/commit/61e14236a123bbc56104d6555cfa15a78f89f3cb))

## [2.8.0](https://github.com/cloud-pi-native/socle/compare/v2.7.0...v2.8.0) (2024-09-13)


### Features

* :sparkles: Add alert rules + fix some alert names ([cf43e63](https://github.com/cloud-pi-native/socle/commit/cf43e6350b2cf2cd231f616fe4eee8ec2c5af604))
* :sparkles: Add alerting rule ([e4b819f](https://github.com/cloud-pi-native/socle/commit/e4b819f4c8d143eb8fd191a3868163dec5508683))
* :sparkles: Add alerts for critical events and PVCs ([e0653fb](https://github.com/cloud-pi-native/socle/commit/e0653fb00030a3d1c31f0ec155519f0f4aba2b9b))
* :sparkles: Add alerts for sealed Vault + refactor ([11c005e](https://github.com/cloud-pi-native/socle/commit/11c005e4289f08b84e71a8af9eafbb2611b58ea0))
* :sparkles: Add and adapt alerting rules ([083c9eb](https://github.com/cloud-pi-native/socle/commit/083c9ebd325dbba52347da9b32766d90b4a6cecb))
* :sparkles: Add Cert-manager alerting rule ([ee335a2](https://github.com/cloud-pi-native/socle/commit/ee335a233f45a397c6e79dec841739472a078f29))
* :sparkles: Add CNPG Operator alerting rule ([aafc4fd](https://github.com/cloud-pi-native/socle/commit/aafc4fd56b76212d2cabeb5072b87a47b1c5de3c))
* :sparkles: Add controller alerting rules + fix redis metrics ([0bdf461](https://github.com/cloud-pi-native/socle/commit/0bdf4610f5d43c7d214dc5a78dc73e8bb0c343b2))
* :sparkles: Add database containes alerting rule ([bb99b3e](https://github.com/cloud-pi-native/socle/commit/bb99b3e1cbd9adfecaf8158c23bc33943bbf25c3))
* :sparkles: add dsc.global.profile: cis ([e1f6622](https://github.com/cloud-pi-native/socle/commit/e1f662216c7495200124c7ec7f29f9ddc73d55c5))
* :sparkles: Add DSO Console alerting ([8992444](https://github.com/cloud-pi-native/socle/commit/89924441f733638815d982a6ef69e2eefc1ceb4e))
* :sparkles: Add GitLab Operator alerting rules ([37521a8](https://github.com/cloud-pi-native/socle/commit/37521a8bc87efcbd05c3f4d8dd16e3d0261efd68))
* :sparkles: Add Harbor alerting rules ([8bc687b](https://github.com/cloud-pi-native/socle/commit/8bc687bae41486b2eb08e11407c9e79d171fdd8a))
* :sparkles: Add Kyverno alerting rules + new crd parameter ([5634d9f](https://github.com/cloud-pi-native/socle/commit/5634d9f97a97a5e9d0eac0e8a126c80e465d3714))
* :sparkles: add pluginDownloadUrl for Keycloak ([79c92f9](https://github.com/cloud-pi-native/socle/commit/79c92f93bd8670952cc294e3db95a06f44e47c2b))
* :sparkles: Add summary to alert rule ([2c7e366](https://github.com/cloud-pi-native/socle/commit/2c7e366f045e92455bc7e07ba2cf8dbe1d956c07))
* :sparkles: Adding Nexus alerting rules ([740dac8](https://github.com/cloud-pi-native/socle/commit/740dac84fe739c05af317eab2f8e3d95628ff8cb))
* :sparkles: Adding SonarQube alerting rules ([c1a4558](https://github.com/cloud-pi-native/socle/commit/c1a455879ff8bcab335f83af35bec75cec468887))
* :sparkles: Change value format on PVC alerting message ([8f7a2e1](https://github.com/cloud-pi-native/socle/commit/8f7a2e13d7090d8e5d98140b595a8636b60cfe68))
* :sparkles: enable argocd applicationset ingress ([ba50e45](https://github.com/cloud-pi-native/socle/commit/ba50e45274885df21bad77575ee01fa3626a63cb))
* :sparkles: Finalizing auto upgrade feature ([593454e](https://github.com/cloud-pi-native/socle/commit/593454e1a02b0f97b9b2dcd07cd90a25a410fd26))
* :sparkles: GitLab webservice alerting rules ([ba294b2](https://github.com/cloud-pi-native/socle/commit/ba294b20ede2e4b7efe8420dfdfb5c4f7e12e423))
* :sparkles: handle cnpg replication and add exposure option ([ddae834](https://github.com/cloud-pi-native/socle/commit/ddae834117394970dd21c21cd5cd877c00bdda4b))
* :sparkles: handle cnpg restore mode ([aa60d15](https://github.com/cloud-pi-native/socle/commit/aa60d15803cbdce606ceb61a7322af5ead2245e4))
* :sparkles: handle global image pull secret ([6d71f5e](https://github.com/cloud-pi-native/socle/commit/6d71f5e1561a247bb48260a223515d14784a79bf))
* :sparkles: handle vault backups ([31cc428](https://github.com/cloud-pi-native/socle/commit/31cc428b62dc665aebf455c4d063d8b414ed45f4))
* :sparkles: Introducing Manage Sonarqube upgrade when needed ([fa79512](https://github.com/cloud-pi-native/socle/commit/fa795123ee6bc5925cd86bada891092f04266c87))
* :sparkles: Keycloak DB PVC alerting + alerts renaming ([8b05f90](https://github.com/cloud-pi-native/socle/commit/8b05f90de7ed7a196ff1d49326562ed03859027f))
* :sparkles: Set alerting default config + enable Keycloak prometheusRule ([5174005](https://github.com/cloud-pi-native/socle/commit/5174005f2ab910b21e40ea1a3b0205eef08086de))
* :sparkles: Vault alerting rules. ([968324c](https://github.com/cloud-pi-native/socle/commit/968324c2e0227336ae1a6b03443598668e79b3f3))
* :wrench: Add overwrite limit for gitlab runner ([d210f0a](https://github.com/cloud-pi-native/socle/commit/d210f0a54a64fa14af11126b63797156e9c815fc))
* :wrench: enable approle authentication on vault ([69ae8bb](https://github.com/cloud-pi-native/socle/commit/69ae8bbe81b13d6b027575e09abdf844ccf0acc7))
* :zap: use cnpg cluster for gitlab ([e5fdd12](https://github.com/cloud-pi-native/socle/commit/e5fdd12b6d0b923775ed04d6180873ec9d8be3d6))
* ✨ add helm repo url ([#279](https://github.com/cloud-pi-native/socle/issues/279)) ([bd15c97](https://github.com/cloud-pi-native/socle/commit/bd15c973ee62b7aafe1bd2bf9b670ea1fff39730))
* upgrade sonarqube to v10.6.1 ([1f31f98](https://github.com/cloud-pi-native/socle/commit/1f31f988407fc009e254e242e378cbbb1941429b))


### Bug Fixes

* :ambulance: Fix use_image_pull_secret fact definition ([7137beb](https://github.com/cloud-pi-native/socle/commit/7137beb187a23d3a05bf51c319ca6d1458249460))
* :art: Change alert severity level ([96509fe](https://github.com/cloud-pi-native/socle/commit/96509fe5c4134d5347452ea58c9f606ed32d1848))
* :art: Fix alerting message ([b33b501](https://github.com/cloud-pi-native/socle/commit/b33b501f75970de1ba8eedeea56b96aae817906b))
* :art: Fix Argo CD dashboard to prevent deprecation ([5210ad9](https://github.com/cloud-pi-native/socle/commit/5210ad93ac9b184959d2c53c44bac3b70553f532))
* :art: Fix Gitaly dashboard to prevent deprecation ([1d64fbb](https://github.com/cloud-pi-native/socle/commit/1d64fbb66322d730dccb4759c5d7093a732463a8))
* :art: Fix GitLab CI Pipelines dashboard to prevent deprecation ([e94d142](https://github.com/cloud-pi-native/socle/commit/e94d14255f9baebf0dc8d045df9bb6654cae10b2))
* :art: Fix Keycloak dashboard to prevent deprecation ([f5d12c9](https://github.com/cloud-pi-native/socle/commit/f5d12c9ed9dd9ef5418cbf1330f5aede84d23d38))
* :art: Fix Nexus dashboard to prevent deprecation ([d6b1620](https://github.com/cloud-pi-native/socle/commit/d6b16208664521d24695f902e9924a079d31dbcd))
* :art: Fix Vault dashboard to prevent deprecation ([bf19a80](https://github.com/cloud-pi-native/socle/commit/bf19a8042637161e8e2e308398a38fefc2c7013e))
* :art: Remove Vault dashboard unnecessary panel ([8eff4cf](https://github.com/cloud-pi-native/socle/commit/8eff4cf27d71309b45c506681ed980762b885fd1))
* :art: Set alert time ([234888a](https://github.com/cloud-pi-native/socle/commit/234888abbc683101250c506ee3cdbb2b18d11c52))
* :art: Update condition for alert deployment ([369244f](https://github.com/cloud-pi-native/socle/commit/369244f80db70bda55fa13c9989c4f643fb8f261))
* :bug: Adapt Argo crb task for haproxy SA ([742ea3a](https://github.com/cloud-pi-native/socle/commit/742ea3a0f4d727f992793d274ecccb6218895baf))
* :bug: Adapt PVCs alerting rules ([9850f6a](https://github.com/cloud-pi-native/socle/commit/9850f6af1e2d888d11d33801e7afa806493e7d07))
* :bug: Add missing requirement (jmespath) ([e7d03cd](https://github.com/cloud-pi-native/socle/commit/e7d03cd0cc8ffcfc3f6d8098f10e715fc3092e94))
* :bug: Adjust time before alerts triggering ([e2d5a6c](https://github.com/cloud-pi-native/socle/commit/e2d5a6c1402816abfbbf81aacb27108019745e35))
* :bug: dispatch ingress requests to vault active node ([b3e43e6](https://github.com/cloud-pi-native/socle/commit/b3e43e6b3771752caba30528f84b4e93ccbcaa80))
* :bug: Fix "Vault Pod not healthy" alert rule. ([715030d](https://github.com/cloud-pi-native/socle/commit/715030df84acbbad5eccb13942e6e3cad6fec87e))
* :bug: Fix Argo CD dashboard ([6fe788d](https://github.com/cloud-pi-native/socle/commit/6fe788d76fc70a2cc5816fbb9f03e6d5718fc9ae))
* :bug: Fix Argo CD dashboard refs ([4219f01](https://github.com/cloud-pi-native/socle/commit/4219f0101d632d77a89f0a3e8f6912c7ab7b5400))
* :bug: Fix Argo CD Helm repo URL ([ed50f06](https://github.com/cloud-pi-native/socle/commit/ed50f06c0b46db9e0d0ff8d09fca44403453bfb8))
* :bug: Fix Argo CD naming + uninstall ([12d821b](https://github.com/cloud-pi-native/socle/commit/12d821b4c1ba5b356ecfba8bfa5432f92e926a5e))
* :bug: Fix default CNPG config ([27df125](https://github.com/cloud-pi-native/socle/commit/27df1254ab967f029fed92f3fd08dec488b5cfdc))
* :bug: Fix get-versions admin playbook ([afd3dd0](https://github.com/cloud-pi-native/socle/commit/afd3dd096e67f8ac53ab67a110a7a6685e95860e))
* :bug: Fix get-versions for cert-manager, CNPG Operator and Grafana Operator ([f580b2e](https://github.com/cloud-pi-native/socle/commit/f580b2e87e952cdb025ddca6a9da31c5b28f9261))
* :bug: Fix grafana template blocs order ([26caac2](https://github.com/cloud-pi-native/socle/commit/26caac2ce202c24b6729faa0799d69c521c94d80))
* :bug: Fix Harbor prometheusrule (name + time) ([4d97dfd](https://github.com/cloud-pi-native/socle/commit/4d97dfd9c30ed48bed10d857a13837ad0d1dee80))
* :bug: Fix missing cnpg default configs ([c05c1a0](https://github.com/cloud-pi-native/socle/commit/c05c1a0ed690d1fdcadb3f75850124b6b81de26a))
* :bug: Fix some alerts duration ([42c07b5](https://github.com/cloud-pi-native/socle/commit/42c07b51a20ea44287f2788a6a998f5b00229304))
* :bug: Fix some Keycloak alerting rules ([bfe0c61](https://github.com/cloud-pi-native/socle/commit/bfe0c61ba483783ca3364a3f19c9a25746feae3b))
* :bug: Fix typo + missing type in CRD ([2201d51](https://github.com/cloud-pi-native/socle/commit/2201d517b09787992987e355b1d00cb5c8395558))
* :bug: Fix Vault backup utils deployment tasks ([3969433](https://github.com/cloud-pi-native/socle/commit/39694338717cac42bd5e4533d9875ddb6743dccc))
* :bug: Get back global.alerting spec in CRD ([2f6c48e](https://github.com/cloud-pi-native/socle/commit/2f6c48ee3397538a38de85d2439209e6146f7d9b))
* :bug: Namespace name in alert message ([9306395](https://github.com/cloud-pi-native/socle/commit/93063956c3489140f6177b14d5d80ac46063e134))
* :bug: Remove legacy GitLab postgresql ServiceMonitor ([961a221](https://github.com/cloud-pi-native/socle/commit/961a221cc34a6755cd4740bd2e218b1231e7e9b5))
* :memo: Fix Argo CD chart refs ([e807345](https://github.com/cloud-pi-native/socle/commit/e807345bf7c789b400f5c993f06945d39fc88c14))
* :memo: Fix Argo CD chart refs + README ([f09cd81](https://github.com/cloud-pi-native/socle/commit/f09cd81c970a2ef257d9b6235eeda34aa0547857))
* :rotating_light: Obvious lint is obvious ([842894b](https://github.com/cloud-pi-native/socle/commit/842894bc1d69ead15b2220b56586655b4153e27f))
* :wrench: argocd ca yaml indent ([80fd035](https://github.com/cloud-pi-native/socle/commit/80fd035f73fc0de3108db09533f32e897dc118fc))
* :wrench: enable the use of proxy for grafana pod ([98f7cc0](https://github.com/cloud-pi-native/socle/commit/98f7cc029616bce2db281d69426e4b2319ca3a84))
* :wrench: enforce gitlab root user email ([2c0515d](https://github.com/cloud-pi-native/socle/commit/2c0515d709456c676fc81446da9ce75a234a20e2))
* :wrench: PascaleCase to camelCase ([45ae3fa](https://github.com/cloud-pi-native/socle/commit/45ae3fa481fdd53ee32cfc3a9a51f824f648c58d))
* :wrench: remove post renderer ([26da2ce](https://github.com/cloud-pi-native/socle/commit/26da2ce698c1a186891cf96a92612e0d2082bc35))
* :wrench: sonarqube db owner ([a494398](https://github.com/cloud-pi-native/socle/commit/a4943985d8615d865dcc86866c87c30da9516b41))


### Performance Improvements

* :zap: Adjusting alert rule ([6745254](https://github.com/cloud-pi-native/socle/commit/67452547cbb836bc4455bfce1abfbf742e3ca42b))
* :zap: One Pod alert to rule them all. ([743d549](https://github.com/cloud-pi-native/socle/commit/743d549e3407c5882897077a24220d059165aa4a))

## [2.7.0](https://github.com/cloud-pi-native/socle/compare/v2.6.0...v2.7.0) (2024-07-09)


### Features

* :sparkles: add dsc.global.offline ([87e6bd6](https://github.com/cloud-pi-native/socle/commit/87e6bd6c1a79cbbeb9113919f7cb73c16736fb0d))
* :sparkles: add dsc.global.platform: rke2 ([48403de](https://github.com/cloud-pi-native/socle/commit/48403de21de0e41a52fef90b0383a0870810942e))
* :sparkles: add proxy cache for Harbor ([77d3207](https://github.com/cloud-pi-native/socle/commit/77d3207691102ac80261fef22f18ea9e2812a8d1))
* :sparkles: Introducing get-versions playbook ([6c0893e](https://github.com/cloud-pi-native/socle/commit/6c0893e99c60d29bacbbf3283cc3902dbc7fabf6))


### Bug Fixes

* :ambulance: add vault jwt auth config ([39d226c](https://github.com/cloud-pi-native/socle/commit/39d226c5a883d9032b04b75fb7cce887da923582))
* :art: Indentation ([0b02c4d](https://github.com/cloud-pi-native/socle/commit/0b02c4df080e530cf3658f45662f8c0306b503a9))
* :bug: Add always tag to cert-manager role ([71e1b3f](https://github.com/cloud-pi-native/socle/commit/71e1b3f45f1795c55e526c49ffc35ee87de7b8a0))
* :bug: Fix placeholder file check ([c71d1e0](https://github.com/cloud-pi-native/socle/commit/c71d1e0b68186f3a4fbf558e46028726d9e04cd2))
* :bug: Fix ServiceMonitor and standalone config ([2b19515](https://github.com/cloud-pi-native/socle/commit/2b1951504eb72db90cdc946a4180ab3210d5ba01))
* :bug: Fix variable name ([0b351f2](https://github.com/cloud-pi-native/socle/commit/0b351f26cb69e629c74517da431e21a44fcfae7f))
* :bug: Fix Vault post-install ([ab06d38](https://github.com/cloud-pi-native/socle/commit/ab06d3889263843d94a5255aa2a569e8269fa3cc))
* :bug: gitlab ci catalog sync ([3421aa9](https://github.com/cloud-pi-native/socle/commit/3421aa9b4af932c3f5043fd4b12f1cd15f90bdef))
* :bug: Set default repo URL + sync.yaml filename ([6c3abde](https://github.com/cloud-pi-native/socle/commit/6c3abde54d964295e64d1ce2e2768caa4c2e7f2c))
* :bug: Vault admin group ([5ff2b52](https://github.com/cloud-pi-native/socle/commit/5ff2b522b1f0a99c38065766c96f3bcd34ed4dda))
* :pencil2: Fix typos ([b15e9d2](https://github.com/cloud-pi-native/socle/commit/b15e9d2ade4c15a640084a17a2bf902d520a854f))
* :wrench: block logic for first console deployment ([068376d](https://github.com/cloud-pi-native/socle/commit/068376dbab6e92364416bf5a79f1c57be9a2aafd))
* :wrench: populate VAULT_TOKEN in dso-config ([e9dad90](https://github.com/cloud-pi-native/socle/commit/e9dad90e5f1271fe6a0b9d9093cc2571d21f9257))
* :wrench: remove force true ([9a2eda6](https://github.com/cloud-pi-native/socle/commit/9a2eda65de245d769546c8f2c732c2cf2c59bfc5))
* 🐛 Fix first install for dso-console ([8ffe6a5](https://github.com/cloud-pi-native/socle/commit/8ffe6a5618ff0a15eb1b48bf44be3f87716ac2d7))

## [2.6.0](https://github.com/cloud-pi-native/socle/compare/v2.5.0...v2.6.0) (2024-06-14)


### Features

* :sparkles: add dsc.global.platform (Vanilla) ([682512f](https://github.com/cloud-pi-native/socle/commit/682512f3af1f97e58d4b9f376884857b89425b5c))
* :sparkles: Add gitlab-ci-pipelines-exporter ([9c47614](https://github.com/cloud-pi-native/socle/commit/9c476141cfe62aa4570bc8daa01076be866fbd61))
* :sparkles: Add keycloak binding, dashboards + refactor ([f447b31](https://github.com/cloud-pi-native/socle/commit/f447b31d39a0b93f157ff57c81511b7890098047))
* :sparkles: Add Keycloak CNPG PodMonitor ([f582691](https://github.com/cloud-pi-native/socle/commit/f582691871396065ec19f4b51f217dc95f24a3ac))
* :sparkles: Add PodMonitor for remaining CNPG clusters ([d8ba40f](https://github.com/cloud-pi-native/socle/commit/d8ba40f8fd7a7af98cc617ff07cbebeef86afae1))
* :sparkles: Declare CNPG Dashboard ([76350c2](https://github.com/cloud-pi-native/socle/commit/76350c23e125e437fd0a45d8f3a69372196b7ce8))
* :sparkles: enable keycloak dsfr theme ([445b819](https://github.com/cloud-pi-native/socle/commit/445b819ad1be5addc93e1e961a471048f2cba3ef))
* :sparkles: Reset Keycloak admin when keycloak secret disapeared ([42bd6cc](https://github.com/cloud-pi-native/socle/commit/42bd6cce27d0821c9e47c735193a4d66ee191b46))
* :sparkles: Set OTP encryption algorithm ([da9c416](https://github.com/cloud-pi-native/socle/commit/da9c416738b906ea556befe3a6b410dc480eb117))
* :sparkles: use cnpg clusters for all services ([400f429](https://github.com/cloud-pi-native/socle/commit/400f429a82a260bca193a1423942988e39b599bf))
* :sparkles: use console chart instead of embed helm in console repo ([64620a2](https://github.com/cloud-pi-native/socle/commit/64620a2d5012e4cb31ab334b47a5286c63a2dd07))
* :technologist: enable oidc connection for admins ([df339a9](https://github.com/cloud-pi-native/socle/commit/df339a9018da3e394cad426c43f73e4994fb5426))
* :zap: Improve Grafana stack install and uninstall ([406c202](https://github.com/cloud-pi-native/socle/commit/406c202bcd6bbbddf406a3a59c5f1dc0b66f4d89))
* :zap: We might need allowCrossNamespaceImport ([ece35a0](https://github.com/cloud-pi-native/socle/commit/ece35a022fb43bbd5baa4dbfe188543fd1bc393e))

:warning: This new version includes several migrations described in the following sections :warning:

#### Databases

Harbor and Console databases have been migrated to CNPG clusters, to perform the migration, follow the steps bellow :

1. Scale down deployments
2. Backup database
3. Deploy CNPG cluster
4. Restore database
5. Scale up deployments

To change Harbor database permission from the old user `registry` to the new one `harbor`, connect to the primary instance of the fresh CNPG cluster and run the following command :

```sh
for tbl in `psql -U postgres -qAt -c "select tablename from pg_tables where schemaname = 'public';" registry`; do
  psql -U postgres -c "alter table \"$tbl\" owner to harbor" registry
done

for tbl in `psql -U postgres -qAt -c "select sequence_name from information_schema.sequences where sequence_schema = 'public';" registry`; do  
  psql -U postgres -c "alter sequence \"$tbl\" owner to harbor" registry
done

for tbl in `psql  -U postgres -qAt -c "select table_name from information_schema.views where table_schema = 'public';" registry`; do  
  psql -U postgres -c "alter view \"$tbl\" owner to harbor" registry
done
```

For more informations, see. https://stackoverflow.com/questions/1348126/postgresql-modify-owner-on-all-tables-simultaneously-in-postgresql

#### Vault

The vault server is now running in HA, which involves migrating to the raft storage backend by following the steps below :

1. Retrieve the credentials for our standalone Vault instance, e.g. :
    ```bash
    ansible-playbook admin-tools/get-credentials.yaml -t vault
    ```

2. Connect to Vault and create a test secret if necessary, or check the secrets already present.

3. Launch Vault HA installation via Vault's Ansible role :
    ```bash
    ansible-playbook install.yaml -t vault
    ```

    The installation will create two new pods which will act as standby instances, but **it will fail to add them to the raft cluster**. This is normal, as the active instance does not yet have raft storage.

4. Open a shell in the vault container on the active Vault pod (vault-0), example in the context of a Vault configured via the conf-dso dsc :
    ```bash
    kubectl -n dso-vault exec -it -c vault conf-dso-vault-0 -- sh
    ```

    The `vi` command is available in the pod. Use it to create a migration configuration file in the `/home/vault` directory, which is writable :
    ```bash
    vi /home/vault/migrate.hcl
    ```

    With the following contents:
    ```bash
    storage_source "file" {
      path = "/vault/data
    }

    storage_destination "raft" {
      path = "/vault/data"
    }

    cluster_addr = "http://127.0.0.1:8201"
    ```

    Then run the following migration command:
    ```bash
    vault operator migrate -config /home/vault/migrate.hcl
    ```

    This will perform the migration and create a `/vault/data/raft` directory.

    Its last line should return the following output :
    ```bash
    Success! All of the keys have been migrated.
    ```

5. Delete the vault-0 pod so that it seals itself and wait for it to restart (state `0/1 Running`).

6. Restart the HA installation, which should now run to completion, and unseal the 3 Vault instances :
    ```bash
    ansible-playbook install.yaml -t vault
    ```

    The three vault pods are then set to READY (1/1) and we are now in **HA** mode.

__Check that the migration is done and healthy :__
- Connect to Vault and make sure our secrets are present.
- Open a shell on each pod and run the `vault status` command. It should tell us :
  - Storage Type" is raft.
  - HA enabled" is set to true.
  - The "HA Mode" of our node (active or standby).
  - The same value between each pod in the last two lines (Index). The value may vary slightly over time between pods, but must not drift too much, otherwise it indicates a synchronization problem.

__Troubleshoot :__

If the Vault cluster finds itself in a state where none of the nodes is a leader, it is possible to re-establish a leader via the following procedure:

1. Remove pods from the Vault cluster

2. Run the following command block:
	```bash
	# Namespace Vault
	VAULT_NS="dso-vault"

	# Vault internal service
	VAULT_INTERNAL_SVC="conf-dso-vault-internal:8201"

	# Vault cluster pod names
	NODES=(
		conf-dso-vault-0
		conf-dso-vault-1
		conf-dso-vault-2
	)

	PEERS="[]"
	for ((i=1; i <= ${#NODES[@]}; ++i)); do
		PEERS=$(echo "$PEERS" | jq --arg i "$(kubectl -n $VAULT_NS exec ${NODES[i]} -c vault -- cat /vault/data/node-id)" --arg s "$VAULT_INTERNAL_SVC" '. + [{ "id": $i, "address": $s, "non_voter": false }]')
	done

	for NODE in ${NODES[*]}; do
		kubectl -n $VAULT_NAMESPACE exec $NODE -c vault -- sh -c "cat > /vault/data/raft/peers.json << $PEERS"
	done
	```

3. Restart the HA installation, which should now run to completion, and unseal the Vault instances:
	```bash
	ansible-playbook install.yaml -t vault
	```

### Bug Fixes

* :ambulance: Add trailing slash to URLs ([6f6beaf](https://github.com/cloud-pi-native/socle/commit/6f6beaf899772e5c4b70c5a9511088415d3416a4))
* :ambulance: Fix dso-config secret ([c6ce806](https://github.com/cloud-pi-native/socle/commit/c6ce806dd78aafc6cc046745c40f42e313da61d2))
* :ambulance: Fix GitLab CI Pipelines Exporter role (token retrieval) ([7949c3e](https://github.com/cloud-pi-native/socle/commit/7949c3e4af1fcf9d7d02f975f15476057bc6c193))
* :ambulance: Removing YAML anchors generating Ansible errors ([5b6d23c](https://github.com/cloud-pi-native/socle/commit/5b6d23c6da339225e4b0c13bb0a0fe041e06f666))
* :art: Fix Argo CD Dashboard ([fcba600](https://github.com/cloud-pi-native/socle/commit/fcba600684511cf0d0b9041a99a82918d1ca4248))
* :art: Fix Keycloak and SonarQube dashboards ([588f986](https://github.com/cloud-pi-native/socle/commit/588f98663eb9f242855762e9f058be12cd042385))
* :art: Fix Nexus dashboard ([6126c2b](https://github.com/cloud-pi-native/socle/commit/6126c2b680671c354c40b8a39d5c031b1c2fc706))
* :art: Fix Vault dashboard ([ea42530](https://github.com/cloud-pi-native/socle/commit/ea425301e9c27af9d737fb2503c6054048350acf))
* :art: Manage datasource UID ([47c8451](https://github.com/cloud-pi-native/socle/commit/47c84517b3122ea23914ab7d088b97705ecbf439))
* :art: use native console cnpg cluster ([2f74868](https://github.com/cloud-pi-native/socle/commit/2f74868410ec24786b34634df6b7e5f87d033b36))
* :bug: Adapt join command for Vault node 3 ([41aa2c1](https://github.com/cloud-pi-native/socle/commit/41aa2c1aeb787e34df8b2769b88786260b9f4b0f))
* :bug: Add conditions to prevent some tasks from failing ([ca79f57](https://github.com/cloud-pi-native/socle/commit/ca79f57db7e9bd1094ae91bd0933045a2a31e325))
* :bug: Add missing postgres delete command ([78bce70](https://github.com/cloud-pi-native/socle/commit/78bce7069c99992043be987c80c99554abbbbe31))
* :bug: add wait endpoints tasks ([8f371ab](https://github.com/cloud-pi-native/socle/commit/8f371ab0a213d83ed2724f6e4bdf4a066e2deac9))
* :bug: cnpg backups management ([5bece28](https://github.com/cloud-pi-native/socle/commit/5bece2888e149df35e264ca74c38941c80a680c0))
* :bug: console deployment related tasks and templates ([742f2ab](https://github.com/cloud-pi-native/socle/commit/742f2ab67a1f94fc60f3be43c6edff4b542b3d07))
* :bug: Fix Argo CD job name ([4a4f6bf](https://github.com/cloud-pi-native/socle/commit/4a4f6bf37a5f0d4b28cfd11dbef68a0c493c804e))
* :bug: Fix CNPG Dashboard namespace selector ([3261b76](https://github.com/cloud-pi-native/socle/commit/3261b76f602d7331f4c61ce268cbd58349c1cef1))
* :bug: Fix conf kind + decoding values ([8504b71](https://github.com/cloud-pi-native/socle/commit/8504b710e664cfed628a7a041f3af2a458de95ca))
* :bug: Fix GitLab Runner and Gitaly dashboards ([960e98f](https://github.com/cloud-pi-native/socle/commit/960e98f5d8382f964a3b5dab1b24c835ea222e4a))
* :bug: Fix HA enablement + OIDC + get credentials ([76a8aa1](https://github.com/cloud-pi-native/socle/commit/76a8aa1ac70b5aeb143ced437f28211100e81a23))
* :bug: Fix Harbor dashboard ([95e317f](https://github.com/cloud-pi-native/socle/commit/95e317ff2f13192222ab259cf45e72f2e67f5895))
* :bug: Fix missing admin-creds secret update ([5724454](https://github.com/cloud-pi-native/socle/commit/57244541f1053f8025a18690eb2d383cebd8dec1))
* :bug: Fix Nexus admin password setting tasks ([b5707f3](https://github.com/cloud-pi-native/socle/commit/b5707f376ce900a0ab88b8367edd431d26b42dcb))
* :bug: Fix some tasks ([9d5bcf8](https://github.com/cloud-pi-native/socle/commit/9d5bcf8d7364b0c72514841bc66810d086213ba8))
* :bug: Fix Vault metric call ([76ded42](https://github.com/cloud-pi-native/socle/commit/76ded42c2cd5e8a3dfa4d532c12691781a3a76c2))
* :bug: get-credentials playbook ([7d91efd](https://github.com/cloud-pi-native/socle/commit/7d91efd74504d11c0bda1b2a10f2750ccdd4284f))
* :bug: gitlab catalog shell script ([e598083](https://github.com/cloud-pi-native/socle/commit/e5980838c6e5b48d332364b76ecc21145c10aafc))
* :bug: handle cnpg backups deactivation ([5563dd9](https://github.com/cloud-pi-native/socle/commit/5563dd94f8d78a58c1f4d22e96d3e9a94ba9d15d))
* :bug: missing pg secret on first console deployment ([dd101d8](https://github.com/cloud-pi-native/socle/commit/dd101d8abbe1007593edf766391c70cdaca06169))
* :bug: Refactor check tasks and fix root_token ([8bcc42a](https://github.com/cloud-pi-native/socle/commit/8bcc42aa25208d9b3d08462585522832a34e571e))
* :bug: Remove unneeded time range ([a0a2a17](https://github.com/cloud-pi-native/socle/commit/a0a2a17f6b94bd643e6ee5574b334374b8e48bba))
* :bug: Upgrade Argo CD to fix servicemonitor deployment ([2d2f417](https://github.com/cloud-pi-native/socle/commit/2d2f41780ca5c1c3014b4382c16a397664a754ce))
* :bug: vault oidc group mapping need full group path ([292d6eb](https://github.com/cloud-pi-native/socle/commit/292d6eb012c51ff81207bfc6bdc56addd1f7212d))
* :memo: Corrections de typos et reformulations ([477b6ad](https://github.com/cloud-pi-native/socle/commit/477b6ad614700d694943fbb4e7fc535840b4efe8))
* :zap: Update retries count ([85602eb](https://github.com/cloud-pi-native/socle/commit/85602eb75ece9d581ccdf70420f42c17bc66ae1c))


### Performance Improvements

* :zap: enable vault ha ([d90ee55](https://github.com/cloud-pi-native/socle/commit/d90ee559884b8eff9ef91075c4d00c42b4b79e74))


### Reverts

* :fire: Reverting commit 2d2f417 ([7ffefc7](https://github.com/cloud-pi-native/socle/commit/7ffefc75ae8000dcea0c963c29c60ae657866992))

## [2.5.0](https://github.com/cloud-pi-native/socle/compare/v2.4.0...v2.5.0) (2024-05-03)


### Features

* :sparkles: add dsc.general.registry ([bd0046c](https://github.com/cloud-pi-native/socle/commit/bd0046c02ba50c7288be5dac7dea60d5c066b091))

## [2.4.0](https://github.com/cloud-pi-native/socle/compare/v2.3.0...v2.4.0) (2024-04-23)


### Features

* :sparkles: Introducing Nexus dedicated blob store ([06c5659](https://github.com/cloud-pi-native/socle/commit/06c5659ffc971545116fad3c227e4f3e2c69d128))
* :zap: ([2a4913f](https://github.com/cloud-pi-native/socle/commit/2a4913f2fb72975ed463f83d20f30b6ffe9836e4))


### Bug Fixes

* :bug: Fix missing serviceAccountName for exporter ([7c53427](https://github.com/cloud-pi-native/socle/commit/7c5342777a4df9cbad36283d44d9823cff1edf1d))
* :bug: Upgrade Argo CD to fix servicemonitor deployment ([75476ee](https://github.com/cloud-pi-native/socle/commit/75476ee8acde2039f99d80e126df85482639a32c))

## [2.3.0](https://github.com/cloud-pi-native/socle/compare/v2.2.0...v2.3.0) (2024-04-12)


### Features

* :sparkles: add velero pre hook db backups ([04773cf](https://github.com/cloud-pi-native/socle/commit/04773cff6a512582f20197bb1479cde2b1a06beb))
* :sparkles: enable daily trivy scan on harbor ([cd77551](https://github.com/cloud-pi-native/socle/commit/cd7755194dc8dadc8e2db42e95a9a159606b1f3a))
* :sparkles: introduce prometheus crd management ([fc225de](https://github.com/cloud-pi-native/socle/commit/fc225deefcbe9e0df361c06abe8dea07f0414d03))


### Bug Fixes

* :bug: fix the ability to customize argo values + security context for AppSet ([4a4e175](https://github.com/cloud-pi-native/socle/commit/4a4e1755c79089d100a6a3381633d0a8afa7a439))
* :bug: in development mode allow 127.0.0.1 ([9476919](https://github.com/cloud-pi-native/socle/commit/94769194ff0b3bc1cf76f12c95d765b3272c39e7))
* add missing ServiceMonitor CRD ([828ae4a](https://github.com/cloud-pi-native/socle/commit/828ae4a1718501e16b7e715144e73eafd6aa91a8))
* regexp without tmp file ([861046e](https://github.com/cloud-pi-native/socle/commit/861046ec9f8bab63fd7fa6abfe2246c4ed96b410))
* remove prometheus CRD task ([f589940](https://github.com/cloud-pi-native/socle/commit/f5899403657a6acad8b17eee15d77f2485790a24))

## [2.2.0](https://github.com/cloud-pi-native/socle/compare/v2.1.1...v2.2.0) (2024-03-25)


### Features

* :sparkles: Enable directAccessGrants for argo-client ([be0843f](https://github.com/cloud-pi-native/socle/commit/be0843f3871a937e45c42c5b5645eead7f86abd0))
* :sparkles: Enable postgres super user (as we might need it) ([08a64ad](https://github.com/cloud-pi-native/socle/commit/08a64ad836d39448c1516a70215dfaa3a434a9e6))
* :sparkles: Enabling brute force detection ([c3d8f50](https://github.com/cloud-pi-native/socle/commit/c3d8f50bc67204ac578a57e9f838e0d2019cfe99))
* :sparkles: Set failureFactor for brute force protection ([dbe7b20](https://github.com/cloud-pi-native/socle/commit/dbe7b2034878ca8e1efdfd7ef1ba767d908b8709))


### Bug Fixes

* :bug: Change rbac policies (wrong syntax + disallow clusters for nada role) ([0ce8193](https://github.com/cloud-pi-native/socle/commit/0ce81930f09dd766c80640af6013e95135287dd5))
* :bug: Fix Argo CD rbac policy ([d9f03f1](https://github.com/cloud-pi-native/socle/commit/d9f03f1d2c84bcddb086a4cb0275ea7f1a386ed1))
* :bug: Fix clusters rbac policy ([ce5ca77](https://github.com/cloud-pi-native/socle/commit/ce5ca7777a418f667c902ccc7746450fa7ac5979))

## [2.1.1](https://github.com/cloud-pi-native/socle/compare/v2.1.0...v2.1.1) (2024-03-20)


### Performance Improvements

* :green_heart: disable KAS as we don't need Gitlab to deploy on kubernetes ([213be12](https://github.com/cloud-pi-native/socle/commit/213be124c59276d1759ec41e62729ac3711d75fa))

## [2.1.0](https://github.com/cloud-pi-native/socle/compare/v2.0.0...v2.1.0) (2024-03-13)


### Features

* :sparkles: Enable postgres user access ([71a2f70](https://github.com/cloud-pi-native/socle/commit/71a2f703ef221d45c976f015950021560d825aba))


### Bug Fixes

* :bug: Fix get version task (validate_certs) ([be646c8](https://github.com/cloud-pi-native/socle/commit/be646c806fe6c7dab11d64f8edcf533d6dcdbad4))

## [2.0.0](https://github.com/cloud-pi-native/socle/compare/v1.3.0...v2.0.0) (2024-03-01)


### ⚠ BREAKING CHANGES

* :sparkles: Kyverno as a Kubed replacement

### Features

* :art: Add Kyverno namespace to dsc + improve uninstall ([410e344](https://github.com/cloud-pi-native/socle/commit/410e344e09f2e8a9d7d295b87a086ec1fc6948e8))
* :art: Add uninstall for Grafana ingress ([eb33f15](https://github.com/cloud-pi-native/socle/commit/eb33f15ee8b709d7d4800ac66a23e3ba7f668deb))
* :art: Improve Kyverno uninstall ([b05d2b9](https://github.com/cloud-pi-native/socle/commit/b05d2b94b2744042a38c3752e3655e45b56cda22))
* :sparkles: Add keycloak binding, dashboards + refactor ([391eeb8](https://github.com/cloud-pi-native/socle/commit/391eeb845eb06b4cc52f6c99d4b2a4de165c3f78))
* :sparkles: Add some dashboards ([c29eeef](https://github.com/cloud-pi-native/socle/commit/c29eeefc75b72a13fcb62757da1077f0cf3c7087))
* :sparkles: Adding Harbor dashboard ([8e94d80](https://github.com/cloud-pi-native/socle/commit/8e94d80816b6453f5daa56cb03975dff511ec903))
* :sparkles: Adding new dashboards ([c78b738](https://github.com/cloud-pi-native/socle/commit/c78b738f7ecc857b1c0442588c1f4497f4534a9c))
* :sparkles: Change dashboards creation process ([6719e82](https://github.com/cloud-pi-native/socle/commit/6719e82fa57e7c7b79af77e79642f11c3dc53ee1))
* :sparkles: Kyverno as a Kubed replacement ([124e24e](https://github.com/cloud-pi-native/socle/commit/124e24e374e9074b4633a5a94432c586f0e33186))


### Bug Fixes

* :art: Fix some parameters for updated Argo CD ([ac40895](https://github.com/cloud-pi-native/socle/commit/ac40895c89bec6137ffc4031e7345720957447c7))
* :art: Remove useless force ([2d7fd26](https://github.com/cloud-pi-native/socle/commit/2d7fd26f216837bc0cc39ea6c09e39ec857bc5f0))
* :bug: Dashboards settings ([cd4aa01](https://github.com/cloud-pi-native/socle/commit/cd4aa019a241d4179bccf3047e515e7eaca4930f))
* :bug: Fix (typo) ([9de47fa](https://github.com/cloud-pi-native/socle/commit/9de47fa5ae4ae853d7dc7e812d49d20106498857))
* :bug: Fix get-credentials (grafana part) ([2ff5a4b](https://github.com/cloud-pi-native/socle/commit/2ff5a4b8c99339d0f1891175a5b1141475b13802))
* :bug: Fix get-credentials for grafana part ([e154dae](https://github.com/cloud-pi-native/socle/commit/e154dae5673b4a70ca70cdc3ba5bfc03afe31cdc))
* :bug: Refactor and fix GitLab metrics ([e09a138](https://github.com/cloud-pi-native/socle/commit/e09a138987cf091a6868dff9f86621b7300226a8))
* :bug: Refactor and fix GitLab metrics ([fbab543](https://github.com/cloud-pi-native/socle/commit/fbab54352d5a65ba361de5369995c628a8ef607e))

## [1.3.0](https://github.com/cloud-pi-native/socle/compare/v1.2.0...v1.3.0) (2024-01-31)


### Features

* :bookmark: Update Console version ([7a07b69](https://github.com/cloud-pi-native/socle/commit/7a07b69803d0913fea842689c77e4fa9a7f1979d))
* :lock: force images pull on gitlab runner to prevent cache abuse ([bbe1480](https://github.com/cloud-pi-native/socle/commit/bbe14807f8434c5cd11600ea1603a01e5029ec4b))
* :lock: force images pull on gitlab runner to prevent cache abuse ([62c701c](https://github.com/cloud-pi-native/socle/commit/62c701c206bbce54dae091a04631e38770037348))
* :sparkles: ([9487622](https://github.com/cloud-pi-native/socle/commit/94876223048655cf4420842a1fc2db8f3714c6c7))
* :sparkles: Activate keycloak basic metrics ([e7630fd](https://github.com/cloud-pi-native/socle/commit/e7630fd158fb4e12e9f8f98bc4724cef91645cb2))
* :sparkles: Activate metrics when dsc.global.metric.enabled ([49e91f8](https://github.com/cloud-pi-native/socle/commit/49e91f82a1447e1b38e8f633bab669f8cda8f7a1))
* :sparkles: Activate monitoring  for additionnal resources + refactor ([9c9f979](https://github.com/cloud-pi-native/socle/commit/9c9f979b05e23a0130371cecc02d216570664de5))
* :sparkles: Activate monitoring + small refactor ([255bb56](https://github.com/cloud-pi-native/socle/commit/255bb5657ad3dded213e8aa055c42f5b03b65f22))
* :sparkles: Activate Nexus metrics scraping ([0e53610](https://github.com/cloud-pi-native/socle/commit/0e53610ce121caa244e868154a67a5f8db3eaa28))
* :sparkles: Activate Vault metrics ([63ade45](https://github.com/cloud-pi-native/socle/commit/63ade457c10c5553df35ed08c097d87d01c7c5fb))
* :sparkles: Add checks + uninstall feature ([9d8c218](https://github.com/cloud-pi-native/socle/commit/9d8c218014c8fc97218ca1e4830313d464cf112d))
* :sparkles: Add directAccessGrantsEnabled to console-frontend client ([cc85b8b](https://github.com/cloud-pi-native/socle/commit/cc85b8bf6ddb5aaa0c79e0322bbbf6554a4abfc2))
* :sparkles: Add global metrics parameter ([7e0a919](https://github.com/cloud-pi-native/socle/commit/7e0a91912fe6f44e5ed5aa23f61c80fa0f191896))
* :sparkles: Add Grafana credentials retrieval and default datasource ([7fd54be](https://github.com/cloud-pi-native/socle/commit/7fd54beefc0cf0c12de9e0bd47d71e80935581bf))
* :sparkles: Add never tag for grafana + some SonarQube credentials ([26827dc](https://github.com/cloud-pi-native/socle/commit/26827dc851366d1bf6078ba418ec47a1446b0d05))
* :sparkles: Added the never tag so the role in only played on demand. ([738eff0](https://github.com/cloud-pi-native/socle/commit/738eff08be0250905488df622d958dedbfdb3e5a))
* :sparkles: Check Grafana instance before installing datasource ([a8da5e6](https://github.com/cloud-pi-native/socle/commit/a8da5e6a30c33e5ac48bf1c4266166681cf3f5f3))
* :sparkles: Conditionnal metrics enablement ([46f27c6](https://github.com/cloud-pi-native/socle/commit/46f27c6784b63f6f5973f7e65a66d466c62ab2c6))
* :sparkles: Enable GitLab Runner metrics, Service and ServiceMonitor ([2706849](https://github.com/cloud-pi-native/socle/commit/2706849496eb73474f6c06444dc9927853d7bf7b))
* :sparkles: Install Grafana instance + enable Keycloak metrics ([9ac6ff8](https://github.com/cloud-pi-native/socle/commit/9ac6ff8e197f652de8b1731be6611066cb711f82))
* :sparkles: Manage sealed Vault and configmap changes ([3d2033b](https://github.com/cloud-pi-native/socle/commit/3d2033bd3cc2a416f021177f97f0936b66640834))
* :sparkles: Metrics activated if enabled in dsc ([987f110](https://github.com/cloud-pi-native/socle/commit/987f110410b42a3e2265aee77e8329bfe726b20d))
* :sparkles: Metrics authentication enabled + patch ServiceMonitor ([8195910](https://github.com/cloud-pi-native/socle/commit/8195910dd94a52da1e918067935ee90b09a3b43b))
* :sparkles: Uninstall Grafana instance and/or its defaults datasource ([835a74b](https://github.com/cloud-pi-native/socle/commit/835a74b7ee2781a67b9801a4a76af57c5fb8a917))
* :zap: Update console version ([bac4144](https://github.com/cloud-pi-native/socle/commit/bac4144296bb3ea6b4f1c547f175ce9bf1ae49ae))
* :zap: Update GitLab chart version ([f5bc072](https://github.com/cloud-pi-native/socle/commit/f5bc0721ba8821a781a39452240167060bcf5af7))
* :zap: Update GitLab chart version ([f640320](https://github.com/cloud-pi-native/socle/commit/f640320154bfe47ceebfe49a2a53bc4863af658f))
* :zap: update keycloak replication to 3 containers ([7cca65f](https://github.com/cloud-pi-native/socle/commit/7cca65f7332577b746f3c2d499701823f4a6f0cd))
* :zap: update keycloak replication to 3 containers ([7e6ba96](https://github.com/cloud-pi-native/socle/commit/7e6ba96a1f7f30118979f1517bc30eb5ab2f9b65))


### Bug Fixes

* :ambulance: Move harbor values file ([fff3276](https://github.com/cloud-pi-native/socle/commit/fff32766d37caa71c7036ae88b29791038ed4d29))
* :bug: bad tls runner toml ([db5cea5](https://github.com/cloud-pi-native/socle/commit/db5cea550deadf27d2133d3aa2934bad2f2d6ac4))
* :bug: bad tls runner toml ([aba354c](https://github.com/cloud-pi-native/socle/commit/aba354c20bb5aaef75cf22101d56fa1bd1ef76b7))
* :bug: CRD and some values ([84fdcfd](https://github.com/cloud-pi-native/socle/commit/84fdcfd73aefa9d02e6b81bb043a7b117fa3ae4e))
* :bug: CRD and some values ([c4f9666](https://github.com/cloud-pi-native/socle/commit/c4f9666fed75944ecf40f4041d2b5e823029cd5b))
* :bug: Fix missing cert parth + condition dsc.exposedCA.type ([a25713e](https://github.com/cloud-pi-native/socle/commit/a25713eec6793ee1d75791f44820beee568942ea))
* :bug: Fix missing gitlabRunner as a dsc crd requirement ([672c96d](https://github.com/cloud-pi-native/socle/commit/672c96dcea0476b5c2665d8650c914c921b45581))
* :bug: Fix releases file ([5885825](https://github.com/cloud-pi-native/socle/commit/58858257d79f3fbdd6ebbbfb443326018c0faee6))
* :bug: Fix releases file ([6d0cd75](https://github.com/cloud-pi-native/socle/commit/6d0cd75cef9467b2959e734a4269a89889131cea))
* :bug: fix sonarqube deployment ([01c2442](https://github.com/cloud-pi-native/socle/commit/01c2442eeadfde45d43bcfced065aebbc5a41ad0))
* :bug: fix sonarqube deployment ([a753094](https://github.com/cloud-pi-native/socle/commit/a7530947cc0a86872202005845a66e4f39cbb862))
* :bug: Indentations ([b353fab](https://github.com/cloud-pi-native/socle/commit/b353fab0d7ea7c4d711c7df18b3759e4c5a93ffd))
* :bug: Prevent failure on PodMonitor creation ([f1ce65d](https://github.com/cloud-pi-native/socle/commit/f1ce65d770281df5f8bffaabec18a3fedd5cf9e6))
* :bug: We should allow downgrading too ([067e1e9](https://github.com/cloud-pi-native/socle/commit/067e1e9d03632da5cc7aa1e48447f2676ee08eee))
* :fire: We do not enable prometheus rules from helm chart ([40097c9](https://github.com/cloud-pi-native/socle/commit/40097c9c2b92c35b9e93365bf3eb657dc1bc97d1))


### Performance Improvements

* :zap: enable argocd replication ([a037b80](https://github.com/cloud-pi-native/socle/commit/a037b8008f9c5815e28ee10da93f9fac7a3a7603))
* :zap: enable argocd replication ([a09440c](https://github.com/cloud-pi-native/socle/commit/a09440c36f06b9e83ea0db9f2e79150a19688ca7))
* :zap: enable harbor replication ([558f2c2](https://github.com/cloud-pi-native/socle/commit/558f2c29670b7546ac7c4254f73972abe7b290dc))
* :zap: enable harbor replication ([954920c](https://github.com/cloud-pi-native/socle/commit/954920c77053d6f8a6798eb5c2a23c7795a9aad5))

## [1.2.0](https://github.com/cloud-pi-native/socle/compare/v1.1.1...v1.2.0) (2023-12-13)


### Features

* :sparkles: We don't install GitLab Operator when it's already here. ([a3298e4](https://github.com/cloud-pi-native/socle/commit/a3298e4f4acfa235e35c003f14603a479c67097b))
* :zap: Update console version ([92ee57f](https://github.com/cloud-pi-native/socle/commit/92ee57fa50c59fdfe5ec5f5a787f7e67bde10d84))


### Bug Fixes

* :ambulance: Fix CNPG Clusters instances number / Remove unnecessary PG image setting ([5877d4f](https://github.com/cloud-pi-native/socle/commit/5877d4f964560467366e1137088cdcefba02ef45))
* :bug: ([1561d78](https://github.com/cloud-pi-native/socle/commit/1561d78068db4001d83177867a7fc51e24616a1b))
* :bug: Fix dual installation (GitLab part) ([07ce30c](https://github.com/cloud-pi-native/socle/commit/07ce30c15e97e597f85c4e44a7bd71e9b9f86868))
* :bug: Fix Gitlab Operator uninstall and ns retrieval + GitLab values settings ([ada1f9e](https://github.com/cloud-pi-native/socle/commit/ada1f9e5ea1c0fbaf6c9b75b0c73e5270146ff8a))
* :bug: Fix missing cert parth + condition dsc.exposedCA.type ([8a7ddc0](https://github.com/cloud-pi-native/socle/commit/8a7ddc0a9df9ee13c6c124733101ebbd496f26dc))
* :bug: We want to use installed GitLab Operator namespace ([4049368](https://github.com/cloud-pi-native/socle/commit/404936899f3203ebfd7fc6fa3e2ef28cf7efc30b))

## [1.1.1](https://github.com/cloud-pi-native/socle/compare/v1.1.0...v1.1.1) (2023-11-23)


### Bug Fixes

* :bookmark: fix console release version number ([e0f5540](https://github.com/cloud-pi-native/socle/commit/e0f5540733a1c4cd3a7f881b7f374a3123c04b92))

## [1.1.0](https://github.com/cloud-pi-native/socle/compare/v1.0.1...v1.1.0) (2023-11-22)


### Features

* :sparkles: Nous évitons d'installer cert-manager si déjà présent. ([1b2bea2](https://github.com/cloud-pi-native/socle/commit/1b2bea2d88f68d104e10e899838fa3f773dd72f0))
* :sparkles: Nous évitons d'installer kubed si déjà présent. ([eb3fe80](https://github.com/cloud-pi-native/socle/commit/eb3fe800c745861972df6850fc9a7c88ed231ebb))
* :wrench: ability to inject additional gitlab vars ([0989614](https://github.com/cloud-pi-native/socle/commit/09896140b1a88c8bb8cfb2b9158d1650fdfedb5e))


### Bug Fixes

* :adhesive_bandage: Ajout du user dso admin dans les bons groupes ([14f9ee4](https://github.com/cloud-pi-native/socle/commit/14f9ee405abd921d8467c80588496a7959f705c5))
* :ambulance: Correctif cert-manager sur récupération des CRDS ([c77e78b](https://github.com/cloud-pi-native/socle/commit/c77e78bc57aa31d791e5042060b4d0ef7335cd6b))
* :ambulance: correctif du role nexus ([6763075](https://github.com/cloud-pi-native/socle/commit/67630759cd1e46f1c245f8b5784d5ed243c8e767))
* :bug: Correctif désinstallation GitLab ([d233e61](https://github.com/cloud-pi-native/socle/commit/d233e6179177ad3c415a136240dba57579eed9d2))
* :bug: correctif désinstallation Nexus ([ae997e3](https://github.com/cloud-pi-native/socle/commit/ae997e37973aabb55b35647af98b6293d7ba39f4))
* :bug: Correctif double quotes pour linter. ([5a62480](https://github.com/cloud-pi-native/socle/commit/5a62480f60819a5090373122230adfcbb491fcb8))
* :bug: Correctif fact npm_file ([bfa0deb](https://github.com/cloud-pi-native/socle/commit/bfa0debb7f89e4d492aaf48d5224d1f6476c1f10))
* :bug: Correctif indentations dans templates jinja + task token GitLab ([117c33f](https://github.com/cloud-pi-native/socle/commit/117c33f0a79a5ffe8df39a934e66c1c99fcfa7e4))
* :bug: Correctif playbook de désinstallation. ([0554fe7](https://github.com/cloud-pi-native/socle/commit/0554fe741a24949cc6de199d49b97e0a2139f9e4))
* :bug: fix cert-manager crds installation ([4378ee3](https://github.com/cloud-pi-native/socle/commit/4378ee389a5c283ad549b13381d4f2182ea1af18))
* :bug: fix extraCIVars in dsc ([953eb9f](https://github.com/cloud-pi-native/socle/commit/953eb9fb0a0b3eede7bec5306c0f5918639f774a))
* :fire: suppression variable anon_enabled qui n'est plus utilisée ([b5dae7a](https://github.com/cloud-pi-native/socle/commit/b5dae7a773b805e4b5770ed3fc8879f3cb3e216e))
* :sparkles: add community branch plugin ([3dcd5e1](https://github.com/cloud-pi-native/socle/commit/3dcd5e1e0d31862e9f14e4c811dc00a1837222bc))


### Performance Improvements

* :recycle: refactor helm values computation ([874b21c](https://github.com/cloud-pi-native/socle/commit/874b21c177fadafcc160cc20521715d06f70eab5))

## [1.0.1](https://github.com/cloud-pi-native/socle/compare/v1.0.0...v1.0.1) (2023-11-04)


### Bug Fixes

* :arrow_up: upgrade harbor ([cc42d17](https://github.com/cloud-pi-native/socle/commit/cc42d17bc80a23957cbe49b93f7328ac0be7d3c3))

## 1.0.0 (2023-11-03)


### Features

* :alien: adapt for console V3 deployment ([edb22d7](https://github.com/cloud-pi-native/socle/commit/edb22d7fb63439b88d25a4a5844b72af8181b516))
* :art: Get credentials + README ([729d1b7](https://github.com/cloud-pi-native/socle/commit/729d1b79b4a1692a040509c8d85667a334fed06b))
* :construction: FEAT: Adaptation partie Keycloak + get-credentials ([2662d12](https://github.com/cloud-pi-native/socle/commit/2662d123bb473ed3d84966d5a4d0a3adf729e40f))
* :construction: FEAT: implementing DsoSocleConfig CRD ([083e6e3](https://github.com/cloud-pi-native/socle/commit/083e6e3a53ba7c3c3a9d1e6ffe726d933595f1ac))
* :construction: variabilze gitlab installation ([96b746e](https://github.com/cloud-pi-native/socle/commit/96b746ef674526eb51b1ea798e780d73ed738092))
* :lock: add keycloak password policy ([e92669d](https://github.com/cloud-pi-native/socle/commit/e92669d4662d1c52db697393a13133d29b8a1573))
* :sparkles: Admin tools ([edcdcfd](https://github.com/cloud-pi-native/socle/commit/edcdcfd21e6a5df40aae4d2a7186ab4d786ed96a))
* :sparkles: ajout de paramètre dsc pour fixer la version PostgreSQL de Keycloak + README ([21b6c05](https://github.com/cloud-pi-native/socle/commit/21b6c055ca6eb758a719678940351892e79363f0))
* :sparkles: ajout du playbook install-requirements et adaptation du README ([e64d3ed](https://github.com/cloud-pi-native/socle/commit/e64d3ed9500af5f38b7765f2d61b80f2326ec08b))
* :sparkles: arbitrary values can be passed to helm harbor ([82ba737](https://github.com/cloud-pi-native/socle/commit/82ba737bcf4c2a04c00f29a65d3cb6510282f63d))
* :sparkles: arbitrary values can be passed to helm vault ([3102895](https://github.com/cloud-pi-native/socle/commit/3102895e88ef9daa418c392548ef2be23da0c6fd))
* :sparkles: configure ingress with tls secret ([30d199a](https://github.com/cloud-pi-native/socle/commit/30d199aeff0afdf8633652293cddd21d02745e2c))
* :sparkles: control ingressClassName with dsc ([51b2dc6](https://github.com/cloud-pi-native/socle/commit/51b2dc6e040232384b2799916d9723970fbdf74e))
* :sparkles: évolution de l'installation des opérateurs : remplacés par helm ([c143697](https://github.com/cloud-pi-native/socle/commit/c143697c4e52b9aafb99a157d08e28472c4d9305))
* :sparkles: FEAT : freeze version Argo CD + update README ([380c89d](https://github.com/cloud-pi-native/socle/commit/380c89d5926c49562a8d5e7e35843cfe6b100282))
* :sparkles: FEAT : freeze version GitLab + update README + correctifs validate_cert ([69fe0b4](https://github.com/cloud-pi-native/socle/commit/69fe0b468fd4b2106b6691ff2c7bc429ec8eb4b1))
* :sparkles: FEAT : freeze version Harbor + update README ([5588035](https://github.com/cloud-pi-native/socle/commit/5588035f48166e091054822fecb0a21a9a50554e))
* :sparkles: FEAT : freeze version Kubed + update README ([ace3f1b](https://github.com/cloud-pi-native/socle/commit/ace3f1bbb440a16a7fc7b0ac47573b64f3710823))
* :sparkles: FEAT : freeze version Nexus + update README ([fa84da8](https://github.com/cloud-pi-native/socle/commit/fa84da84017c4dc9772cc2d805ad5b2e11e8332e))
* :sparkles: FEAT : freeze version SonarQube + update README ([220752e](https://github.com/cloud-pi-native/socle/commit/220752ebd7023a5556ca051b9915c4f82f64a5d9))
* :sparkles: FEAT : freeze version SOPS + update README ([63ba6f3](https://github.com/cloud-pi-native/socle/commit/63ba6f3ee11d87cc05ff1777b11cd3c29b7b7509))
* :sparkles: FEAT : freeze version Vault + update README ([88d27d3](https://github.com/cloud-pi-native/socle/commit/88d27d384b2bc672abe5961b510868cc20a23786))
* :sparkles: FEAT: Adaptation playbook uninstall + refactorisation tâche de debug ([452db9a](https://github.com/cloud-pi-native/socle/commit/452db9a05140cdbcad9f2c5417f51dc401c810b7))
* :sparkles: FEAT: Add argocd values to dso-socle CRD + update arocd role ([d659ede](https://github.com/cloud-pi-native/socle/commit/d659ede1632655df3fd8515092059eb516803e9c))
* :sparkles: FEAT: Ajout check d'initialisation cert-manager ([7385da9](https://github.com/cloud-pi-native/socle/commit/7385da9d83d3135f3acf7483b48f378984bb39f8))
* :sparkles: FEAT: Ajout checks et wait conditions Keycloak + update README ([e9748c9](https://github.com/cloud-pi-native/socle/commit/e9748c9ae635e3224df9d158fe19fe37b6d6fb40))
* :sparkles: FEAT: Ajout proxy env vars au deploiement Nexus ([bd93396](https://github.com/cloud-pi-native/socle/commit/bd93396fa495efd61049bc22aa448cb565a41d0f))
* :sparkles: FEAT: Ajout proxy env vars au déploiement SOPS + refactor du rôle ([a771149](https://github.com/cloud-pi-native/socle/commit/a771149556a7ee789e0b12ed20cd41f4ab9b5ae1))
* :sparkles: FEAT: Ajouts de wait conditions pour Vault ([e143236](https://github.com/cloud-pi-native/socle/commit/e1432368b01a64dfcc0c4fbf2337439305fb8757))
* :sparkles: FEAT: Ajouts proxy env vars aux déploiement SonarQube ([484d654](https://github.com/cloud-pi-native/socle/commit/484d6545ad8dfd13d6728677fc9500bf88282e08))
* :sparkles: FEAT: Ajustement wait conditions SonarQube ([3af6c82](https://github.com/cloud-pi-native/socle/commit/3af6c825a2b47a3c7a19ec636e4f215e539bc167))
* :sparkles: FEAT: améliorations Gitlab et Harbor + évolution CRD et cert-manager pour ACME ([55061ee](https://github.com/cloud-pi-native/socle/commit/55061eeade4068e87922e0cb8a1da1a4dcd612ef))
* :sparkles: FEAT: finalisation utilisation resource dsc conf-dso ([19caa01](https://github.com/cloud-pi-native/socle/commit/19caa01b31571621a7edc221557509deeac6bdfc))
* :sparkles: FEAT: Pull policy des images d'install ArgoCD et  Harbor + correctifs README ([c4cd503](https://github.com/cloud-pi-native/socle/commit/c4cd5031a6799301c0c5017878448d0cec6b1ea7))
* :sparkles: FEAT: Réécriture uninstall.yaml + doc du sujet dans README + fix mineur get-credential ([674eea8](https://github.com/cloud-pi-native/socle/commit/674eea8754ef128967174e0fcfd2d09cd3f29956))
* :sparkles: FEAT: tâche de désinstallation de cert-manager + update README ([1ee479e](https://github.com/cloud-pi-native/socle/commit/1ee479e536e775c50ae35f7fbd25aba247669d0f))
* :sparkles: fetch custom CA from configmap ([df6b596](https://github.com/cloud-pi-native/socle/commit/df6b5968c156bb5028875ece2e83c47dc2f43bee))
* :sparkles: finalisation adaptation de l'installation keycloak via helm ([3f95cc9](https://github.com/cloud-pi-native/socle/commit/3f95cc9414def4b9006893c73e4db7ed7879aeba))
* :sparkles: Initialisation du role sops ([5ed9ac8](https://github.com/cloud-pi-native/socle/commit/5ed9ac856e4e429a5de83f3b8dc714205513c0dc))
* :sparkles: inject ca bundle in ci variable ([ac11110](https://github.com/cloud-pi-native/socle/commit/ac111107cde85e7fbcd68cf66aec9d7f74f8102b))
* :sparkles: installation via helm chart officiel ([a5515f2](https://github.com/cloud-pi-native/socle/commit/a5515f20e2f29dcce2f7ad50004d2e6867a64168))
* :sparkles: MAJ du README et adaptations role keycloak ([952b453](https://github.com/cloud-pi-native/socle/commit/952b453dc18876abd493c8fdad19f67c77bc8d98))
* :sparkles: separate exposed_ca from additionals_ca ([a4ab9d3](https://github.com/cloud-pi-native/socle/commit/a4ab9d3a54250479fdeeb63a988940e46eb2a64c))
* :sparkles: sonarqube use keycloak ([a6007e9](https://github.com/cloud-pi-native/socle/commit/a6007e9fabc90ccd18d71361383773f06b300e14))
* :sparkles: Tools (get-credentials : new tools added) ([9485951](https://github.com/cloud-pi-native/socle/commit/9485951dd730a24de9047e2d8e79d7a519c307d5))
* :sparkles: Tools (get-credentials) : adding DSO tools ([1daf512](https://github.com/cloud-pi-native/socle/commit/1daf51264f34551790fd688ad7d57f42bba11070))
* :sparkles: uninstall playbook, not perfect yet ([9020ba5](https://github.com/cloud-pi-native/socle/commit/9020ba5606ee63a8bf2340583c304c1b8efb04dc))
* :sparkles: user can override gitlab helm values ([f578668](https://github.com/cloud-pi-native/socle/commit/f578668feb4b4f1f1750b47e018b28ae596ba3e8))
* :sparkles: variabilize argo installation ([2e14309](https://github.com/cloud-pi-native/socle/commit/2e14309317e3a82f9e7021ce9eca8fb4626f90a8))
* :sparkles: variabilize harbor installation, use cluster issuer ([18c45d4](https://github.com/cloud-pi-native/socle/commit/18c45d4759f8d64ee06438743329b0a49af16e4e))
* :sparkles: variabilize keycloak installation ([017c59b](https://github.com/cloud-pi-native/socle/commit/017c59b13fa8f58c09c11d167fb19ee943a483da))
* :sparkles: variabilize nexus installation ([eda0c47](https://github.com/cloud-pi-native/socle/commit/eda0c478e04ba112cac7ec5333caa3c9d8ebbc89))
* :sparkles: variabilize nexus pvc size and management ([54121ae](https://github.com/cloud-pi-native/socle/commit/54121aeca7498fc8938e3415f4eef582a7d2e7bc))
* :sparkles: variabilize runner installation ([4bc5e5a](https://github.com/cloud-pi-native/socle/commit/4bc5e5a8e8bfab02f7d67621eaab1124b54aaabf))
* :sparkles: variabilize sonar installation ([a15556b](https://github.com/cloud-pi-native/socle/commit/a15556b6c8e8e3044745b64b2cfa1375d76c5d47))
* :sparkles: variabilize vault installation ([8feda5d](https://github.com/cloud-pi-native/socle/commit/8feda5dc892a428f1f3040390fb3658ed842ca1d))
* :synchronize a catalog from github repo ([59b504a](https://github.com/cloud-pi-native/socle/commit/59b504a0e45fbd003414f022f5f29bdfe96d1e1f))
* :tada: Init project ([4b493cc](https://github.com/cloud-pi-native/socle/commit/4b493cc28f96eb28b9b59f4ac0d4490846f57b6a))
* :wrench: Use configmap to store socle config ([87c2d81](https://github.com/cloud-pi-native/socle/commit/87c2d814120e304b2d689e97970c15dfdde10a3f))
* :zap: Augmentation nbre de retries ([f7f4a11](https://github.com/cloud-pi-native/socle/commit/f7f4a115e6f7a001a97b5b5a5ef8ee28d88589c0))
* :zap: Display tags list + tags optimisation ([54d9112](https://github.com/cloud-pi-native/socle/commit/54d9112e25242d9b27f2d9d6cdbe7b687da16439))
* parallel deployment (+ adaptation README, uninstall et get-credentials) ([0e78b62](https://github.com/cloud-pi-native/socle/commit/0e78b627702ad66a4470df2a57a8ab608a3f8bcc))


### Bug Fixes

* fix:  ([166c076](https://github.com/cloud-pi-native/socle/commit/166c07628581de4c895873168cab870612fc299b))
* fix:  ([aec0457](https://github.com/cloud-pi-native/socle/commit/aec04579294b2a50cd9f0a7875cac55ea1525fb7))
* :adhesive_bandage: FIX: Tasks de suppression du vars.yaml obsolètes + correctif README ([7658878](https://github.com/cloud-pi-native/socle/commit/76588788e8521b3a9cb07872c22869dcda1e4670))
* :alien: changement de méthode d'enregistrement des runners ([7a1488d](https://github.com/cloud-pi-native/socle/commit/7a1488d1bd270551d8ef7b491808b20da91fcb34))
* :alien: gitlab token needs expiration date ([b445353](https://github.com/cloud-pi-native/socle/commit/b4453532ec21113f1c92340cf6ac2bc178b69abe))
* :alien: set outbound whitelist for gitlab ([0f7cffe](https://github.com/cloud-pi-native/socle/commit/0f7cffe1a11661a0bf3988e8a32d0d55d2b3e88c))
* :ambulance: hardcode chart version, fix helm values ([32cb8ba](https://github.com/cloud-pi-native/socle/commit/32cb8ba633c671b0ef15059b94edbd3bd0e867b4))
* :ambulance: HOTFIX: Oubli du tag always sur task de check custom config ([76a8aad](https://github.com/cloud-pi-native/socle/commit/76a8aadc696a44cb13838ebd68cb17242b333bb1))
* :ambulance: on a fait n'imp ([34bda7b](https://github.com/cloud-pi-native/socle/commit/34bda7b662b3d6c1005dc86141c307fa17bc0d71))
* :ambulance: tls broken on gitlab ([e0ecd39](https://github.com/cloud-pi-native/socle/commit/e0ecd39550d726b453bedd72c1d860b59d229179))
* :art: can provide harbor pvc size ([b445353](https://github.com/cloud-pi-native/socle/commit/b4453532ec21113f1c92340cf6ac2bc178b69abe))
* :art: finish variabilize argo ([b445353](https://github.com/cloud-pi-native/socle/commit/b4453532ec21113f1c92340cf6ac2bc178b69abe))
* :art: ingresses share the same cluster issuer ([d3d0658](https://github.com/cloud-pi-native/socle/commit/d3d065849e6648186b31cf8dd413073aead7b7f7))
* :art: réécriture du playbook pour utilisation de Homebrew + adaptation README ([6ce409b](https://github.com/cloud-pi-native/socle/commit/6ce409b3d3c71080f48d8202bf521631b6172c25))
* :art: sort socle-config.yaml ([5f4ea43](https://github.com/cloud-pi-native/socle/commit/5f4ea4357aa7459ce0e8feecb8296827dd966cf6))
* :art: support helm values for console ([7b72c48](https://github.com/cloud-pi-native/socle/commit/7b72c48ce6dca623dcbd6111c60d0ce19c5b8cd1))
* :art: variabilize postgres clusters pvc size ([10db02d](https://github.com/cloud-pi-native/socle/commit/10db02db63d3bacaa76083c902df75e01d727846))
* :bookmark: FIX : version Harbor par défaut dans CRD ([6e10c3c](https://github.com/cloud-pi-native/socle/commit/6e10c3c8e1a3d11182ca195d28bdc84080403176))
* :bug: adaptation de déclaration du fact gitlab_token ([747aa10](https://github.com/cloud-pi-native/socle/commit/747aa1074f3d20dc65fd545487e0387a62ef4231))
* :bug: Ajout console.dso.local au client console-frontend ([3b2dc9d](https://github.com/cloud-pi-native/socle/commit/3b2dc9df064f1a9f1826981153e35a627d7586eb))
* :bug: ajout de la variable environment dans la CRD et utilisation côté keycloak ([6d700ba](https://github.com/cloud-pi-native/socle/commit/6d700ba274082f05c28a18c2648fd14cb6a8713b))
* :bug: Ajout tag always dans task cert manager. ([9c98dad](https://github.com/cloud-pi-native/socle/commit/9c98dad14d21eb4ddeeaa3b642e096523422c7c3))
* :bug: bad harbor version ([721e28c](https://github.com/cloud-pi-native/socle/commit/721e28cef300996d22912d08a48a9db56f17791d))
* :bug: ci insecure args ([a882c95](https://github.com/cloud-pi-native/socle/commit/a882c9532e0a6749fff17ac05b2803661af2da98))
* :bug: correctif absence endif sur dernier if ([d82d873](https://github.com/cloud-pi-native/socle/commit/d82d873d8a1ab4503c8af198eb990a5e82041726))
* :bug: correctif certsSecretName ([666bf4f](https://github.com/cloud-pi-native/socle/commit/666bf4f512f7cc2eac86f7b09acdc182a70d5b3d))
* :bug: correctif désinstallation Keycloak + ajout désinstallation CNPG + README ([5bde389](https://github.com/cloud-pi-native/socle/commit/5bde3896052f890ba0b2498846f5d48c2e30261c))
* :bug: correctif indentation syncPolicy ([d7e4e2f](https://github.com/cloud-pi-native/socle/commit/d7e4e2f1f07f6540f08e1db0e359003a8ffca0cb))
* :bug: correctif partie cert-manager ([de415ae](https://github.com/cloud-pi-native/socle/commit/de415aeaea00ee99301d599fefd015cb6f095674))
* :bug: correctif task de création du token GitLab ([8fc0d5a](https://github.com/cloud-pi-native/socle/commit/8fc0d5a2121238934a051a522696e027d86d62e2))
* :bug: Correctif task récup admin ([25722a9](https://github.com/cloud-pi-native/socle/commit/25722a9b04eed0501a1736023360084323f6cf46))
* :bug: Correctif utilisation http si environement de dev ([e1df3fc](https://github.com/cloud-pi-native/socle/commit/e1df3fc960588168d49dc1896f1e93f85deeecc9))
* :bug: correctifs pour outil get-credentials et installation keycloak + console ([ca934dd](https://github.com/cloud-pi-native/socle/commit/ca934dd3ac4cfadc9f482fde80682c1b5cf757cc))
* :bug: correction erreur permission denied sur /.gitlabconfig ([c3d1c23](https://github.com/cloud-pi-native/socle/commit/c3d1c2352e8c45161fff11896eafba1cb35ec63c))
* :bug: Correction task "Deploy helm" ([73f331d](https://github.com/cloud-pi-native/socle/commit/73f331d11a16861932ff181f018e116faeae1d8a))
* :bug: Correction task "patch openshift config trustedCA" ([25c5922](https://github.com/cloud-pi-native/socle/commit/25c5922846d7a49bbf1fba41824bd473ce9526c1))
* :bug: Corrections indentation et variable dans keycloak-frontend ([a8e6661](https://github.com/cloud-pi-native/socle/commit/a8e6661d138fc15d4b99ad55709d50a8c29aabdc))
* :bug: couldn't remove proxy vars gitlab ci ([b445353](https://github.com/cloud-pi-native/socle/commit/b4453532ec21113f1c92340cf6ac2bc178b69abe))
* :bug: enable admin group on harbor oidc ([8a4dc61](https://github.com/cloud-pi-native/socle/commit/8a4dc61af169816b6391e89268f0aa0d254f8d6f))
* :bug: fix bad ca secret name for runner ([d82202c](https://github.com/cloud-pi-native/socle/commit/d82202c94cfe87acae0a4a6fdfa3d857b7632108))
* :bug: fix CATALOG_PATH, minor settings, chore ([c97cb3a](https://github.com/cloud-pi-native/socle/commit/c97cb3a4fd4cf7d4ffc5cc795d652d5268708558))
* :bug: fix import ca from secret ([b445353](https://github.com/cloud-pi-native/socle/commit/b4453532ec21113f1c92340cf6ac2bc178b69abe))
* :bug: Fix ingresses + comment ([d2a5f8a](https://github.com/cloud-pi-native/socle/commit/d2a5f8a4af2dc430bd0821eeb82c1907e7b12757))
* :bug: fix proxy vars for harbor ([b445353](https://github.com/cloud-pi-native/socle/commit/b4453532ec21113f1c92340cf6ac2bc178b69abe))
* :bug: fix visibility, add CI var CATALOG_PATH ([27c0a67](https://github.com/cloud-pi-native/socle/commit/27c0a673d0a9c64ec293a590855ea5a031121811))
* :bug: FIX: Activation proxy pour Harbor si besoin ([83dda29](https://github.com/cloud-pi-native/socle/commit/83dda29cd86bd063e05aae8f55205d43abcda514))
* :bug: FIX: Ajout paramètre GitLab nécessaire pour gitlab catalog ([d18b525](https://github.com/cloud-pi-native/socle/commit/d18b525c6baf65fb5442dda109444efce84c4348))
* :bug: FIX: Correctif déploiement app console ([9fd35b5](https://github.com/cloud-pi-native/socle/commit/9fd35b5b3733ad1a3facd0e03373ab5e68f019ff))
* :bug: FIX: Correctif tasks sonarqube et vault ([66d0022](https://github.com/cloud-pi-native/socle/commit/66d0022028e011984d60d1da2a3f8116dc40e985))
* :bug: FIX: correctif validate_certs sur Keycloak client scope ([201dc46](https://github.com/cloud-pi-native/socle/commit/201dc46d50a4d29641669bf49813584387a3f345))
* :bug: FIX: tâche de vérification + CatalogSource gitlab-runner ([964e13e](https://github.com/cloud-pi-native/socle/commit/964e13efb7e7bcb952db61480428e54c9a4d8aed))
* :bug: hardcode vault images ([20ca5a0](https://github.com/cloud-pi-native/socle/commit/20ca5a03b147d442a10cfc13ceda7264a6acbb1b))
* :bug: keycloak tlsSecret support ([b445353](https://github.com/cloud-pi-native/socle/commit/b4453532ec21113f1c92340cf6ac2bc178b69abe))
* :bug: lot of things ([eab1629](https://github.com/cloud-pi-native/socle/commit/eab162917df48e17a959396323d645ed1a312fa0))
* :bug: maven_config_file should not be configured in CI ([b445353](https://github.com/cloud-pi-native/socle/commit/b4453532ec21113f1c92340cf6ac2bc178b69abe))
* :bug: minor fix ([209e8c4](https://github.com/cloud-pi-native/socle/commit/209e8c4dd2429fe56f685b954ce2ca4b0a44fb8f))
* :bug: minor fixes ([edc35ae](https://github.com/cloud-pi-native/socle/commit/edc35aeccdfd798830a5eb6cd04cb2db9bd4ceb2))
* :bug: missing registry prefix in harbor values ([77af3d6](https://github.com/cloud-pi-native/socle/commit/77af3d6f512f7e54ed8d03662941d2c0816258c8))
* :bug: Nexus image version ([72a9d34](https://github.com/cloud-pi-native/socle/commit/72a9d345e869eb10c3ad4e7a834c31e98e898209))
* :bug: pass proxy values to console ([8a947e4](https://github.com/cloud-pi-native/socle/commit/8a947e48b6706571927619deb9dbd90cdb5c8098))
* :bug: rewrite client keycloak generation, add missing validate_certs ([e4a9fcb](https://github.com/cloud-pi-native/socle/commit/e4a9fcb51185d90c930b6b36b19998a8899a4d91))
* :bug: set CA_BUNDLE as fle ([8beb903](https://github.com/cloud-pi-native/socle/commit/8beb903906a3656b6d3cccd9ab43b1284b96a9f1))
* :bug: so much to say ! ([f2efb86](https://github.com/cloud-pi-native/socle/commit/f2efb869d688afd9276cbb9f536635da221c517a))
* :bug: stabilize ingress tls type switching ([70ddab2](https://github.com/cloud-pi-native/socle/commit/70ddab2c232b81ce0e033fd9ced26a28c94e37b2))
* :bug: Tools (get-credentials) : fix Keycloak DSO user creds task ([2ee0ebc](https://github.com/cloud-pi-native/socle/commit/2ee0ebc17008f42fc6f6d5725f6c13993e5f3a56))
* :bug: update runner configurations ([c75bfc7](https://github.com/cloud-pi-native/socle/commit/c75bfc7c7690da451b9235222864c4a2abf56bec))
* :bug: variabilize PROXY usage ([cb43f34](https://github.com/cloud-pi-native/socle/commit/cb43f34c58ab59e98b4ce7d33f7f323a92772833))
* :bug: vault iss configuration ([618efc2](https://github.com/cloud-pi-native/socle/commit/618efc265b00401a0356caa0988b0ddc9b04effe))
* :construction: Import labels and annotations for ingresses ([37e21b8](https://github.com/cloud-pi-native/socle/commit/37e21b853b3ae354270a8b409911e9b4e851eccf))
* :construction: need review before squash, all ingress are configured ([5b8911f](https://github.com/cloud-pi-native/socle/commit/5b8911fcfd3f5930a52951244b00548a258a923c))
* :construction: progress on ingress ([83c407f](https://github.com/cloud-pi-native/socle/commit/83c407fd15ca97fd2f531d504926337759f6b825))
* :green_heart: Fix error while fetching snapshot ([827dbfb](https://github.com/cloud-pi-native/socle/commit/827dbfbc431590b33876a4fe278095eed2ded80c))
* :memo: FIX: Ajout buildOptions pour argocd + correctif README ([79b0d8e](https://github.com/cloud-pi-native/socle/commit/79b0d8ec1892a705af9a650877376b147f6eb6a3))
* :poop: test keycloak ingress parameters ([5565507](https://github.com/cloud-pi-native/socle/commit/5565507c7bec21a9cb2a0d13fe9dc31d02d767bd))
* :rewind: test revert ingress sonar ([c8e5ab2](https://github.com/cloud-pi-native/socle/commit/c8e5ab26eefad81003c180f357df6d4cc52b616b))
* :zap: add base keycloak group ([354e131](https://github.com/cloud-pi-native/socle/commit/354e131f9534ce267df2212ee22e36a0d601b7a4))
* :zap: projectsRootDir, gitlab-catalog, fixes ([bd1f61b](https://github.com/cloud-pi-native/socle/commit/bd1f61b5a6074f7dc188704464bd8d416094ab1b))
* :zap: remove fsGroup and runAsUser values from argocd ([b445353](https://github.com/cloud-pi-native/socle/commit/b4453532ec21113f1c92340cf6ac2bc178b69abe))
* :zap: set sonar pg cluster replicas to 2 ([b445353](https://github.com/cloud-pi-native/socle/commit/b4453532ec21113f1c92340cf6ac2bc178b69abe))
* FIX: Correctif tasks sonarqube et vault pour éviter d'avoir à relancer l'install ([66d0022](https://github.com/cloud-pi-native/socle/commit/66d0022028e011984d60d1da2a3f8116dc40e985))
