/* Bloc « Bandeau de liens » : pavés réglés dans la colonne de droite, aperçu au centre. */
(function (wp, vf) {
  'use strict';
  var el = vf.el, c = wp.components;
  wp.blocks.registerBlockType('vf/bandeau-liens', {
    edit: function (props) {
      return el(vf.Fragment, null,
        el(wp.blockEditor.InspectorControls, null,
          el(c.PanelBody, { title: 'Apparence' },
            el(c.SelectControl, { label: 'Fond du bandeau', value: props.attributes.fond, options: [{ value: 'nuit', label: 'Bleu nuit' }, { value: 'clair', label: 'Clair' }], onChange: function (v) { props.setAttributes({ fond: v }); }, __nextHasNoMarginBottom: true })
          ),
          el(c.PanelBody, { title: 'Titre (lu par les lecteurs d’écran)', initialOpen: false },
            vf.texte(props, 'titre', 'Titre de la zone', 'Ce titre n’est pas visible à l’écran, mais il aide les personnes aveugles à se repérer.')
          ),
          el(c.PanelBody, { title: 'Pavés (4 maximum)' },
            el('p', null, 'Un pavé sans titre ou sans adresse n’est pas affiché.'),
            vf.liste(props, 'liens', [
              { cle: 'libelle', libelle: 'Titre (court)' },
              { cle: 'texte', libelle: 'Précision (facultatif)' },
              { cle: 'url', libelle: 'Adresse du lien', type: 'url' },
              { cle: 'icone', libelle: 'Icône', type: 'icone' }
            ], { max: 4, nomElement: 'Pavé', ajouter: 'Ajouter un pavé' })
          )
        ),
        vf.apercu('vf/bandeau-liens', props, { vide: 'Ajoutez des pavés dans la colonne de droite.' })
      );
    },
    save: function () { return null; }
  });
})(window.wp, window.vfSocle);
