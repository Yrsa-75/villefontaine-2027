<?php
/**
 * Formulaire de contact : jeton anti-robots, réception des messages, envoi au service,
 * conservation dans l'admin (menu « Messages ») et suppression automatique après 12 mois.
 *
 * Aucun service tiers : pas de reCAPTCHA. Protection par champ piège, jeton signé
 * (âge minimal et maximal) et limite d'envois par adresse IP (stockée sous forme d'empreinte).
 *
 * Modèle « candidature » : le visiteur joint son CV et, s'il le souhaite, une lettre de motivation.
 * Ces fichiers sont vérifiés (extension, poids, contenu réel), rangés dans un dossier fermé au public
 * sous un nom tiré au hasard, joints au courriel du service, téléchargeables seulement depuis l'admin
 * par un compte autorisé, et supprimés en même temps que le message.
 *
 * @package SocleVillefontaine
 */

defined( 'ABSPATH' ) || exit;

/** Poids maximal d'un fichier joint à une candidature : 5 Mo. */
if ( ! defined( 'VF_SOCLE_PIECE_POIDS_MAX' ) ) {
	define( 'VF_SOCLE_PIECE_POIDS_MAX', 5 * 1024 * 1024 );
}

/**
 * Poids d'un fichier écrit en français (« 5 Mo », « 348 Ko »), quelle que soit la langue chargée.
 *
 * @param int $octets Poids en octets.
 * @return string
 */
function vf_socle_piece_poids( $octets ) {
	$octets = (int) $octets;
	if ( $octets >= 1048576 ) {
		return str_replace( ',0', '', number_format( $octets / 1048576, 1, ',', ' ' ) ) . ' Mo';
	}
	return $octets >= 1024 ? round( $octets / 1024 ) . ' Ko' : $octets . ' octets';
}

/**
 * Formats acceptés en pièce jointe : extension => type du fichier.
 *
 * @return array
 */
function vf_socle_pieces_formats() {
	return array(
		'pdf'  => 'application/pdf',
		'doc'  => 'application/msword',
		'docx' => 'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
		'odt'  => 'application/vnd.oasis.opendocument.text',
	);
}

/**
 * Dossier des pièces jointes, fermé au public : aucune adresse du site ne permet d'y lire un fichier.
 * Les fichiers y portent un nom tiré au hasard et l'extension « .piece », jamais leur nom d'origine.
 *
 * @return string Chemin du dossier (créé au besoin), ou chaîne vide s'il ne peut pas être créé.
 */
function vf_socle_pieces_dossier() {
	$envois  = wp_upload_dir( null, false );
	$dossier = trailingslashit( $envois['basedir'] ) . 'vf-pieces-jointes';
	if ( ! is_dir( $dossier ) && ! wp_mkdir_p( $dossier ) ) {
		return '';
	}
	if ( ! file_exists( $dossier . '/.htaccess' ) ) {
		// Trois écritures de la même interdiction, pour Apache 2.4, Apache 2.2 et LiteSpeed.
		$regles = "# Pièces jointes des formulaires : aucun accès direct.\n<IfModule mod_authz_core.c>\nRequire all denied\n</IfModule>\n<IfModule !mod_authz_core.c>\nOrder allow,deny\nDeny from all\n</IfModule>\n<IfModule mod_rewrite.c>\nRewriteEngine On\nRewriteRule .* - [F,L]\n</IfModule>\n";
		file_put_contents( $dossier . '/.htaccess', $regles ); // phpcs:ignore WordPress.WP.AlternativeFunctions
		file_put_contents( $dossier . '/index.html', '' ); // phpcs:ignore WordPress.WP.AlternativeFunctions
	}
	return $dossier;
}

/**
 * Vérifie un fichier envoyé par le formulaire.
 * L'extension ne suffit pas : le début du fichier, et pour DOCX et ODT sa structure, doivent correspondre.
 *
 * @param array|null $f       Entrée de $_FILES pour ce champ.
 * @param string     $libelle Nom du champ, pour le message d'erreur (« Le CV », « La lettre de motivation »).
 * @param bool       $requis  Fichier obligatoire.
 * @return array|null|WP_Error Tableau (tmp, nom, ext, type, poids), null si aucun fichier facultatif, ou erreur.
 */
