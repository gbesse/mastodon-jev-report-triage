# Mastodon Jev Report Triage

## Français

Ce service fournit aux modérateurs un **avis de priorité**, `urgent`, `standard` ou `review`, sur un signalement Mastodon. Il ne résout pas le signalement, ne sanctionne personne et ne décide pas qu'une règle a été violée. Le texte des publications et le commentaire du déclarant sont transmis à Jev, puis écartés ; SQLite conserve uniquement l'identifiant du rapport, la catégorie, une empreinte et la décision. Un dossier dépassant dix règles ou publications va directement en `review`, sans appel à Jev ; l'indicateur `truncated` le signale.

Mastodon envoie `report.created` par webhook avec l'en-tête `X-Hub-Signature: sha256=…`. Le service vérifie cette signature sur les octets reçus avant d'analyser le JSON. Définissez en privé `TYPESAFE_API_KEY`, `MASTODON_WEBHOOK_SECRET` (secret du webhook Mastodon) et un `JEV_INGEST_TOKEN` aléatoire d'au moins 16 caractères pour la lecture des décisions. Installez `python3 -m pip install -r requirements.txt`, puis lancez `python3 app.py --serve`. Le service écoute sur `127.0.0.1:8100` et reçoit les `POST` sur `/decide`. Configurez une entrée HTTPS si Mastodon est distant. Le payload Mastodon par défaut peut contenir des adresses ou IP : le service ne les écrit pas dans SQLite et n'envoie à Jev que les champs cités. Une réduction du payload dans Mastodon est recommandée.

Consultez `GET /decisions` avec `Authorization: Bearer <jeton>`. Démo : `python3 app.py --demo`. Tests : `python3 -m unittest discover -s tests -v`. L'API Jev est testée avec des données synthétiques ; aucun serveur Mastodon réel n'a été connecté. [Documentation des webhooks](https://docs.joinmastodon.org/admin/webhooks/).

## English

This service gives moderators an **advisory priority**, `urgent`, `standard`, or `review`, for a Mastodon report. It does not resolve reports, sanction anyone, or decide that a rule was violated. Reported post text and reporter comments are sent to Jev and then discarded; SQLite retains only report ID, category, digest, and decision. A case with more than ten rules or posts goes directly to `review` without a Jev call; `truncated` flags it.

Mastodon sends `report.created` by webhook with `X-Hub-Signature: sha256=…`. The service verifies the signature over the received bytes before parsing JSON. Set `TYPESAFE_API_KEY`, `MASTODON_WEBHOOK_SECRET` (the Mastodon webhook secret), and a random `JEV_INGEST_TOKEN` of at least 16 characters for reading decisions privately. Install with `python3 -m pip install -r requirements.txt`, then run `python3 app.py --serve`. The service binds to `127.0.0.1:8100` and accepts POST at `/decide`. Use an HTTPS ingress if Mastodon is remote. Mastodon's default payload can contain email or IP addresses: this service neither writes them to SQLite nor sends them to Jev. Minimizing the Mastodon payload is recommended.

Read `GET /decisions` with `Authorization: Bearer <token>`. Demo: `python3 app.py --demo`. Tests: `python3 -m unittest discover -s tests -v`. The Jev API was tested with synthetic input; no live Mastodon server was connected. [Webhook documentation](https://docs.joinmastodon.org/admin/webhooks/).

## Español

Este servicio da a moderadores una **prioridad orientativa**, `urgent`, `standard` o `review`, para un reporte Mastodon. No resuelve reportes, no sanciona a nadie ni determina que se infringió una regla. El texto de publicaciones y el comentario se envían a Jev y se descartan después; SQLite solo conserva el ID, la categoría, una huella y la decisión. Un caso con más de diez reglas o publicaciones pasa directamente a `review` sin llamar a Jev; `truncated` lo indica.

Mastodon envía `report.created` por webhook con `X-Hub-Signature: sha256=…`. El servicio verifica la firma sobre los bytes recibidos antes de analizar el JSON. Defina en privado `TYPESAFE_API_KEY`, `MASTODON_WEBHOOK_SECRET` (el secreto del webhook Mastodon) y un `JEV_INGEST_TOKEN` aleatorio de al menos 16 caracteres para leer decisiones. Instale con `python3 -m pip install -r requirements.txt` y ejecute `python3 app.py --serve`. Escucha en `127.0.0.1:8100` y recibe `POST` en `/decide`. Use una entrada HTTPS si Mastodon es remoto. El payload predeterminado puede incluir correos o direcciones IP: este servicio no los guarda en SQLite ni los envía a Jev. Se recomienda reducir el payload en Mastodon.

Consulte `GET /decisions` con `Authorization: Bearer <token>`. Demostración: `python3 app.py --demo`. Pruebas: `python3 -m unittest discover -s tests -v`. La API Jev se probó con datos sintéticos; no se conectó un servidor Mastodon real. [Documentación de webhooks](https://docs.joinmastodon.org/admin/webhooks/).

MIT. Tag: `v0.1.0`.


## Mise à jour / Update / Actualización

L’indicateur de troncature couvre aussi les extraits individuels de règles et publications.

Report truncation when an individual rule or post excerpt is clipped.

Indicar truncamiento cuando se recorta una regla o publicación individual.
