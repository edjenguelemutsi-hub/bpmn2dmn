# Variantes du prédicat kappa sur le corpus de référence

Candidats DA : 106 ; décisions de la référence : 59 ; modèles : 20.
Classifieur sémantique : seuil 0.50, 392 exemples d'apprentissage, validation croisée précision 0.903 / rappel 0.927.
Le score de chaque libellé est calculé isolément : il ne dépend que de ce libellé.

| Variante | corpus (P / R) | jeux-test-camunda (P / R) | Total (P / R) | retenues | à tort | manquées |
|---|---|---|---|---|---|---|
| position | 100.0 / 59.4 | 100.0 / 63.0 | 100.0 / 61.0 | 36 | 0 | 23 |
| lexique | 100.0 / 96.9 | 100.0 / 100.0 | 100.0 / 98.3 | 58 | 0 | 1 |
| semantique | 65.1 / 87.5 | 91.3 / 77.8 | 74.2 / 83.1 | 66 | 17 | 10 |
| reference (position ou lexique) | 100.0 / 100.0 | 100.0 / 100.0 | 100.0 / 100.0 | 59 | 0 | 0 |
| position ou semantique | 66.7 / 93.8 | 93.1 / 100.0 | 77.0 / 96.6 | 74 | 17 | 2 |
| position, lexique ou semantique | 68.1 / 100.0 | 93.1 / 100.0 | 77.6 / 100.0 | 76 | 17 | 0 |

## Erreurs de l'indice sémantique seul

| Modèle | Libellé | Référence | Score |
|---|---|---|---|
| admission-hopital.bpmn | Saisir les constantes vitales | non | 0.547 |
| bourse-etudes.bpmn | Publier la liste des bénéficiaires | non | 0.521 |
| copd.bpmn | Treat exacerbations | non | 0.858 |
| copd.bpmn | Conduct diagnostic workup | non | 0.552 |
| credit-bancaire.bpmn | Constituer le dossier de garanties | non | 0.802 |
| dedouanement.bpmn | Examiner les documents joints | décision | 0.202 |
| dedouanement.bpmn | Statuer sur la mainlevée | décision | 0.186 |
| fimex.bpmn | Saisir l'observation de complément | non | 0.750 |
| fimex.bpmn | Saisir le motif de rejet | non | 0.863 |
| fimex.bpmn | Valider pour signature | non | 0.571 |
| fimex.bpmn | Saisir l'observation de réexamen | non | 0.839 |
| marche-public.bpmn | Transmettre les offres à la sous-commission | non | 0.685 |
| permis-construire.bpmn | Enregistrer la demande de permis | non | 0.520 |
| permis-construire.bpmn | Saisir les caractéristiques du projet | non | 0.735 |
| permis-construire.bpmn | Consulter les services techniques | non | 0.506 |
| permis-construire.bpmn | Statuer sur la délivrance du permis | décision | 0.493 |
| recrutement.bpmn | Convoquer les candidats aux entretiens | non | 0.608 |
| recrutement.bpmn | Coter l'entretien du candidat | décision | 0.441 |
| sinistre-assurance.bpmn | Mandater l'expert automobile | non | 0.535 |
| 02-sinistre-assurance.bpmn | Statuer sur l'indemnisation | décision | 0.454 |
| 03-admission-hopital.bpmn | Mesurer les constantes vitales | non | 0.559 |
| 06-dedouanement.bpmn | Vérifier les documents joints | décision | 0.324 |
| 07-bourse-etudes.bpmn | Vérifier les pièces du dossier | décision | 0.364 |
| 07-bourse-etudes.bpmn | Statuer sur l'attribution de la bourse | décision | 0.260 |
| 08-permis-construire.bpmn | Statuer sur la délivrance du permis | décision | 0.493 |
| 08-permis-construire.bpmn | Établir l'arrêté municipal | non | 0.654 |
| 09-visa-sejour.bpmn | Statuer sur la délivrance du visa | décision | 0.343 |

