{{ config(materialized='view') }}

select
    id as repository_id,
    trim(name) as repository_name,
    trim(full_name) as repository_full_name,
    language as programming_language,
    stargazers_count as stars,
    forks_count as forks,
    open_issues_count as open_issues,
    owner,
    created_at,
    updated_at
from {{ source('raw', 'repositories') }}
