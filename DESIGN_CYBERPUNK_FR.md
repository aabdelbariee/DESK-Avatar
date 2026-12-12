# OSCP Desk — Design Cyberpunk Rouge & Cyan

Personnalisation visuelle inspirée des deux captures fournies. La source de l’avatar est l'image de l'utilisateur (recadrage et réduction uniquement).

## Modifications
- Nouveau fichier `assets/cyberpunk.css`, chargé **après** les styles existants des deux interfaces et des guides.
- Logo personnalisé `branding/neon-monk.png` et favicon dédié.
- Panneaux noirs anguleux, liserés néon rouges, boutons cyan/rouge, accents ambre et fond HUD.
- Mobile et tablette couverts par des règles responsives. Aucun CDN, aucune police ou image distante.
- Les documents originaux sous `originaux/` ne sont pas modifiés.

## Limitations et validation
- Aucune fonction JS ni logique métier modifiée, aucun nouveau endpoint API. Deux routes statiques CSS/images sont autorisées dans la liste blanche du serveur.
- Le thème ne modifie pas le statut des commandes ni les restrictions OffSec.
- Tests fonctionnels inchangés et à relancer sur Mac/Kali avant l'examen.
- Le thème est réversible : restaurer les HTML précédents et retirer les routes statiques et `cyberpunk.css`.
