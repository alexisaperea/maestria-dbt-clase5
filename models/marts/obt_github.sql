{{ config(materialized='table') }}

select
    repository_id,
    repository_name,
    repository_full_name,
    owner_name,
    language_clean,
    stars,
    forks,
    open_issues,
    popularity_score,
    created_at,
    updated_at,
    case
        when popularity_score >= 1000 then 'High'
        when popularity_score >= 100 then 'Medium'
        else 'Low'
    end as popularity_level
from {{ ref('int_github') }}
