from pathlib import Path

import geopandas as gpd
import matplotlib.pyplot as plt
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR.parent / "data"
ZONES_SHP = DATA_DIR / "taxi_zones" / "taxi_zones.shp"
ZONE_HOUR = BASE_DIR / "analysis_tables" / "k8_geo_decay" / "zone_hour_features_k8.csv"
CLUSTER_PROFILES = BASE_DIR / "analysis_tables" / "k8_geo_decay" / "cluster_hour_profiles_k8.csv"
OUTPUT_DIR = BASE_DIR / "k8_geo_decay_cluster_interpretation"

COLORS = {
    0: "#eb6f92",
    1: "#f6c177",
    2: "#ebbcba",
    3: "#31748f",
    4: "#9ccfd8",
    5: "#c4a7e7",
    6: "#6e6a86",
    7: "#908caa",
}

GROUPS = {
    "central_manhattan_core": [4],
    "airport_queens_gateway": [6],
    "upper_manhattan_bronx_residential": [0],
    "upper_manhattan_residential_edges": [2, 3, 5, 7],
    "small_transient_mixed": [1],
}

INTERPRETATIONS = {
    0: "Upper Manhattan / Bronx residential-inflow region. Supported by high residential dominance, low internal ratio, and top zones around Harlem, East Harlem, Mott Haven, and Bronx corridors.",
    1: "Small transient mixed cluster. It appears strongly only in some hours and is less stable/interpretable; it sometimes captures fragments of Midtown/airport-related flow.",
    2: "Upper Manhattan / residential edge cluster. It overlaps high-activity Manhattan residential-commercial edges such as Upper East Side, Clinton, Lincoln Square, and Times Square spillover.",
    3: "Upper East / Upper West residential-commercial corridor. It is residential-dominant but has strong taxi activity around UES/UWS and Midtown-adjacent zones.",
    4: "Central Manhattan functional core: business, tourism, nightlife, hotels, restaurants. Strongest evidence: highest activity, high internal ratio, high PLUTO business/office area, high nightlife-license count.",
    5: "Mixed residential/airport-adjacent transition cluster. It combines UES/UWS-style Manhattan demand with some JFK/Queens airport linkage in some hours.",
    6: "Airport / Queens transportation gateway. Top zones are JFK and LaGuardia, with Queens connector zones. Supported by airport dominance and positive outgoing divergence.",
    7: "Queens/Manhattan edge and LaGuardia-linked residential/commuter cluster. Strong late and morning shares; often includes LaGuardia and Upper Manhattan/UES-UWS related flow.",
}

GROUP_INTERPRETATIONS = {
    "central_manhattan_core": "Central Manhattan business/nightlife/tourism core.",
    "airport_queens_gateway": "Airport and Queens transportation gateway.",
    "upper_manhattan_bronx_residential": "Upper Manhattan / Bronx residential-inflow area.",
    "upper_manhattan_residential_edges": "Residential and commuter edge clusters around Upper Manhattan, UES/UWS, Brooklyn/Queens transitions. These are related and less cleanly separable than the central core or airport cluster.",
    "small_transient_mixed": "Small transient mixed cluster; not a strong standalone functional interpretation.",
}


def dominant_cluster_by_activity(zone_hour: pd.DataFrame) -> pd.DataFrame:
    active = zone_hour[zone_hour["cluster"] >= 0].copy()
    grouped = (
        active.groupby(["LocationID", "zone", "borough", "cluster"], as_index=False)["activity"]
        .sum()
        .sort_values(["LocationID", "activity"], ascending=[True, False])
    )
    dominant = grouped.drop_duplicates("LocationID")
    dominant = dominant.rename(columns={"cluster": "dominant_cluster", "activity": "dominant_cluster_activity"})
    total = active.groupby("LocationID", as_index=False)["activity"].sum().rename(columns={"activity": "total_activity"})
    dominant = dominant.merge(total, on="LocationID", how="left")
    dominant["dominant_cluster_share"] = dominant["dominant_cluster_activity"] / dominant["total_activity"]
    return dominant


