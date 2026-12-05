select
    repository_id,
    popularity_score,
    popularity_level
from {{ ref('obt_github') }}
where popularity_score is null
   or popularity_level is distinct from
    case
        when popularity_score >= 1000 then 'High'
        when popularity_score >= 100 then 'Medium'
        else 'Low'
    end
