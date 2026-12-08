# Extraits fixes des données ouvertes du Sénat

Fichiers Akoma Ntoso copiés sans modification depuis `https://www.senat.fr/akomantoso/`
(téléchargés le 2026-12-08) :

- `akn/tas24-124.akn.xml` : texte adopté définitivement (proposition de loi sur la justice
  des mineurs, NOR ANAT2412421L) ; alinéas imbriqués, texte cité, numéros répétés ;
- `akn/tas26-025.akn.xml` : texte adopté par le Sénat (désordres fonciers outre-mer, NOR
  SENA0002553L) ; alinéas « (Supprimé) ».

Source : Sénat, données ouvertes (data.senat.fr), licence de réutilisation du Sénat
(mention de la source et de la date de mise à jour). Les tests des dumps PostgreSQL
(`tests/test_pgdump.py`) utilisent un petit dump écrit dans le test lui-même.