## Tous les candidats

| Modèle | Libellé | Référence | position | lexique | sémantique (score) |
|---|---|---|---|---|---|
| admission-hopital.bpmn | Enregistrer le patient à l'accueil | non | non | non | non (0.192) |
| admission-hopital.bpmn | Saisir les constantes vitales | non | non | non | oui (0.547) |
| admission-hopital.bpmn | Installer le patient en salle d'attente | non | non | non | non (0.450) |
| admission-hopital.bpmn | Évaluer l'état du patient à l'arrivée | oui | non | oui | oui (0.681) |
| admission-hopital.bpmn | Examiner les antécédents médicaux | oui | non | oui | oui (0.828) |
| admission-hopital.bpmn | Décider de l'orientation du patient | oui | oui | oui | oui (0.688) |
| bourse-etudes.bpmn | Enregistrer les demandes de bourse | non | non | non | non (0.429) |
| bourse-etudes.bpmn | Saisir les relevés de notes | non | non | non | non (0.156) |
| bourse-etudes.bpmn | Vérifier les pièces du dossier de bourse | oui | oui | oui | oui (0.527) |
| bourse-etudes.bpmn | Évaluer le mérite académique du candidat | oui | non | oui | oui (0.929) |
| bourse-etudes.bpmn | Décider de l'attribution de la bourse | oui | oui | oui | oui (0.698) |
| bourse-etudes.bpmn | Publier la liste des bénéficiaires | non | non | non | oui (0.521) |
| copd.bpmn | Evaluate request | oui | oui | oui | oui (0.806) |
| copd.bpmn | Evaluate hospitalization | oui | oui | oui | oui (0.890) |
| copd.bpmn | Treat exacerbations | non | non | non | oui (0.858) |
| copd.bpmn | Plan an examination | oui | non | oui | oui (0.730) |
| copd.bpmn | Make working diagnosis | oui | non | oui | oui (0.709) |
| copd.bpmn | Conduct diagnostic workup | non | non | non | oui (0.552) |
| credit-bancaire.bpmn | Saisir les informations du client | non | non | non | non (0.175) |
| credit-bancaire.bpmn | Constituer le dossier de garanties | non | non | non | oui (0.802) |
| credit-bancaire.bpmn | Vérifier la complétude du dossier de crédit | oui | oui | oui | oui (0.694) |
| credit-bancaire.bpmn | Évaluer la solvabilité du demandeur | oui | non | oui | oui (0.926) |
| credit-bancaire.bpmn | Statuer sur l'octroi du crédit | oui | oui | oui | oui (0.509) |
| credit-bancaire.bpmn | Archiver le dossier de crédit | non | non | non | non (0.208) |
| dedouanement.bpmn | Enregistrer la déclaration au guichet | non | non | non | non (0.121) |
| dedouanement.bpmn | Saisir le manifeste de cargaison | non | non | non | non (0.238) |
| dedouanement.bpmn | Vérifier la déclaration en détail | oui | oui | oui | oui (0.772) |
| dedouanement.bpmn | Examiner les documents joints | oui | non | oui | non (0.202) |
| dedouanement.bpmn | Statuer sur la mainlevée | oui | oui | oui | non (0.186) |
| dedouanement.bpmn | Imprimer le bon à enlever | non | non | non | non (0.446) |
| fimex.bpmn | Affecter le dossier à un agent | oui | non | oui | oui (0.547) |
| fimex.bpmn | Consulter le dossier coté | non | non | non | non (0.463) |
| fimex.bpmn | Vérifier la conformité documentaire | oui | oui | oui | oui (0.605) |
| fimex.bpmn | Saisir l'observation de complément | non | non | non | oui (0.750) |
| fimex.bpmn | Saisir le motif de rejet | non | non | non | oui (0.863) |
| fimex.bpmn | Valider pour signature | non | non | non | oui (0.571) |
| fimex.bpmn | Saisir l'observation de réexamen | non | non | non | oui (0.839) |
| fimex.bpmn | Consulter la demande et la décision | oui | oui | non | oui (0.908) |
| fimex.bpmn | Signer électroniquement l'attestation | non | non | non | non (0.131) |
| marche-public.bpmn | Enregistrer les plis reçus | non | non | non | non (0.031) |
| marche-public.bpmn | Ouvrir les plis en séance | non | non | non | non (0.054) |
| marche-public.bpmn | Transmettre les offres à la sous-commission | non | non | non | oui (0.685) |
| marche-public.bpmn | Vérifier la conformité administrative des offres | oui | oui | oui | oui (0.910) |
| marche-public.bpmn | Coter les offres techniques | oui | non | oui | oui (0.748) |
| marche-public.bpmn | Statuer sur l'attribution du marché | oui | oui | oui | oui (0.627) |
| marche-public.bpmn | Apprécier la recevabilité des recours | oui | non | oui | oui (0.887) |
| marche-public.bpmn | Archiver le dossier du marché | non | non | non | non (0.334) |
| permis-construire.bpmn | Enregistrer la demande de permis | non | non | non | oui (0.520) |
| permis-construire.bpmn | Saisir les caractéristiques du projet | non | non | non | oui (0.735) |
| permis-construire.bpmn | Vérifier la complétude de la demande de permis | oui | oui | oui | oui (0.954) |
| permis-construire.bpmn | Consulter les services techniques | non | non | non | oui (0.506) |
| permis-construire.bpmn | Examiner la conformité au plan d'urbanisme | oui | non | oui | oui (0.831) |
| permis-construire.bpmn | Statuer sur la délivrance du permis | oui | oui | oui | non (0.493) |
| permis-construire.bpmn | Archiver le dossier du permis | non | non | non | non (0.412) |
| recrutement.bpmn | Publier l'offre d'emploi | non | non | non | non (0.273) |
| recrutement.bpmn | Enregistrer les candidatures reçues | non | non | non | non (0.324) |
| recrutement.bpmn | Vérifier l'éligibilité de la candidature | oui | oui | oui | oui (0.924) |
| recrutement.bpmn | Convoquer les candidats aux entretiens | non | non | non | oui (0.608) |
| recrutement.bpmn | Coter l'entretien du candidat | oui | non | oui | non (0.441) |
| recrutement.bpmn | Choisir le candidat à recruter | oui | oui | oui | oui (0.719) |
| sinistre-assurance.bpmn | Enregistrer la déclaration de sinistre | non | non | non | non (0.317) |
| sinistre-assurance.bpmn | Vérifier les garanties du contrat | oui | non | oui | oui (0.823) |
| sinistre-assurance.bpmn | Mandater l'expert automobile | non | non | non | oui (0.535) |
| sinistre-assurance.bpmn | Apprécier la responsabilité de l'assuré | oui | oui | oui | oui (0.879) |
| sinistre-assurance.bpmn | Décider de l'indemnisation du sinistre | oui | oui | oui | oui (0.682) |
| sinistre-assurance.bpmn | Clôturer le dossier sinistre | non | non | non | non (0.275) |
| 01-credit-bancaire.bpmn | Saisir les informations du client | non | non | non | non (0.175) |
| 01-credit-bancaire.bpmn | Vérifier la complétude du dossier | oui | oui | oui | oui (0.660) |
| 01-credit-bancaire.bpmn | Évaluer la solvabilité du demandeur | oui | non | oui | oui (0.926) |
| 01-credit-bancaire.bpmn | Statuer sur l'octroi du crédit | oui | oui | oui | oui (0.509) |
| 02-sinistre-assurance.bpmn | Enregistrer la déclaration | non | non | non | non (0.170) |
| 02-sinistre-assurance.bpmn | Vérifier la validité de la garantie | oui | oui | oui | oui (0.964) |
| 02-sinistre-assurance.bpmn | Évaluer le montant des dommages | oui | non | oui | oui (0.890) |
| 02-sinistre-assurance.bpmn | Statuer sur l'indemnisation | oui | oui | oui | non (0.454) |
| 03-admission-hopital.bpmn | Mesurer les constantes vitales | non | non | non | oui (0.559) |
| 03-admission-hopital.bpmn | Coter la gravité du patient | oui | non | oui | oui (0.629) |
| 03-admission-hopital.bpmn | Examiner le patient | oui | oui | oui | oui (0.566) |
| 03-admission-hopital.bpmn | Installer le patient au lit | non | non | non | non (0.436) |
| 03-admission-hopital.bpmn | Rédiger le compte rendu d'admission | non | non | non | non (0.158) |
| 04-recrutement.bpmn | Enregistrer la candidature | non | non | non | non (0.327) |
| 04-recrutement.bpmn | Vérifier l'éligibilité de la candidature | oui | oui | oui | oui (0.924) |
| 04-recrutement.bpmn | Apprécier l'entretien du candidat | oui | oui | oui | oui (0.535) |
| 05-marche-public.bpmn | Ouvrir les plis en séance | non | non | non | non (0.054) |
| 05-marche-public.bpmn | Vérifier la conformité administrative | oui | oui | oui | oui (0.837) |
| 05-marche-public.bpmn | Évaluer l'offre technique | oui | non | oui | oui (0.872) |
| 05-marche-public.bpmn | Évaluer l'offre financière | oui | non | oui | oui (0.877) |
| 05-marche-public.bpmn | Statuer sur l'attribution du marché | oui | oui | oui | oui (0.627) |
| 06-dedouanement.bpmn | Vérifier les documents joints | oui | oui | oui | non (0.324) |
| 06-dedouanement.bpmn | Apprécier la valeur en douane | oui | non | oui | oui (0.744) |
| 07-bourse-etudes.bpmn | Enregistrer le dossier | non | non | non | non (0.074) |
| 07-bourse-etudes.bpmn | Vérifier les pièces du dossier | oui | oui | oui | non (0.364) |
| 07-bourse-etudes.bpmn | Coter le mérite académique | oui | non | oui | oui (0.766) |
| 07-bourse-etudes.bpmn | Statuer sur l'attribution de la bourse | oui | oui | oui | non (0.260) |
| 08-permis-construire.bpmn | Enregistrer la demande | non | non | non | non (0.200) |
| 08-permis-construire.bpmn | Vérifier la complétude des pièces | oui | oui | oui | oui (0.500) |
| 08-permis-construire.bpmn | Examiner la conformité au plan d'urbanisme | oui | non | oui | oui (0.831) |
| 08-permis-construire.bpmn | Statuer sur la délivrance du permis | oui | oui | oui | non (0.493) |
| 08-permis-construire.bpmn | Établir l'arrêté municipal | non | non | non | oui (0.654) |
| 09-visa-sejour.bpmn | Numériser les pièces du dossier | non | non | non | non (0.140) |
| 09-visa-sejour.bpmn | Vérifier l'authenticité des documents | oui | non | oui | oui (0.556) |
| 09-visa-sejour.bpmn | Statuer sur la délivrance du visa | oui | oui | oui | non (0.343) |
| 09-visa-sejour.bpmn | Apposer la vignette au passeport | non | non | non | non (0.304) |
| 10-subvention-agricole.bpmn | Vérifier l'éligibilité de l'exploitation | oui | oui | oui | oui (0.961) |
| 10-subvention-agricole.bpmn | Programmer la visite de terrain | non | non | non | non (0.330) |
| 10-subvention-agricole.bpmn | Apprécier le projet agricole | oui | non | oui | oui (0.596) |
| 10-subvention-agricole.bpmn | Statuer sur le montant de la subvention | oui | oui | oui | oui (0.830) |
