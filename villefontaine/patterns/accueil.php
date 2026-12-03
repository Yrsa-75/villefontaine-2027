<?php
/**
 * Title: Page d’accueil
 * Slug: villefontaine/accueil
 * Categories: villefontaine-pages
 * Block Types: core/post-content
 * Post Types: page
 * Viewport Width: 1440
 * Description: Grand visuel, accès en 1 clic, actualités, agenda, kiosque et carte des services.
 *
 * @package Villefontaine
 */

defined( 'ABSPATH' ) || exit;
?>
<!-- wp:vf/heros {"lock":{"move":true,"remove":true}} /-->

<!-- wp:vf/acces-rapides {"lock":{"move":true,"remove":true}} /-->

<!-- wp:vf/section {"surtitre":"Ce qui se passe","titre":"Actualités","lienTexte":"Toutes les actualités","lienUrl":"/actualites/"} -->
<!-- wp:vf/actualites-mosaique {"lock":{"move":false,"remove":true}} /-->
<!-- /wp:vf/section -->

<!-- wp:vf/bandeau-liens {"titre":"Culture et application de la ville","liens":[{"libelle":"Théâtre","texte":"Le Vellein, scènes de la CAPI","url":"https://levellein.capi-agglo.fr/","icone":"theatre","couleur":"#FDE228"},{"libelle":"Cinéma","texte":"Le Fellini","url":"https://www.cinefellini.fr/#home","icone":"cinema","couleur":"#B12B2A"},{"libelle":"Médiathèque","texte":"Bibliothèques et médiathèque","url":"/sortir-bouger/culture/mediatheque/","icone":"livre","couleur":"#246170"},{"libelle":"Application","texte":"Télécharger Illiwap","url":"https://admin.illiwap.com/telecharger-illiwap?redirection=https://station.illiwap.com/fr/public/38553\u0026codeIlliwap=@38553","icone":"mobile","couleur":"#A7C13C"}]} /-->

<!-- wp:vf/section {"surtitre":"À ne pas manquer","titre":"Agenda","lienTexte":"Tout l’agenda","lienUrl":"/agenda/","fond":"bleu"} -->
<!-- wp:vf/agenda-prochains {"lock":{"move":false,"remove":true}} /-->
<!-- /wp:vf/section -->

<!-- wp:vf/section {"surtitre":"Publications","titre":"Kiosque","lienTexte":"Toutes les publications","lienUrl":"/kiosque/"} -->
<!-- wp:vf/kiosque {"lock":{"move":false,"remove":true}} /-->
<!-- /wp:vf/section -->

<!-- wp:vf/carte-services {"lienTexte":"Ouvrir la carte en grand","lienUrl":"/carte-des-services/"} /-->
