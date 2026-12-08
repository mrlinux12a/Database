SELECT count(*) AS articoli, count(*) FILTER (WHERE famiglia_id IS NULL) AS senza_famiglia FROM materiale;
SELECT m.catalogo, count(*) FROM materiale m WHERE m.famiglia_id IS NULL GROUP BY 1 ORDER BY 2 DESC LIMIT 15;
SELECT f.nome, count(*) FROM materiale m JOIN famiglia f ON f.id = m.famiglia_id GROUP BY 1 ORDER BY 2 DESC LIMIT 5;
SELECT count(*) AS famiglie, count(*) FILTER (WHERE n < 5) AS sotto_5, count(*) FILTER (WHERE n >= 100) AS da_100
FROM (SELECT f.id, count(m.codice) n FROM famiglia f LEFT JOIN materiale m ON m.famiglia_id = f.id GROUP BY f.id HAVING count(m.codice) > 0) s
