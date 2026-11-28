{{ config(materialized='view') }}

with repositories as (
    select * from {{ ref('stg_github') }}
)

select
    *,
    json_extract_string(owner, '$.login') as owner_name,
    coalesce(programming_language, 'Unknown') as language_clean,
    coalesce(stars, 0) + coalesce(forks, 0) as popularity_score
from repositories
