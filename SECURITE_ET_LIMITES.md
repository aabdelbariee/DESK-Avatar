# Modèle de sécurité — édition Exam Safe

- Serveur lié à 127.0.0.1 uniquement, et contrôle de l'en-tête Host.
- Routes HTTP explicitement autorisées ; le chemin `originaux/` n'est pas servi.
- Écriture réservée aux appels JSON locaux possédant `X-Exam-Safe: local`, avec contrôle de l'Origin lorsqu'il est fourni.
- CSP `default-src 'none'`, scripts/styles/images uniquement same-origin, frames bloqués.
- Les résultats importés sont du texte non exécuté, affiché avec échappement HTML.
- Les champs `ip`/`domain`/etc. ne sont pas destinés aux secrets ; `$password` est volontairement laissé non résolu.
- SQLite local est persistant ; les données ne sont pas chiffrées et doivent être protégées via permissions système / chiffrement de disque.
- **Ne stocke pas** de véritables mots de passe/tokens/flags dans des exports non chiffrés. Les vérifications de secrets ne peuvent pas être exhaustives.
- Aucun programme offensif n'est exécuté par le serveur ; toutes les commandes sont des textes documentaires, copiables manuellement et sous restrictions.
- Les scripts de test Python utilisent un serveur local et Chromium avant l'examen ; **ce sont des tests de développement, pas des processus à exécuter pendant l'OSCP**.