function vf_socle_piece_verifier( $f, $libelle, $requis ) {
	$erreur = static function ( $texte ) {
		return new WP_Error( 'piece', $texte, array( 'status' => 400 ) );
	};
	$code = is_array( $f ) && isset( $f['error'] ) ? (int) $f['error'] : UPLOAD_ERR_NO_FILE;
	if ( UPLOAD_ERR_NO_FILE === $code ) {
		return $requis ? $erreur( $libelle . ' est obligatoire.' ) : null;
	}
	$max = vf_socle_piece_poids( VF_SOCLE_PIECE_POIDS_MAX );
	if ( UPLOAD_ERR_INI_SIZE === $code || UPLOAD_ERR_FORM_SIZE === $code ) {
		return $erreur( $libelle . ' est trop lourd : ' . $max . ' au plus.' );
	}
	if ( UPLOAD_ERR_OK !== $code || empty( $f['tmp_name'] ) || is_array( $f['tmp_name'] ) || ! is_uploaded_file( $f['tmp_name'] ) ) {
		return $erreur( $libelle . ' n’a pas pu être reçu. Réessayez.' );
	}
	$poids = (int) filesize( $f['tmp_name'] );
	if ( $poids <= 0 ) {
		return $erreur( $libelle . ' est un fichier vide.' );
	}
	if ( $poids > VF_SOCLE_PIECE_POIDS_MAX ) {
		return $erreur( $libelle . ' est trop lourd : ' . $max . ' au plus.' );
	}
	$nom     = sanitize_file_name( wp_basename( (string) $f['name'] ) );
	$ext     = strtolower( pathinfo( $nom, PATHINFO_EXTENSION ) );
	$formats = vf_socle_pieces_formats();
	$refus   = $erreur( $libelle . ' n’est pas dans un format accepté (PDF, DOC, DOCX ou ODT).' );
	if ( ! isset( $formats[ $ext ] ) ) {
		return $refus;
	}
	// Contenu réel : signature des premiers octets.
	$debut = (string) file_get_contents( $f['tmp_name'], false, null, 0, 1024 ); // phpcs:ignore WordPress.WP.AlternativeFunctions
	if ( 'pdf' === $ext ) {
		$ok = 0 === strpos( ltrim( $debut, "\xEF\xBB\xBF \t\r\n" ), '%PDF-' );
	} elseif ( 'doc' === $ext ) {
		$ok = 0 === strpos( $debut, "\xD0\xCF\x11\xE0\xA1\xB1\x1A\xE1" );
	} else {
		// DOCX et ODT sont des archives ZIP : on vérifie qu'elles contiennent bien un document texte.
		$ok = 0 === strpos( $debut, "PK\x03\x04" );
		if ( $ok && class_exists( 'ZipArchive' ) ) {
			$zip = new ZipArchive();
			if ( true !== $zip->open( $f['tmp_name'] ) ) {
				$ok = false;
			} else {
				$ok = 'docx' === $ext
					? ( false !== $zip->locateName( '[Content_Types].xml' ) && false !== $zip->locateName( 'word/document.xml' ) )
					: ( 'application/vnd.oasis.opendocument.text' === trim( (string) $zip->getFromName( 'mimetype' ) ) );
				$zip->close();
			}
		}
	}
	if ( ! $ok ) {
		return $refus;
	}
	return array(
		'tmp'   => $f['tmp_name'],
		'nom'   => mb_substr( $nom, -120 ),
		'ext'   => $ext,
		'type'  => $formats[ $ext ],
		'poids' => $poids,
	);
}

/**
 * Chemin d'une pièce jointe conservée, ou chaîne vide si elle n'existe plus.
 *
 * @param array $piece Entrée de la méta « vf_pieces ».
 * @return string
 */
function vf_socle_piece_chemin( $piece ) {
	$dossier = vf_socle_pieces_dossier();
	$fichier = isset( $piece['fichier'] ) ? (string) $piece['fichier'] : '';
	if ( ! $dossier || ! preg_match( '/^[a-f0-9]{40}\.piece$/', $fichier ) ) {
		return '';
	}
	$chemin = $dossier . '/' . $fichier;
	return is_file( $chemin ) ? $chemin : '';
}