def plot_cluster(zones, cluster_id, output):
    fig, ax = plt.subplots(figsize=(12, 12))
    zones.plot(ax=ax, color="#eeeeee", edgecolor="#777777", linewidth=0.20)
    subset = zones[zones["dominant_cluster"] == cluster_id]
    if len(subset) > 0:
        subset.plot(ax=ax, color=COLORS[cluster_id], edgecolor="#222222", linewidth=0.35)
    ax.set_title(f"k=8 geo-decay: dominant zones for cluster {cluster_id}", fontsize=14)
    ax.set_axis_off()
    plt.tight_layout()
    plt.savefig(output, dpi=300, bbox_inches="tight")
    plt.close(fig)


def plot_group(zones, name, cluster_ids, output):
    fig, ax = plt.subplots(figsize=(12, 12))
    zones.plot(ax=ax, color="#eeeeee", edgecolor="#777777", linewidth=0.20)
    for cid in cluster_ids:
        subset = zones[zones["dominant_cluster"] == cid]
        if len(subset) > 0:
            subset.plot(
                ax=ax, color=COLORS[cid], edgecolor="#222222", linewidth=0.35, label=f"Cluster {cid}"
            )
    ax.legend(title="Clusters", loc="lower left")
    ax.set_title(f"k=8 geo-decay group: {name.replace('_', ' ')}", fontsize=14)
    ax.set_axis_off()
    plt.tight_layout()
    plt.savefig(output, dpi=300, bbox_inches="tight")
    plt.close(fig)


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    zones = gpd.read_file(ZONES_SHP).to_crs(epsg=4326)
    zone_hour = pd.read_csv(ZONE_HOUR)
    profiles = pd.read_csv(CLUSTER_PROFILES)
    dominant = dominant_cluster_by_activity(zone_hour)
    zones = zones.merge(dominant[["LocationID", "dominant_cluster", "dominant_cluster_share", "total_activity"]], on="LocationID", how="left")

    for cid in sorted(COLORS):
        plot_cluster(zones, cid, OUTPUT_DIR / f"cluster_{cid}_dominant_zones.png")

    for name, cids in GROUPS.items():
        plot_group(zones, name, cids, OUTPUT_DIR / f"group_{name}.png")

    rows = []
    for cid in sorted(COLORS):
        p = profiles[profiles["cluster"] == cid]
        top_zones = (
            zone_hour[zone_hour["cluster"] == cid]
            .groupby(["LocationID", "zone", "borough"])["activity"]
            .sum()
            .sort_values(ascending=False)
            .head(10)
        )
        rows.append(f"## Cluster {cid}\n")
        rows.append(INTERPRETATIONS[cid] + "\n")
        rows.append(f"- Mean zones per hour: {p['zone_count'].mean():.1f}\n")
        rows.append(f"- Total activity: {p['activity'].sum():,.0f}\n")
        rows.append(f"- Mean internal ratio: {p['internal_ratio'].mean():.3f}\n")
        rows.append(f"- Mean divergence ratio: {p['divergence_ratio'].mean():.3f}\n")
        rows.append(f"- Mean nightlife licenses: {p['nightlife_license_count'].mean():,.0f}\n")
        rows.append(f"- Mean business dominance: {(p['business_area']/(p['business_area']+p['residential_area'])).mean():.3f}\n")
        rows.append("- Top zones by activity:\n")
        for (loc, zone, borough), val in top_zones.items():
            rows.append(f"  - {int(loc)} | {zone} | {borough}: {val:,.0f}\n")
        rows.append("\n")

    rows.append("# Suggested grouped interpretations\n\n")
    for name, cids in GROUPS.items():
        rows.append(f"## {name.replace('_', ' ').title()}\n")
        rows.append(f"Clusters: {', '.join(map(str, cids))}\n\n")
        rows.append(GROUP_INTERPRETATIONS[name] + "\n\n")

    (OUTPUT_DIR / "cluster_interpretations.md").write_text("".join(rows))
    dominant.to_csv(OUTPUT_DIR / "dominant_cluster_by_zone.csv", index=False)
    print(f"Saved cluster interpretation images and markdown to {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
