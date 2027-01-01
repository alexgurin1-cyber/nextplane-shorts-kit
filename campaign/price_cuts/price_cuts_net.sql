-- Monthly PRICE CUTS set, NET version (2027-01-01, December 2026 edition). From mid-December 2026 the price history of many
-- dealer ads flips back and forth between two prices on the same listing (e.g. N220SR: 239,900 <-> 229,900 six times), so a raw
-- count of cut rows (price_cuts_families.sql) over-counts: Dec 689 raw vs 579 net, Cirrus 174 raw vs 121 net.
-- NET CUT = an ad whose last recorded price in the month is >= 1% below its price at the start of the month (last price before
-- the month, else the first old_price in the month). Distinct US airplanes per family. Change the generate_series bounds.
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
), months as (select generate_series('2026-10-01'::date,'2026-12-01','1 month')::date m),
lm as (
  select b.fam, b.tail, b.act, b.listing_id, mo.m,
    coalesce((select h.new_price from aircraft_price_history h where h.listing_id=b.listing_id and h.recorded_at < mo.m order by h.recorded_at desc, h.id desc limit 1),
             (select h.old_price from aircraft_price_history h where h.listing_id=b.listing_id and h.recorded_at >= mo.m and h.recorded_at < mo.m + interval '1 month' order by h.recorded_at, h.id limit 1)) p0,
    (select h.new_price from aircraft_price_history h where h.listing_id=b.listing_id and h.recorded_at >= mo.m and h.recorded_at < mo.m + interval '1 month' order by h.recorded_at desc, h.id desc limit 1) p1
  from base b cross join months mo
  where exists (select 1 from aircraft_price_history h where h.listing_id=b.listing_id and h.recorded_at >= mo.m and h.recorded_at < mo.m + interval '1 month')
), cut as (select * from lm where p1 <= p0*0.99 and p0 > 0)
select fam, m::text, count(distinct tail) net_cut from cut group by 1,2
union all select 'ALL', m::text, count(distinct tail) from cut group by 2
union all select fam||' for sale now with a last-month net cut', null, count(distinct tail) from cut where act and m=(select max(m) from months) group by 1
union all select 'ALL for sale now with a last-month net cut', null, count(distinct tail) from cut where act and m=(select max(m) from months)
union all select fam||' (for sale now)', null, count(distinct tail) from base where act group by 1
union all select 'ALL (for sale now)', null, count(distinct tail) from base where act
order by 1,2;