/**
 * Services valides d'un bloc (libellé et adresse non vides).
 *
 * @param array $destinataires Liste saisie dans le bloc.
 * @return array
 */
function vf_socle_contact_services( $destinataires ) {
	$services = array();
	foreach ( (array) $destinataires as $d ) {
		$libelle  = isset( $d['libelle'] ) ? sanitize_text_field( $d['libelle'] ) : '';
		$courriel = isset( $d['courriel'] ) ? sanitize_email( $d['courriel'] ) : '';
		if ( $libelle && is_email( $courriel ) ) {
			$services[] = array(
				'libelle'  => $libelle,
				'courriel' => $courriel,
			);
		}
	}
	if ( ! $services ) {
		$services[] = array(
			'libelle'  => 'Mairie',
			'courriel' => get_option( 'admin_email' ),
		);
	}
	return $services;
}

/**
 * Type de contenu interne « Message » (non public).
 */
function vf_socle_type_message() {
	register_post_type(
		'vf_message',
		array(
			'labels'          => array(
				'name'          => 'Messages',
				'singular_name' => 'Message',
				'menu_name'     => 'Messages reçus',
				'all_items'     => 'Tous les messages',
				'edit_item'     => 'Message',
				'search_items'  => 'Rechercher un message',
				'not_found'     => 'Aucun message reçu pour l’instant.',
			),
			'public'          => false,
			'show_ui'         => true,
			'show_in_menu'    => true,
			'show_in_rest'    => false,
			'menu_icon'       => 'dashicons-email-alt',
			'menu_position'   => 26,
			'supports'        => array( 'title' ),
			'capability_type' => 'page',
			'map_meta_cap'    => true,
			'capabilities'    => array( 'create_posts' => 'do_not_allow' ),
		)
	);
}
add_action( 'init', 'vf_socle_type_message' );

/**
 * Routes REST : jeton (GET) et envoi (POST). Publiques par nature, protégées ci-dessous.
 */
function vf_socle_routes_contact() {
	register_rest_route(
		'vf-socle/v1',
		'/jeton',
		array(
			'methods'             => 'GET',
			'permission_callback' => '__return_true',
			'callback'            => static function () {
				$t   = time();
				$rep = rest_ensure_response( array( 'jeton' => $t . '.' . hash_hmac( 'sha256', (string) $t, wp_salt( 'nonce' ) ) ) );
				$rep->header( 'Cache-Control', 'no-store, private' );
				do_action( 'litespeed_control_set_nocache', 'jeton du formulaire de contact' );
				return $rep;
			},
		)
	);
	register_rest_route(
		'vf-socle/v1',
		'/contact',
		array(
			'methods'             => 'POST',
			'permission_callback' => '__return_true',
			'callback'            => 'vf_socle_recevoir_contact',
		)
	);
}
add_action( 'rest_api_init', 'vf_socle_routes_contact' );

/**
 * Réception d'un message.
 *
 * @param WP_REST_Request $r Requête.
 * @return WP_REST_Response|WP_Error
 */
