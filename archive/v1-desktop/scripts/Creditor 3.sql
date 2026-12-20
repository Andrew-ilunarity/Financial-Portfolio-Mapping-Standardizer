WITH import AS (
    SELECT 
        ROW_NUMBER() OVER (PARTITION BY filename) AS "№ п/п",
        dense_rank() over(order by filename asc) as "Лот",
        * EXCLUDE (filename)
    FROM read_csv_auto(
        ['{insert_file}'],
        decimal_separator = ',',
        filename = true,
        header = true,
        union_by_name = true
    )
),
namer AS (
    SELECT
        "Лот",
        "№ п/п",
        "Область реєстрації",
        TRY_CAST("Дата нарождения" AS DATE) AS "Дата_народження",
        "Стать" AS "Пол",
        TRY_CAST("Сума боргу" AS REAL) AS "Загальна сума боргу на дату звіту",
        TRY_CAST("Заборгованість по тілу (Body)" AS REAL) AS "Основний обов'язок (тіло)",
        0 AS "Тіло прострочене",
        TRY_CAST("Заборгованість по відсоткам (Percent)" AS REAL) AS "Проценти поточні",
        0 AS "Проценти прострочені",
        TRY_CAST("Пеня (підвищ.відсотки і  штраф)" AS REAL) AS "Штрафи/Пені/прострочення Проценти",
        TRY_CAST("Днів з моменту останньої виплати" AS INT) AS "У всіх оплат",
        TRY_CAST("Виплати від клиента" AS REAL) AS "Сума всіх оплат за кредитом",
         TRY_STRPTIME("Дата останньої виплати клієнта"::varchar, '%d.%m.%Y %H:%M')::date AS "Дата останнього платежу",
        TRY_CAST("Кіл-ть пролонгацій" AS INT) AS "Щомісячний дохід",
        TRY_CAST("Днів з моменту останньої виплати" AS INT) AS "Кількість днів прострочення на дату звіту",
        TRY_CAST("Сумма кредита" AS REAL) AS "Сума виданого кредиту"
    FROM import
),
filter AS (
    SELECT 
        "Лот",
        "№ п/п",
        CASE
            WHEN LOWER("Область реєстрації") LIKE '%він%' OR LOWER("Область реєстрації") LIKE '%vin%' OR LOWER("Область реєстрації") LIKE '%вин%' THEN 'Вінницька'
            WHEN LOWER("Область реєстрації") LIKE '%вол%' OR LOWER("Область реєстрації") LIKE '%vol%' THEN 'Волинська'
            WHEN LOWER("Область реєстрації") LIKE '%дніп%' OR LOWER("Область реєстрації") LIKE '%dnip%' OR LOWER("Область реєстрації") LIKE '%днеп%' THEN 'Дніпропетровська'
            WHEN LOWER("Область реєстрації") LIKE '%дон%' OR LOWER("Область реєстрації") LIKE '%don%' THEN 'Донецька'
            WHEN LOWER("Область реєстрації") LIKE '%житом%' OR LOWER("Область реєстрації") LIKE '%zhy%' THEN 'Житомирська'
            WHEN LOWER("Область реєстрації") LIKE '%зак%' OR LOWER("Область реєстрації") LIKE '%zak%' THEN 'Закарпатська'
            WHEN LOWER("Область реєстрації") LIKE '%зап%' OR LOWER("Область реєстрації") LIKE '%zap%' THEN 'Запорізька'
            WHEN LOWER("Область реєстрації") LIKE '%іван%' OR LOWER("Область реєстрації") LIKE '%ivan%' OR LOWER("Область реєстрації") LIKE '%иван%' THEN 'Івано-Франківська'
            WHEN LOWER("Область реєстрації") LIKE '%київс%' OR LOWER("Область реєстрації") LIKE '%kievs%' OR LOWER("Область реєстрації") LIKE '%kyivs%' THEN 'Київська'
            WHEN LOWER("Область реєстрації") LIKE '%кір%' OR LOWER("Область реєстрації") LIKE '%kir%' OR LOWER("Область реєстрації") LIKE '%кир%' THEN 'Кіровоградська'
            WHEN LOWER("Область реєстрації") LIKE '%луг%' OR LOWER("Область реєстрації") LIKE '%lug%' THEN 'Луганська'
            WHEN LOWER("Область реєстрації") LIKE '%льв%' OR LOWER("Область реєстрації") LIKE '%lvi%' THEN 'Львівська'
            WHEN LOWER("Область реєстрації") LIKE '%мик%' OR LOWER("Область реєстрації") LIKE '%myk%' OR LOWER("Область реєстрації") LIKE '%ник%' THEN 'Миколаївська'
            WHEN LOWER("Область реєстрації") LIKE '%одес%' OR LOWER("Область реєстрації") LIKE '%odes%' THEN 'Одеська'
            WHEN LOWER("Область реєстрації") LIKE '%полт%' OR LOWER("Область реєстрації") LIKE '%polt%' THEN 'Полтавська'
            WHEN LOWER("Область реєстрації") LIKE '%рів%' OR LOWER("Область реєстрації") LIKE '%riv%' OR LOWER("Область реєстрації") LIKE '%ров%' THEN 'Рівненська'
            WHEN LOWER("Область реєстрації") LIKE '%сум%' OR LOWER("Область реєстрації") LIKE '%sum%' THEN 'Сумська'
            WHEN LOWER("Область реєстрації") LIKE '%терн%' OR LOWER("Область реєстрації") LIKE '%ter%' THEN 'Тернопільська'
            WHEN LOWER("Область реєстрації") LIKE '%хар%' OR LOWER("Область реєстрації") LIKE '%har%' THEN 'Харківська'
            WHEN LOWER("Область реєстрації") LIKE '%херс%' OR LOWER("Область реєстрації") LIKE '%her%' THEN 'Херсонська'
            WHEN LOWER("Область реєстрації") LIKE '%хмел%' OR LOWER("Область реєстрації") LIKE '%hme%' THEN 'Хмельницька'
            WHEN LOWER("Область реєстрації") LIKE '%черк%' THEN 'Черкаська'
            WHEN LOWER("Область реєстрації") LIKE '%чернів%' OR LOWER("Область реєстрації") LIKE '%cherniv%' THEN 'Чернівецька'
            WHEN LOWER("Область реєстрації") LIKE '%черніг%' OR LOWER("Область реєстрації") LIKE '%chernig%' OR LOWER("Область реєстрації") LIKE '%черниг%' THEN 'Чернігівська'
            WHEN LOWER("Область реєстрації") LIKE '%кри%' OR LOWER("Область реєстрації") LIKE '%krym%' THEN 'Крим'
            WHEN LOWER("Область реєстрації") LIKE '%р-н%' THEN 'Київ'
            WHEN LOWER("Область реєстрації") LIKE '%київ%' OR LOWER("Область реєстрації") LIKE '%kiev%' OR LOWER("Область реєстрації") LIKE '%киев%' THEN 'Київ'
            WHEN "Область реєстрації" IS NULL OR LOWER(TRIM("Область реєстрації")) IN ('-', '', ' ') THEN '(не визначено)'
            ELSE "Область реєстрації"
        END AS "Область",
        CAST(DATEDIFF('month', "Дата_народження", CURRENT_DATE) / 12 AS INT) AS "Вік",
        CASE
            WHEN LOWER("Пол") LIKE '%f%' OR LOWER("Пол") LIKE '%ж%' THEN 'Ж'
            WHEN LOWER("Пол") LIKE '%м%' OR LOWER("Пол") LIKE '%m%' OR LOWER("Пол") LIKE '%ч%' THEN 'Ч'
            ELSE 'Не визначено'
        END AS "Стать",
        "Загальна сума боргу на дату звіту" AS "Борг",
        CASE
            WHEN "Основний обов'язок (тіло)" = 0 THEN "Тіло прострочене"
            ELSE "Основний обов'язок (тіло)"
        END AS "Тіло",
        COALESCE("Проценти поточні", 0) + COALESCE("Проценти прострочені", 0) AS "Відсоток",
        "Штрафи/Пені/прострочення Проценти" AS "Штрафи/Пені",
        CASE
            WHEN "У всіх оплат" IS NOT NULL AND "У всіх оплат" != 0 THEN 'Так'
            ELSE NULL
        END AS "Кількість оплат",
        "Сума всіх оплат за кредитом" AS "Сума сплат",
        "Дата останнього платежу" AS "Дата останьої сплати",
        CASE
            WHEN "Щомісячний дохід" > 0 THEN 'Так'
            ELSE NULL
        END AS "Доходність",
        COALESCE("Загальна сума боргу на дату звіту", 0) - COALESCE("Штрафи/Пені/прострочення Проценти", 0) AS "Борг без пені/штрафів",
        "Кількість днів прострочення на дату звіту" AS "DPD",
        "Сума виданого кредиту"
    FROM namer
)
SELECT 
    "№ п/п",
    "Лот",
    "Область",
    CASE
        WHEN "Область" IN ('Донецька','Херсонська', 'Луганська', 'Запорізька', 'Крим') THEN 'Так'
        ELSE NULL
    END AS "TOT",
    "Вік",
    CASE
        WHEN "Вік" >= 18 AND "Вік" <= 19 THEN '1.18-19'
        WHEN "Вік" >= 20 AND "Вік" < 25 THEN '2.20-25'
        WHEN "Вік" >= 25 AND "Вік" < 30 THEN '3.25-30'
        WHEN "Вік" >= 30 AND "Вік" < 35 THEN '4.30-35'
        WHEN "Вік" >= 35 AND "Вік" < 40 THEN '5.35-40'
        WHEN "Вік" >= 40 AND "Вік" < 45 THEN '6.40-45'
        WHEN "Вік" >= 45 AND "Вік" < 50 THEN '7.45-50'
        WHEN "Вік" >= 50 AND "Вік" < 55 THEN '8.50-55'
        WHEN "Вік" >= 55 AND "Вік" < 60 THEN '9.55-60'
        WHEN "Вік" >= 60 AND "Вік" < 65 THEN '10.60-65'
        ELSE '66+'
    END AS "Категорія віку",
    "Стать",
    CASE
        WHEN "Вік" > 60 AND "Стать" = 'Ж' THEN 'Так'
        WHEN "Вік" > 65 AND "Стать" = 'Ч' THEN 'Так'
        ELSE NULL
    END AS "Пенсіонер",
    "Борг",
    CASE
        WHEN "Борг" <= 1000 THEN '1.0-1k'
        WHEN "Борг" > 1000 AND "Борг" <= 2500 THEN '2.1-2.5k'
        WHEN "Борг" > 2500 AND "Борг" <= 5000 THEN '3.2.5-5k'
        WHEN "Борг" > 5000 AND "Борг" <= 10000 THEN '4.5-10k'
        WHEN "Борг" > 10000 AND "Борг" <= 20000 THEN '5.10-20k'
        WHEN "Борг" > 20000 AND "Борг" <= 40000 THEN '6.20-40k'
        WHEN "Борг" > 40000 AND "Борг" <= 80000 THEN '7.40-80k'
        WHEN "Борг" > 80000 AND "Борг" <= 125000 THEN '8.80-125k'
        ELSE '9.125k+'
    END AS "Категорія боргу",
    "Тіло",
    CASE
        WHEN "Тіло" = 0 THEN '1.0'
        WHEN "Тіло" <= 1000 THEN '2.0-1k'
        WHEN "Тіло" > 1000 AND "Тіло" <= 2500 THEN '3.1-2.5k'
        WHEN "Тіло" > 2500 AND "Тіло" <= 5000 THEN '4.2.5-5k'
        WHEN "Тіло" > 5000 AND "Тіло" <= 10000 THEN '5.5-10k'
        WHEN "Тіло" > 10000 AND "Тіло" <= 20000 THEN '6.10-20k'
        WHEN "Тіло" > 20000 AND "Тіло" <= 40000 THEN '7.20-40k'
        WHEN "Тіло" > 40000 AND "Тіло" <= 60000 THEN '8.40-60k'
        WHEN "Тіло" > 60000 AND "Тіло" <= 80000 THEN '9.60-80k'
        ELSE '10.80k+'
    END AS "Категорія тіла",
    CASE
        WHEN "Борг" = 0 OR "Борг" IS NULL THEN '1.0%'
        WHEN ("Тіло" / "Борг") = 0 THEN '1.0%'
        WHEN ("Тіло" / "Борг") <= 0.10 THEN '2.0-10%'
        WHEN ("Тіло" / "Борг") > 0.10 AND ("Тіло" / "Борг") <= 0.20 THEN '3.10-20%'
        WHEN ("Тіло" / "Борг") > 0.20 AND ("Тіло" / "Борг") <= 0.40 THEN '4.20-40%'
        WHEN ("Тіло" / "Борг") > 0.40 AND ("Тіло" / "Борг") <= 0.60 THEN '5.40-60%'
        WHEN ("Тіло" / "Борг") > 0.60 AND ("Тіло" / "Борг") <= 0.80 THEN '6.60-80%'
        WHEN ("Тіло" / "Борг") > 0.80 AND ("Тіло" / "Борг") <= 0.99 THEN '7.80-99%'
        ELSE '8.100%'
    END AS "% тіла від боргу",
    "DPD",
    "Відсоток",
    "Штрафи/Пені",
    "Кількість оплат",
    "Сума сплат",
    "Дата останьої сплати",
    "Доходність" AS "Пролонгації",
    "Борг без пені/штрафів",
    CASE
        WHEN "Тіло" > 5000 AND "Борг" > 10000 AND "Вік" <= 60 AND "Область" NOT IN ('Донецька','Херсонська', 'Луганська', 'Запорізька', 'Крим') THEN 'Так'
        ELSE NULL
    END AS "Потенеційно під суди",
    "Сума виданого кредиту"
FROM filter
ORDER BY "Лот" ASC, "№ п/п" ASC
