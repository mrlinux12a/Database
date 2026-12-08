SELECT count(DISTINCT x.valore) AS valori_diametro,
       count(DISTINCT x.valore) FILTER (WHERE x.valore ~ '(^|\D)16(\D|$)') AS valori_con_16,
       string_agg(DISTINCT x.valore, ' ; ') FILTER (WHERE x.valore ~ '(^|\D)16(\D|$)') AS quali
FROM materiale_attributo x JOIN materiale m USING (codice) JOIN famiglia f ON f.id = m.famiglia_id
WHERE f.nome = 'Tee a pressare' AND x.chiave = 'diametro';
SELECT x.valore, count(*) FROM materiale_attributo x JOIN materiale m USING (codice) JOIN famiglia f ON f.id = m.famiglia_id
WHERE f.nome = 'Tee a pressare' AND x.chiave = 'pressione' GROUP BY 1 ORDER BY 2 DESC