function vf_socle_recevoir_contact( WP_REST_Request $r ) {
	$refus = new WP_Error( 'refus', 'L’envoi n’a pas abouti. Rechargez la page puis réessayez, ou appelez le 04 74 96 00 00.', array( 'status' => 400 ) );

	// 1. Champ piège : un humain ne le voit pas, un robot le remplit. On fait semblant d'accepter.
	if ( '' !== trim( (string) $r->get_param( 'site_web' ) ) ) {
		return rest_ensure_response( array( 'ok' => true ) );
	}

	// 2. Jeton signé : au moins 3 secondes et au plus 6 heures entre l'affichage et l'envoi.
	$jeton = explode( '.', (string) $r->get_param( 'jeton' ) );
	if ( 2 !== count( $jeton ) || ! hash_equals( hash_hmac( 'sha256', $jeton[0], wp_salt( 'nonce' ) ), $jeton[1] ) ) {
		return $refus;
	}
	$age = time() - (int) $jeton[0];
	if ( $age < 3 || $age > 6 * HOUR_IN_SECONDS ) {
		return $refus;
	}

	// 3. Limite : 5 messages par tranche de 15 minutes et par adresse IP (empreinte, jamais l'IP en clair).
	$ip    = isset( $_SERVER['REMOTE_ADDR'] ) ? sanitize_text_field( wp_unslash( $_SERVER['REMOTE_ADDR'] ) ) : '';
	$cle   = 'vf_contact_' . substr( hash_hmac( 'sha256', $ip, wp_salt() ), 0, 20 );
	$envois = (int) get_transient( $cle );
	if ( $envois >= 5 ) {
		return new WP_Error( 'limite', 'Vous avez envoyé plusieurs messages en peu de temps. Merci de patienter un quart d’heure.', array( 'status' => 429 ) );
	}

	// 4. Destinataire et modèle lus dans la page elle-même : impossible d'envoyer à une adresse choisie par le visiteur.
	$page = get_post( (int) $r->get_param( 'page' ) );
	if ( ! $page || 'publish' !== $page->post_status ) {
		return $refus;
	}
	$bloc = null;
	foreach ( parse_blocks( $page->post_content ) as $b ) {
		if ( 'vf/formulaire-contact' === $b['blockName'] ) {
			$bloc = $b;
			break;
		}
	}
	if ( ! $bloc ) {
		return $refus;
	}
	$services = vf_socle_contact_services( $bloc['attrs']['destinataires'] ?? array() );
	$index    = (int) $r->get_param( 'service' );
	if ( ! isset( $services[ $index ] ) ) {
		return $refus;
	}
	$service     = $services[ $index ];
	$signalement = 'signalement' === ( $bloc['attrs']['modele'] ?? 'contact' );
	$candidature = 'candidature' === ( $bloc['attrs']['modele'] ?? 'contact' );

	// 5. Données.
	$nom      = sanitize_text_field( (string) $r->get_param( 'nom' ) );
	$courriel = sanitize_email( (string) $r->get_param( 'courriel' ) );
	$tel      = sanitize_text_field( (string) $r->get_param( 'telephone' ) );
	$lieu     = $signalement ? sanitize_text_field( (string) $r->get_param( 'lieu' ) ) : '';
	$message  = sanitize_textarea_field( (string) $r->get_param( 'message' ) );
	$accord   = (bool) $r->get_param( 'accord' );
	// Signalement : pas de champ « objet », il est rédigé à partir de la nature et du lieu.
	$objet = $signalement
		? ( $lieu ? 'Signalement : ' . $service['libelle'] . ' (' . mb_substr( $lieu, 0, 120 ) . ')' : '' )
		: sanitize_text_field( (string) $r->get_param( 'objet' ) );
	if ( $candidature && $objet ) {
		$objet = 'Candidature : ' . $objet;
	}
	// Candidature : le message est facultatif (la lettre de motivation peut être jointe).
	if ( ! $nom || ! is_email( $courriel ) || ! $objet || ( ! $message && ! $candidature ) || ! $accord ) {
		return new WP_Error( 'champs', 'Certains champs obligatoires sont vides ou incorrects.', array( 'status' => 400 ) );
	}
	if ( mb_strlen( $message ) > 5000 || mb_strlen( $nom . $objet . $lieu ) > 600 ) {
		return new WP_Error( 'champs', 'Votre message est trop long (5 000 caractères au plus).', array( 'status' => 400 ) );
	}

	// 5 bis. Pièces jointes (candidature seulement) : vérifiées avant tout enregistrement.
	$pieces = array();
	if ( $candidature ) {
		$fichiers = $r->get_file_params();
		foreach ( array( 'cv' => array( 'Le CV', true ), 'lettre' => array( 'La lettre de motivation', false ) ) as $champ => $regle ) {
			$piece = vf_socle_piece_verifier( $fichiers[ $champ ] ?? null, $regle[0], $regle[1] );
			if ( is_wp_error( $piece ) ) {
				return $piece;
			}
			if ( $piece ) {
				$piece['champ'] = $champ;
				$pieces[]       = $piece;
			}
		}
	}

	// 6. Conservation dans l'admin.
	$id = wp_insert_post(
		array(
			'post_type'    => 'vf_message',
			'post_status'  => 'private',
			'post_title'   => wp_slash( $objet ),
			'post_content' => wp_slash( $message ),
		),
		true
	);
	if ( ! is_wp_error( $id ) ) {
		update_post_meta( $id, 'vf_nom', $nom );
		update_post_meta( $id, 'vf_courriel', $courriel );
		update_post_meta( $id, 'vf_tel', $tel );
		update_post_meta( $id, 'vf_service', $service['libelle'] );
		update_post_meta( $id, 'vf_page', $page->ID );
		if ( $signalement ) {
			update_post_meta( $id, 'vf_lieu', $lieu );
		}
	}

	// 6 bis. Rangement des pièces jointes dans le dossier fermé, sous un nom tiré au hasard.
	$jointes  = array(); // Nom lisible => chemin, pour le courriel.
	$gardees  = array(); // Méta du message.
	$dossier  = $pieces && ! is_wp_error( $id ) ? vf_socle_pieces_dossier() : '';
	$nom_fich = sanitize_file_name( remove_accents( $nom ) );
	foreach ( $pieces as $piece ) {
		$lisible = ( 'cv' === $piece['champ'] ? 'CV' : 'Lettre-de-motivation' ) . '-' . ( $nom_fich ? $nom_fich : 'candidat' ) . '.' . $piece['ext'];
		$chemin  = $piece['tmp'];
		if ( $dossier ) {
			$fichier = bin2hex( random_bytes( 20 ) ) . '.piece';
			if ( move_uploaded_file( $piece['tmp'], $dossier . '/' . $fichier ) ) {
				$chemin    = $dossier . '/' . $fichier;
				$gardees[] = array(
					'champ'   => $piece['champ'],
					'nom'     => $lisible,
					'origine' => $piece['nom'],
					'fichier' => $fichier,
					'type'    => $piece['type'],
					'poids'   => $piece['poids'],
				);
			}
		}
		$jointes[ $lisible ] = $chemin;
	}
	if ( $gardees ) {
		update_post_meta( $id, 'vf_pieces', $gardees );
	}

	// 7. Envoi au service, avec « Répondre » directement au visiteur.
	$corps  = "Nouveau message reçu depuis le site (page « " . get_the_title( $page ) . " »).\n\n";
	if ( $signalement ) {
		$corps .= "Nature du signalement : {$service['libelle']}\nLieu concerné : {$lieu}\nNom : {$nom}\nCourriel : {$courriel}\n" . ( $tel ? "Téléphone : {$tel}\n" : '' ) . "\n{$message}\n\n";
	} else {
		$corps .= "Service : {$service['libelle']}\nNom : {$nom}\nCourriel : {$courriel}\n" . ( $tel ? "Téléphone : {$tel}\n" : '' ) . "Objet : {$objet}\n\n{$message}\n\n";
	}
	if ( $jointes ) {
		$corps .= 'Pièces jointes à ce courriel : ' . implode( ', ', array_keys( $jointes ) ) . ".\n\n";
	}
	$corps .= "Pour répondre, utilisez simplement « Répondre » dans votre messagerie.\n";
	if ( ! is_wp_error( $id ) ) {
		$corps .= 'Message conservé dans l’admin : ' . admin_url( 'post.php?post=' . $id . '&action=edit' ) . "\n";
	}
	$nom_entete = str_replace( array( "\r", "\n", '"', '<', '>' ), '', $nom );
	$envoye     = wp_mail(
		$service['courriel'],
		'[Site de la ville] ' . $objet,
		$corps,
		array( 'Reply-To: "' . $nom_entete . '" <' . $courriel . '>' ),
		$jointes
	);
	if ( ! is_wp_error( $id ) ) {
		update_post_meta( $id, 'vf_envoye', $envoye ? 1 : 0 );
	}
	set_transient( $cle, $envois + 1, 15 * MINUTE_IN_SECONDS );

	if ( ! $envoye && is_wp_error( $id ) ) {
		return new WP_Error( 'envoi', 'L’envoi n’a pas abouti. Réessayez plus tard ou appelez le 04 74 96 00 00.', array( 'status' => 500 ) );
	}
	return rest_ensure_response( array( 'ok' => true ) );
}

