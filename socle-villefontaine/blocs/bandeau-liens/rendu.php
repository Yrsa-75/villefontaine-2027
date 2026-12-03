<?php
/**
 * Bloc « Bandeau de liens » : 2 à 4 pavés (icône, titre, précision) dans un bandeau arrondi.
 * Demande de Ju du 03/12/2026 pour l'accueil : Théâtre, Cinéma, Médiathèque, Application.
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
$vf_fond  = 'clair' === ( $attributes['fond'] ?? 'nuit' ) ? 'clair' : 'nuit';
$vf_titre = trim( wp_strip_all_tags( (string) $attributes['titre'] ) );
?>
<section class="conteneur vf-bandeau-liens vf-bandeau-liens--<?php echo esc_attr( $vf_fond ); ?>" aria-labelledby="<?php echo esc_attr( $vf_id ); ?>">
<?php // Titre lu par les lecteurs d'écran seulement : il permet de se repérer dans la page (RGAA 9.1). ?>
<h2 id="<?php echo esc_attr( $vf_id ); ?>" class="visuellement-masque"><?php echo esc_html( '' !== $vf_titre ? $vf_titre : 'À découvrir aussi' ); ?></h2>
<ul class="vf-bandeau-liens__liste" style="--col: <?php echo (int) max( 2, count( $vf_liens ) ); ?>">
	<?php
	foreach ( array_values( $vf_liens ) as $vf_i => $vf_l ) :
		$vf_url    = trim( (string) $vf_l['url'] );
		$vf_detail = trim( (string) ( $vf_l['texte'] ?? '' ) );
		?>
	<li class="apparition" style="--delai: <?php echo esc_attr( number_format( $vf_i * 0.06, 2, '.', '' ) ); ?>s">
		<a href="<?php echo esc_url( $vf_url ); ?>"<?php echo vf_socle_attributs_lien( $vf_url ); // phpcs:ignore WordPress.Security.EscapeOutput ?>>
			<span class="vf-bandeau-liens__icone"><?php echo vf_socle_icone( ! empty( $vf_l['icone'] ) ? $vf_l['icone'] : 'fleche', 28, 1.7 ); // phpcs:ignore WordPress.Security.EscapeOutput ?></span>
			<span class="vf-bandeau-liens__texte">
				<span class="vf-bandeau-liens__titre"><?php echo esc_html( $vf_l['libelle'] ); ?><?php echo vf_socle_mention_lien( $vf_url ); // phpcs:ignore WordPress.Security.EscapeOutput ?></span>
				<?php if ( '' !== $vf_detail ) : ?><span class="vf-bandeau-liens__detail"><?php echo esc_html( $vf_detail ); ?></span><?php endif; ?>
			</span>
			<span class="vf-bandeau-liens__fleche" aria-hidden="true"><?php echo vf_socle_icone( 'fleche', 18, 2.2 ); // phpcs:ignore WordPress.Security.EscapeOutput ?></span>
		</a>
	</li>
	<?php endforeach; ?>
</ul>
</section>
