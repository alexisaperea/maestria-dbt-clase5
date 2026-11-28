{{ config(materialized='view') }}

select
    lower(trim(name)) as pokemon_name,
    trim(url) as pokemon_url,
    _airbyte_raw_id as record_id
from {{ source('raw', '_pokeapi_maestria') }}