/**
 * Admin : colonnes de la liste des messages.
 */
add_filter(
	'manage_vf_message_posts_columns',
	static function () {
		return array(
			'cb'         => '<input type="checkbox">',
			'title'      => 'Objet',
			'vf_nom'     => 'Expéditeur',
			'vf_service' => 'Service',
			'vf_envoye'  => 'Courriel',
			'date'       => 'Reçu le',
		);
	}
);
add_action(
	'manage_vf_message_posts_custom_column',
	static function ( $colonne, $id ) {
		if ( 'vf_nom' === $colonne ) {
			echo esc_html( get_post_meta( $id, 'vf_nom', true ) ) . '<br><a href="mailto:' . esc_attr( get_post_meta( $id, 'vf_courriel', true ) ) . '">' . esc_html( get_post_meta( $id, 'vf_courriel', true ) ) . '</a>';
		} elseif ( 'vf_service' === $colonne ) {
			echo esc_html( get_post_meta( $id, 'vf_service', true ) );
			$pieces = get_post_meta( $id, 'vf_pieces', true );
			if ( is_array( $pieces ) && $pieces ) {
				echo '<br>' . esc_html( 1 === count( $pieces ) ? '1 pièce jointe' : count( $pieces ) . ' pièces jointes' );
			}
		} elseif ( 'vf_envoye' === $colonne ) {
			echo get_post_meta( $id, 'vf_envoye', true ) ? 'Transmis' : '<strong>Non transmis</strong>';
		}
	},
	10,
	2
);

