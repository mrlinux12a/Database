-- tee a pressare con un diametro che contiene 16
SELECT m.catalogo, m.cod_fornitore, m.nomev1,
       (SELECT string_agg(x.chiave || '=' || x.valore, '; ' ORDER BY x.chiave) FROM materiale_attributo x
         WHERE x.codice = m.codice AND x.chiave IN ('diametro','tipo_base','pressione','materiale','fluidi','tipo_raccordo','compatibilita')) AS attr
FROM materiale m JOIN famiglia f ON f.id = m.famiglia_id
WHERE f.nome = 'Tee a pressare'
  AND EXISTS (SELECT 1 FROM materiale_attributo x WHERE x.codice = m.codice AND x.chiave = 'diametro' AND x.valore ~ '(^|\D)16(\D|$)')
ORDER BY m.catalogo, m.nomev1;
-- quanti tee a pressare per catalogo e per pressione
SELECT m.catalogo, count(*), count(*) FILTER (WHERE EXISTS (SELECT 1 FROM materiale_attributo x WHERE x.codice = m.codice AND x.chiave='pressione')) AS con_pressione
FROM materiale m JOIN famiglia f ON f.id = m.famiglia_id WHERE f.nome = 'Tee a pressare' GROUP BY 1 ORDER BY 2 DESC
