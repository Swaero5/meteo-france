# Météo-France Bouguenais — Home Assistant

Intégration personnalisée Home Assistant pour les observations horaires de la station Météo-France **Nantes-Bouguenais** (`44020001`, pack RADOME).

## Fonctionnalités

- Température, minima/maxima horaires et point de rosée
- Humidité, vent, directions, vent maximal et rafales (si champs fournis)
- Précipitations, visibilité, nébulosité
- Pression station et pression réduite au niveau de la mer
- Durée d'ensoleillement (`insolh`)
- Rayonnement solaire horaire (`ray_glo01`, en J/m²) et puissance moyenne calculée sur l'heure (W/m²)
- Températures du sol, neige et état du sol si la station fournit ces champs
- Horodatage de validité et de référence

Les capteurs dont la mesure est absente ou non instrumentée restent sans valeur (`unknown`/indisponible). Cela ne signifie pas que la mesure vaut zéro.

## Prérequis

1. Un abonnement actif à l'API **Données Publiques – Observation (DPObs)** sur le portail API Météo-France.
2. L'**Application ID** OAuth2 de l'application API. Ce n'est pas le jeton `Bearer` temporaire.
3. Home Assistant récent avec HACS.

### Où trouver l'Application ID ?

Dans le portail Météo-France, ouvrez la page de l'API DPObs et utilisez la génération de token OAuth2. Dans la commande cURL fournie par le portail, copiez la valeur après :

```text
Authorization: Basic ...
```

Copiez uniquement la valeur après `Basic`, sans le mot `Basic`, sans guillemets. L'intégration utilise cette valeur pour demander et renouveler automatiquement un jeton Bearer.

Ne partagez jamais cette valeur ni votre jeton.

## Installation HACS

Cette intégration n'est pas encore publiée dans le catalogue HACS par défaut. Pour l'installer via HACS :

1. Publiez le contenu de ce dossier dans un dépôt GitHub **public**.
2. Dans HACS, ouvrez le menu `⋮` → **Dépôts personnalisés** (ou **Custom repositories**).
3. Collez l'URL de votre dépôt GitHub et choisissez le type **Intégration**.
4. Ajoutez le dépôt, puis installez **Météo-France Bouguenais**.
5. Redémarrez Home Assistant.

Structure attendue à la racine du dépôt :

```text
hacs.json
README.md
custom_components/
  meteofrance_bouguenais/
    __init__.py
    api.py
    config_flow.py
    const.py
    manifest.json
    sensor.py
    strings.json
    translations/fr.json
```

Alternative pour tester avant publication : copiez le dossier `custom_components/meteofrance_bouguenais` dans le dossier `config/custom_components/` de Home Assistant, puis redémarrez.

## Configuration

1. Dans Home Assistant : **Paramètres → Appareils et services → Ajouter une intégration**.
2. Recherchez **Météo-France Bouguenais**.
3. Saisissez l'Application ID OAuth2.
4. L'intégration vérifie l'accès à DPObs et crée le périphérique « Nantes-Bouguenais ».

## Actualisation et historique

- Interrogation toutes les 10 minutes.
- Les observations horaires Météo-France sont généralement publiées vers `HH:10` UTC.
- Les données DPObs temps réel ne sont conservées par Météo-France que 24 h. Home Assistant enregistre ensuite les états via son Recorder, selon sa configuration et sa durée de rétention.
- L'intégration ne télécharge pas l'archive climatologique historique.

## Unités et conversions

- Températures : K → °C.
- Vent : m/s → km/h.
- Pressions : Pa → hPa.
- Visibilité : m → km.
- `insolh` : minutes d'ensoleillement sur la période.
- `ray_glo01` : énergie solaire globale horaire en J/m².
- Puissance solaire moyenne calculée : `ray_glo01 / 3600` en W/m².

La puissance moyenne est une conversion de l'énergie horaire, pas une mesure instantanée du rayonnement.

## Dépannage

- **401** : Application ID incorrect, token expiré (il est renouvelé automatiquement), ou mauvais abonnement.
- **403** : vérifier que l'application est bien abonnée à DPObs.
- **Aucune donnée** : vérifier la station et l'endpoint DPObs. Certains champs dépendent de l'instrumentation et peuvent rester `null`.
- **Mesure solaire absente** : `insolh` et `ray_glo01` peuvent être `null` lorsque la station ne transmet pas ces mesures à cet instant.

## API et sources

- [Documentation officielle API ciblée Observation Météo-France](https://confluence-meteofrance.atlassian.net/wiki/spaces/OpenDataMeteoFrance/pages/853639294/API+Cibl+e+Obs+FR)
- [Descriptif technique des observations](https://donneespubliques.meteofrance.fr/client/document/descriptiftechnique_observations_donneespubliques_v2_20250315_403.pdf)
- [Documentation HACS — intégrations](https://hacs.dev/docs/publish/integration/)
- [Documentation Home Assistant — intégrations](https://developers.home-assistant.io/docs/creating_integration_manifest/)

## Avertissement

Projet communautaire non affilié à Météo-France. L'API et les noms de champs peuvent évoluer. Vérifiez les conditions d'utilisation du portail Météo-France.
