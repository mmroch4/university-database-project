from itertools import batched

import pandas

from seed.criterions import CRITERION_TYPES, CRITERIONS
from seed.models import (
    ISO,
    UDNP,
    AppliesTo,
    Country,
    Danger,
    Dossier,
    LocatedIn,
    Region,
    SecDate,
    Site,
    SiteName,
)
from seed.resolve import resolve_matches
from seed.sanitize import sanitize_row


def generate_models(df: pandas.DataFrame):
    models = {
        "SITE": [],
        "SITE_NAME": [],
        "DOSSIER": [],
        "DANGER": [],
        "SEC_DATE": [],
        "REGION": [],
        "COUNTRY": [],
        "UDNP": [],
        "ISO": [],
        "LOCATED_IN": [],
        "CRITERION_TYPE": [],
        "CRITERION": [],
        "APPLIES_TO": [],
    }

    for ct in CRITERION_TYPES:
        models["CRITERION_TYPE"].append(ct)

    for c in CRITERIONS.values():
        models["CRITERION"].append(c)

    region_id_counter = 1
    existing_regions = dict()

    country_id_counter = 1
    existing_countries = dict()

    # structures to resolve ambiguous country related attributes
    country_direct_region_match = dict()
    country_direct_UDNP_match = dict()
    country_direct_ISO_match = dict()
    country_to_resove_region_match = []
    country_to_resove_UDNP_match = []
    country_to_resove_ISO_match = []

    for _, row in df.iterrows():
        data = sanitize_row(row)

        # ensure rows are valid
        assert data["unique_number"] is not None
        assert data["name_en"] is not None
        assert data["short_description_en"] is not None
        assert data["date_inscribed"] is not None
        assert data["id_no"] is not None
        assert data["region_en"] is not None
        assert data["states_name_en"] is not None

        # create Site entity
        site = Site(
            data["unique_number"],
            # INFO: be careful because `name_en` is read as HTML
            data["name_en"],
            data["short_description_en"],
            data["latitude"],
            data["longitude"],
            data["area_hectares"],
            data["justification_en"],
            data["date_inscribed"],
        )
        models["SITE"].append(site)
        models["SITE_NAME"].append(SiteName(site.unique_number, site.sanitized_name))

        # create Dossier entity
        dossier = Dossier(
            site.unique_number,
            data["id_no"],
            data["rev_bis"],
        )
        models["DOSSIER"].append(dossier)

        # get all assigned regions to site
        raw_regions = [r.strip() for r in data["region_en"].split(",")]

        # the region names must be unique
        for region_name in raw_regions:
            if region_name not in existing_regions:
                region = Region(region_id_counter, region_name)

                existing_regions[region_name] = region_id_counter
                region_id_counter += 1

                models["REGION"].append(region)

        has_danger_periods = data["danger_list"] is not None

        if has_danger_periods:
            assert data["danger_list"] is not None

            # get all assigned site's danger periods
            raw_danger_periods = data["danger_list"].split()
            danger_period_id_counter = 1

            # since different danger periods come in the format: ´TYPE RANGE´
            for danger_period_type, danger_period_range in batched(
                raw_danger_periods, 2
            ):
                danger = Danger(
                    site.unique_number,
                    danger_period_id_counter,
                    danger_period_type,
                    danger_period_range,
                )

                danger_period_id_counter += 1

                models["DANGER"].append(danger)

        # secondary dates can be empty
        has_secondary_date = data["secondary_dates"] is not None

        if has_secondary_date:
            assert data["secondary_dates"] is not None

            raw_secondary_dates = data["secondary_dates"].split(",")

            for date in raw_secondary_dates:
                sec_date = SecDate(site.unique_number, date)

                models["SEC_DATE"].append(sec_date)

        # create the relation Criterion <-- APPLIES_TO --> Site
        for criterion_label, criterion in CRITERIONS.items():
            does_this_criterion_apply = data.get(criterion_label)

            if does_this_criterion_apply:
                applies_to = AppliesTo(criterion.id, site.unique_number)

                models["APPLIES_TO"].append(applies_to)

        raw_countries = [c.strip() for c in data["states_name_en"].split(",")]

        raw_UDNP = []
        if data["udnp_code"] is not None:
            raw_UDNP = [u.strip() for u in data["udnp_code"].split(",")]

        raw_ISO = []
        if data["iso_code"] is not None:
            raw_ISO = [i.strip() for i in data["iso_code"].split(",")]

        # each site must have at least one country
        # country names must be unique
        # each country must have ONE (exactly) region, UDNP, and ISO assigned

        is_direct_match = len(raw_countries) == 1

        if is_direct_match:
            # does not need to resolve matches

            country = raw_countries[0]
            region = raw_regions[0]

            if country in country_direct_region_match:
                # makes sure a country belongs to one region exactly
                assert country_direct_region_match[country] == region
            else:
                country_direct_region_match[country] = region

            if len(raw_UDNP):
                udnp = raw_UDNP[0]
                if country in country_direct_UDNP_match:
                    # makes sure a country has exactly one UDNP code
                    assert country_direct_UDNP_match[country] == udnp
                else:
                    country_direct_UDNP_match[country] = udnp

            if len(raw_ISO):
                iso = raw_ISO[0]
                if country in country_direct_ISO_match:
                    # makes sure a country has exactly one ISO code
                    assert country_direct_ISO_match[country] == iso
                else:
                    country_direct_ISO_match[country] = iso
        else:
            country_to_resove_region_match.append(
                [set(raw_countries), set(raw_regions)]
            )

            if len(raw_ISO):
                country_to_resove_ISO_match.append([set(raw_countries), set(raw_ISO)])

            if len(raw_UDNP):
                country_to_resove_UDNP_match.append([set(raw_countries), set(raw_UDNP)])

        for country_name in raw_countries:
            if country_name in existing_countries:
                selected_country_id = existing_countries[country_name]
            else:
                country = Country(country_id_counter, country_name, None)

                existing_countries[country_name] = country_id_counter
                selected_country_id = country_id_counter

                models["COUNTRY"].append(country)
                country_id_counter += 1

            located_in = LocatedIn(site.unique_number, selected_country_id)

            models["LOCATED_IN"].append(located_in)

    resolve_matches(country_direct_region_match, country_to_resove_region_match, allow_batch_assignments=True)
    resolve_matches(country_direct_ISO_match, country_to_resove_ISO_match)
    resolve_matches(country_direct_UDNP_match, country_to_resove_UDNP_match)

    # fix resolved country data
    for country in models["COUNTRY"]:
        country.region = existing_regions[country_direct_region_match[country.name]]

        if country.name in country_direct_ISO_match:
            iso = ISO(country.id, country_direct_ISO_match[country.name])
            models["ISO"].append(iso)

        if country.name in country_direct_UDNP_match:
            udnp = UDNP(country.id, country_direct_UDNP_match[country.name])

            models["UDNP"].append(udnp)

    return models
