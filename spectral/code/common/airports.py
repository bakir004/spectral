"""JFK and LaGuardia ride counts for every taxi zone (all-day January 2025 trips).

For each zone, all inter-zone rides touching the zone are split into rides to or from
JFK, rides to or from LaGuardia, and all other rides.
"""

import numpy as np
import pandas as pd

from common import pipeline as p

JFK_ID = 132
LGA_ID = 138


def zone_airport_ratios() -> pd.DataFrame:
    _, zone_ids = p.load_zones_raw()
    lookup = pd.read_csv(p.ZONE_LOOKUP)
    zones = pd.DataFrame({"LocationID": zone_ids}).merge(lookup, on="LocationID", how="left")

    trips = p.load_trips()
    trips = trips[
        trips["PULocationID"].isin(zone_ids)
        & trips["DOLocationID"].isin(zone_ids)
        & (trips["PULocationID"] != trips["DOLocationID"])
    ].copy()

    outgoing = trips.groupby("PULocationID").size().rename("outgoing_total")
    incoming = trips.groupby("DOLocationID").size().rename("incoming_total")

    rows = []
    for zid in zone_ids:
        outgoing_total = int(outgoing.get(zid, 0))
        incoming_total = int(incoming.get(zid, 0))
        to_jfk = int(((trips["PULocationID"] == zid) & (trips["DOLocationID"] == JFK_ID)).sum()) if zid != JFK_ID else 0
        from_jfk = int(((trips["PULocationID"] == JFK_ID) & (trips["DOLocationID"] == zid)).sum()) if zid != JFK_ID else 0
        to_lga = int(((trips["PULocationID"] == zid) & (trips["DOLocationID"] == LGA_ID)).sum()) if zid != LGA_ID else 0
        from_lga = int(((trips["PULocationID"] == LGA_ID) & (trips["DOLocationID"] == zid)).sum()) if zid != LGA_ID else 0
        rows.append({
            "LocationID": zid,
            "total_touching": outgoing_total + incoming_total,
            "total_JFK": to_jfk + from_jfk,
            "total_LGA": to_lga + from_lga,
        })

    result = zones.merge(pd.DataFrame(rows), on="LocationID", how="left")
    result["airport_related_total"] = result["total_JFK"] + result["total_LGA"]
    result["jfk_share_of_airport"] = result["total_JFK"] / result["airport_related_total"].replace(0, np.nan)
    result["lga_share_of_airport"] = result["total_LGA"] / result["airport_related_total"].replace(0, np.nan)
    result["is_airport_zone"] = result["LocationID"].isin([JFK_ID, LGA_ID])
    return result.sort_values("airport_related_total", ascending=False)
