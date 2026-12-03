<?php
/**
 * Bloc « Bandeau de liens » : 2 à 4 pavés de couleur (icône, titre, précision) sur toute la largeur de l'écran.
 * Demande de Ju du 03/12/2026 pour l'accueil : Théâtre, Cinéma, Médiathèque, Application.
 * Chaque pavé a sa couleur ; la couleur du texte (clair ou foncé) est calculée pour rester lisible (RGAA 3.2).
 *
 * @package SocleVillefontaine
 *
 * @var array    $attributes Attributs du bloc.
 * @var string   $content    Contenu (vide).
 * @var WP_Block $block      Bloc.
 */

defined( 'ABSPATH' ) || exit;

// Seuls les pavés qui ont un titre et une adresse sont affichés, 4 au plus.
$vf_liens = array_slice(
	array_filter(
		(array) $attributes['liens'],
		static function ( $l ) {
			return ! empty( $l['libelle'] ) && ! empty( $l['url'] );
		}
	),
	0,
	4
);
if ( ! $vf_liens ) {
	if ( vf_socle_apercu_editeur() ) {
		echo '<p class="vf-vide">Bandeau de liens : ajoutez des pavés dans la colonne de droite.</p>';
	}
	return;
}
$vf_id    = wp_unique_id( 'bandeau-liens-' );
$vf_titre = trim( wp_strip_all_tags( (string) $attributes['titre'] ) );
// Couleurs de la charte, utilisées à tour de rôle quand un pavé n'a pas de couleur choisie.
$vf_charte = array( '#246170', '#A7C13C', '#0F2F37', '#5A7D1F' );
?>
<section class="vf-bandeau-liens" aria-labelledby="<?php echo esc_attr( $vf_id ); ?>">
<?php // Titre lu par les lecteurs d'écran seulement : il permet de se repérer dans la page (RGAA 9.1). ?>
<h2 id="<?php echo esc_attr( $vf_id ); ?>" class="visuellement-masque"><?php echo esc_html( '' !== $vf_titre ? $vf_titre : 'À découvrir aussi' ); ?></h2>
<ul class="vf-bandeau-liens__liste">
	<?php
	foreach ( array_values( $vf_liens ) as $vf_i => $vf_l ) :
		$vf_url     = trim( (string) $vf_l['url'] );
		$vf_detail  = trim( (string) ( $vf_l['texte'] ?? '' ) );
		$vf_icone   = ! empty( $vf_l['icone'] ) ? $vf_l['icone'] : 'fleche';
		$vf_couleur = sanitize_hex_color( (string) ( $vf_l['couleur'] ?? '' ) );
		if ( ! $vf_couleur ) {
			$vf_couleur = $vf_charte[ $vf_i % count( $vf_charte ) ];
		}
		$vf_externe = vf_socle_est_externe( $vf_url );
		?>
	<li style="--fond: <?php echo esc_attr( $vf_couleur ); ?>; --encre: <?php echo esc_attr( vf_socle_encre_sur( $vf_couleur ) ); ?>">
		<a href="<?php echo esc_url( $vf_url ); ?>"<?php echo vf_socle_attributs_lien( $vf_url ); // phpcs:ignore WordPress.Security.EscapeOutput ?>>
			<span class="vf-bandeau-liens__decor" aria-hidden="true"><?php echo vf_socle_icone( $vf_icone, 140, 1.1 ); // phpcs:ignore WordPress.Security.EscapeOutput ?></span>
			<span class="vf-bandeau-liens__contenu apparition" style="--delai: <?php echo esc_attr( number_format( $vf_i * 0.08, 2, '.', '' ) ); ?>s">
				<span class="vf-bandeau-liens__icone"><?php echo vf_socle_icone( $vf_icone, 30, 1.7 ); // phpcs:ignore WordPress.Security.EscapeOutput ?></span>
				<span class="vf-bandeau-liens__titre"><?php echo esc_html( $vf_l['libelle'] ); ?><?php echo vf_socle_mention_lien( $vf_url ); // phpcs:ignore WordPress.Security.EscapeOutput ?></span>
				<?php if ( '' !== $vf_detail ) : ?><span class="vf-bandeau-liens__detail"><?php echo esc_html( $vf_detail ); ?></span><?php endif; ?>
				<span class="vf-bandeau-liens__action<?php echo $vf_externe ? ' vf-bandeau-liens__action--externe' : ''; ?>" aria-hidden="true"><?php echo vf_socle_icone( 'fleche', 20, 2 ); // phpcs:ignore WordPress.Security.EscapeOutput ?></span>
			</span>
		</a>
	</li>
	<?php endforeach; ?>
</ul>
</section>
