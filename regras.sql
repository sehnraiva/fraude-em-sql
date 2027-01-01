-- Aplica três regras de fraude em cada compra.
-- Cada regra devolve 1 (suspeita) ou 0 (normal).

WITH historico AS (
    SELECT
        id,
        valor,
        cidade,
        fraude,

        -- Quanto o cliente gastava em média nas 30 compras anteriores
        AVG(valor) OVER anteriores AS media_anterior,
        COUNT(*)   OVER anteriores AS compras_anteriores,

        -- Quantas compras ele fez nos últimos 10 minutos, contando esta
        COUNT(*) OVER (
            PARTITION BY cliente_id
            ORDER BY unixepoch(data_hora)
            RANGE BETWEEN 600 PRECEDING AND CURRENT ROW
        ) AS compras_em_10_min,

        -- Onde foi a compra anterior e há quanto tempo
        LAG(cidade) OVER por_cliente AS cidade_anterior,
        (unixepoch(data_hora) - LAG(unixepoch(data_hora)) OVER por_cliente) / 3600.0
            AS horas_desde_anterior
    FROM transacoes
    WINDOW
        por_cliente AS (PARTITION BY cliente_id ORDER BY data_hora, id),
        anteriores  AS (PARTITION BY cliente_id ORDER BY data_hora, id
                        ROWS BETWEEN 30 PRECEDING AND 1 PRECEDING)
)

SELECT
    id,
    valor,
    fraude,
    COALESCE(compras_anteriores >= 5 AND valor > 5 * media_anterior, 0) AS valor_alto,
    compras_em_10_min >= 4                                              AS rajada,
    COALESCE(cidade <> cidade_anterior AND horas_desde_anterior < 1, 0) AS duas_cidades
FROM historico
ORDER BY id;