/**
 * Admin : lecture d'un message (sous le titre, en lecture seule).
 */
add_action(
	'edit_form_after_title',
	static function ( $post ) {
		if ( 'vf_message' !== $post->post_type ) {
			return;
		}
		$m = static function ( $k ) use ( $post ) {
			return (string) get_post_meta( $post->ID, $k, true );
		};
		echo '<div class="postbox" style="margin-top:16px;padding:16px 20px">';
		if ( '' !== $m( 'vf_lieu' ) ) {
			echo '<p><strong>Nature du signalement :</strong> ' . esc_html( $m( 'vf_service' ) ) . '</p>';
			echo '<p><strong>Lieu concerné :</strong> ' . esc_html( $m( 'vf_lieu' ) ) . '</p>';
		} else {
			echo '<p><strong>Service :</strong> ' . esc_html( $m( 'vf_service' ) ) . '</p>';
		}
		echo '<p><strong>Expéditeur :</strong> ' . esc_html( $m( 'vf_nom' ) ) . ' (<a href="mailto:' . esc_attr( $m( 'vf_courriel' ) ) . '?subject=' . rawurlencode( 'Re : ' . $post->post_title ) . '">' . esc_html( $m( 'vf_courriel' ) ) . '</a>)' . ( $m( 'vf_tel' ) ? ', ' . esc_html( $m( 'vf_tel' ) ) : '' ) . '</p>';
		if ( $m( 'vf_page' ) ) {
			echo '<p><strong>Envoyé depuis :</strong> <a href="' . esc_url( get_permalink( (int) $m( 'vf_page' ) ) ) . '">' . esc_html( get_the_title( (int) $m( 'vf_page' ) ) ) . '</a></p>';
		}
		echo '<p><strong>Courriel au service :</strong> ' . ( $m( 'vf_envoye' ) ? 'transmis' : 'non transmis (vérifier la configuration d’envoi des courriels)' ) . '</p>';
		$pieces = get_post_meta( $post->ID, 'vf_pieces', true );
		if ( is_array( $pieces ) && $pieces ) {
			echo '<p><strong>Pièces jointes :</strong></p><ul style="margin:0 0 12px 18px;list-style:disc">';
			foreach ( $pieces as $n => $piece ) {
				$libelle = esc_html( $piece['nom'] ) . ' (' . esc_html( vf_socle_piece_poids( $piece['poids'] ) ) . ')';
				if ( vf_socle_piece_chemin( $piece ) ) {
					$url = wp_nonce_url( admin_url( 'admin-post.php?action=vf_piece&message=' . $post->ID . '&n=' . (int) $n ), 'vf_piece_' . $post->ID );
					echo '<li><a href="' . esc_url( $url ) . '">Télécharger ' . $libelle . '</a></li>'; // phpcs:ignore WordPress.Security.EscapeOutput
				} else {
					echo '<li>' . $libelle . ' : fichier absent du serveur</li>'; // phpcs:ignore WordPress.Security.EscapeOutput
				}
			}
			echo '</ul><p class="description">Ces fichiers viennent d’un visiteur : ne les ouvrez que s’ils correspondent à une candidature attendue, et n’activez jamais les macros d’un document Word.</p>';
		}
		echo '<hr><div style="white-space:pre-wrap;font-size:15px;line-height:1.6">' . esc_html( $post->post_content ) . '</div>';
		echo '<p class="description" style="margin-top:16px">Ce message sera supprimé automatiquement 12 mois après sa réception (RGPD).</p></div>';
	}
);

