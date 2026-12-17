# Situation des notaires — application privée
1. Créer un projet Supabase (offre gratuite si disponible). Dans SQL Editor exécuter schema.sql. La table est interdite aux rôles publics ; le serveur Streamlit utilise la clé service_role. Ne jamais partager cette clé.
2. Créer un dépôt GitHub PRIVÉ et y déposer les fichiers du ZIP (jamais les mots de passe ; le classeur fourni contient des titres fonciers, à conserver strictement dans un dépôt privé autorisé).
3. Sur https://share.streamlit.io/ créer une app depuis le dépôt, branche main, fichier app.py. Choisir accès privé et inviter les utilisateurs autorisés si disponible.
4. Dans Advanced settings / Secrets saisir :
```toml
viewer_password = "mot-de-passe-long-unique-president"
editor_password = "autre-mot-de-passe-long-unique-raf"
supabase_url = "https://VOTRE-PROJET.supabase.co"
supabase_key = "VOTRE-CLE-SERVICE-ROLE"
```
5. Déployer, ouvrir le lien attribué par Streamlit, se connecter comme RAF puis initialiser les données. Partager le lien et le mot de passe de consultation séparément. Le RAF peut importer le classeur ou saisir les agrégats, confirmer et enregistrer ; le président voit les changements en actualisant. La base distante conserve les données après redémarrage. Éviter les modifications simultanées (dernier enregistrement l'emporte). Le fichier Excel n'est pas modifié automatiquement. Aucune donnée individuelle n'est enregistrée dans la base. Vérifier les conditions d'hébergement et de confidentialité de votre société avant mise en ligne.


## Actualiser le fichier Excel
Le classeur SITUATION NOTAIRE.xlsx est inclus sans modification. Modifier Base dossiers et Flux notaires dans Excel, enregistrer, puis importer le fichier dans le mode RAF et confirmer l’enregistrement. Le président voit les nouveaux agrégats après actualisation. Le classeur inclus sert aussi à initialiser la base ; le remplacer dans GitHub ne modifie pas automatiquement une base Supabase déjà initialisée.
