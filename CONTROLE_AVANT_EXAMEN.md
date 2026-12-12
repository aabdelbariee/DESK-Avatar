# Checklist Exam Safe — avant OSCP

- [ ] Lire le guide OffSec OSCP+ actualisé le jour du test.
- [ ] Vérifier que l'ordinateur et le navigateur utilisés sont bien ceux surveillés par le proctor.
- [ ] Tester `python3 -m unittest discover -s tests -p test_exam_safe.py -v` avant le jour J.
- [ ] Lancer le serveur manuellement sur 127.0.0.1, vérifier qu'il fonctionne sans Internet.
- [ ] Préparer les profils et notes à l'avance et vérifier la persistance après redémarrage.
- [ ] Ne pas ouvrir les archives HTML originales depuis le navigateur pendant l'examen.
- [ ] Ne pas lancer AUDIT_KALI.sh ni les anciens outils de diagnostic depuis l'application.
- [ ] Ne pas utiliser d'IA ni d'aide tierce pendant l'examen et la rédaction.
- [ ] Exécuter uniquement les commandes autorisées, manuellement depuis le terminal.
- [ ] Vérifier la règle Metasploit/Meterpreter sur une seule machine cible.
- [ ] Garder une copie de sauvegarde JSON locale sans mots de passe ni secrets.
- [ ] Confirmer auprès d'OffSec tout doute spécifique concernant l'application locale personnalisée.