/**
 * Admin : téléchargement d'une pièce jointe. Réservé aux comptes qui peuvent ouvrir le message,
 * lien signé (jeton anti-falsification), fichier toujours proposé en téléchargement, jamais affiché.
 */
function vf_socle_piece_telecharger() {
	$id = isset( $_GET['message'] ) ? (int) $_GET['message'] : 0;
	$n  = isset( $_GET['n'] ) ? (int) $_GET['n'] : -1;
	check_admin_referer( 'vf_piece_' . $id );
	if ( ! $id || 'vf_message' !== get_post_type( $id ) || ! current_user_can( 'edit_post', $id ) ) {
		wp_die( 'Vous n’avez pas le droit de télécharger ce fichier.', '', array( 'response' => 403 ) );
	}
	$pieces = get_post_meta( $id, 'vf_pieces', true );
	$piece  = is_array( $pieces ) && isset( $pieces[ $n ] ) ? $pieces[ $n ] : null;
	$chemin = $piece ? vf_socle_piece_chemin( $piece ) : '';
	$types  = vf_socle_pieces_formats();
	if ( ! $chemin || ! in_array( $piece['type'], $types, true ) ) {
		wp_die( 'Ce fichier n’existe plus sur le serveur.', '', array( 'response' => 404 ) );
	}
	nocache_headers();
	header( 'Content-Type: ' . $piece['type'] );
	header( 'Content-Disposition: attachment; filename="' . sanitize_file_name( $piece['nom'] ) . '"' );
	header( 'Content-Length: ' . filesize( $chemin ) );
	header( 'X-Content-Type-Options: nosniff' );
	while ( ob_get_level() ) {
		ob_end_clean();
	}
	readfile( $chemin ); // phpcs:ignore WordPress.WP.AlternativeFunctions
	exit;
}
add_action( 'admin_post_vf_piece', 'vf_socle_piece_telecharger' );

/**
 * Suppression des pièces jointes en même temps que le message (suppression manuelle ou purge des 12 mois).
 *
 * @param int $id Identifiant du contenu supprimé.
 */
function vf_socle_pieces_supprimer( $id ) {
	if ( 'vf_message' !== get_post_type( $id ) ) {
		return;
	}
	$pieces = get_post_meta( $id, 'vf_pieces', true );
	foreach ( is_array( $pieces ) ? $pieces : array() as $piece ) {
		$chemin = vf_socle_piece_chemin( $piece );
		if ( $chemin ) {
			wp_delete_file( $chemin );
		}
	}
}
add_action( 'before_delete_post', 'vf_socle_pieces_supprimer' );

/**
 * RGPD : suppression quotidienne des messages de plus de 12 mois.
 */
function vf_socle_purge_messages() {
	$vieux = get_posts(
		array(
			'post_type'      => 'vf_message',
			'post_status'    => 'any',
			'posts_per_page' => 200,
			'fields'         => 'ids',
			'date_query'     => array( array( 'before' => '12 months ago' ) ),
		)
	);
	foreach ( $vieux as $id ) {
		wp_delete_post( $id, true );
	}
}
add_action( 'vf_socle_purge_messages', 'vf_socle_purge_messages' );
add_action(
	'init',
	static function () {
		if ( ! wp_next_scheduled( 'vf_socle_purge_messages' ) ) {
			wp_schedule_event( time() + HOUR_IN_SECONDS, 'daily', 'vf_socle_purge_messages' );
		}
	}
);
