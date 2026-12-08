-- prodotti (catalogo + nomeV2) di Tee a pressare: quante varianti, quanti Ø diversi, un nome di esempio
SELECT m.catalogo, lower(m.nomev2) AS prodotto, count(*) AS varianti,
       count(DISTINCT x.valore) AS misure_diverse, min(m.nomev1) AS esempio
FROM materiale m JOIN famiglia f ON f.id = m.famiglia_id
LEFT JOIN materiale_attributo x ON x.codice = m.codice AND x.chiave = 'diametro'
WHERE f.nome = 'Tee a pressare'
GROUP BY 1, 2 ORDER BY 3 DESC
