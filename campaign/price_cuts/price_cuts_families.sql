-- Monthly PRICE CUTS set, single-engine piston families (segment rule 2026-11-03). Distinct US airplanes with a >=1% cut per
-- month for ALL single-engine pistons and each priority family, plus live counts. Replace the two dates: m0 = first day of the
-- month three months back, m1 = first day of the current month.
with base as (
  select al.listing_id, coalesce(al.registration, al.listing_id::text) tail, al.is_active_listing act,
   case when al.make ilike 'cirrus' and al.model_family ~* 'SR2' then 'cirrus'
        when al.make ilike 'cessna' and al.model_family ~ '(^|[^0-9])1(72|82)' then 'c172_182'
        when al.make ilike 'piper' and al.model_family ~* '^PA28|PA-28|CHARGER|CHEROKEE 6|LANCE|SARATOGA|6XT|PA-32|MALIBU|MIRAGE|MATRIX|M350' then 'piper_singles'
        when al.make ilike '%beech%' and al.model_family ~* 'bonanza|^A36|^G36|^F33|^V35|^35|^33|^36' then 'bonanza'
        when al.make ilike '%mooney%' then 'mooney'
        when al.make ilike '%diamond%' then 'diamond' else 'other' end fam
  from analytics_listings al join aircraft_listings l on l.listing_id = al.listing_id
  where al.category = 'piston_single'
    and al.model_family !~* 'CITATION|JET|M500|M600|M700|MERIDIAN|TBM|PC-12|CARAVAN|KODIAK|TURBINE'
    and (coalesce(l.location_country,'') in ('US','USA','United States','United States of America')
         or (l.location_country is null and al.registration ~ '^N'))
), c as (
  select b.fam, b.tail, date_trunc('month', h.recorded_at)::date m
  from aircraft_price_history h join base b on b.listing_id = h.listing_id
  where h.new_price < h.old_price and h.change_pct <= -1
    and h.recorded_at >= '2026-09-01' and h.recorded_at < '2026-12-01'
)
select fam, m, count(distinct tail) airplanes_cut from c group by 1,2
union all select 'ALL', m, count(distinct tail) from c group by 2
union all select fam || ' (for sale now)', null, count(distinct tail) from base where act group by 1
union all select 'ALL (for sale now)', null, count(distinct tail) from base where act
order by 1,2;
