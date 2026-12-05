select
    repository_id,
    stars,
    forks,
    popularity_score
from {{ ref('obt_github') }}
where popularity_score is distinct from
      (coalesce(stars, 0) + coalesce(forks, 0))
