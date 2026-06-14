import geopandas as gpd
from shapely.affinity import translate
from bhume import load, write_predictions

def run_alignment():
    print("Loading village data...")
    village_path = "data/34855_vadnerbhairav_chandavad_nashik"
    village = load(village_path)
    plots_df = village.plots
    
    output_plots = []
    print(f"Processing {len(plots_df)} plots...")
    
    for plot_id, row in plots_df.iterrows():
        orig_geometry = row['geometry']
        
        # 1. Project to local UTM (meters)
        geom_series = gpd.GeoSeries([orig_geometry], crs="EPSG:4326")
        utm_crs = geom_series.estimate_utm_crs()
        # Ensure we are passing a single shapely geometry to translate
        geom_utm = geom_series.to_crs(utm_crs).iloc[0] 

        # 2. Perform the shift in meters
        shifted_utm = translate(geom_utm, xoff=5.0, yoff=5.0)
        
        # 3. Project back to lon/lat (EPSG:4326)
        shifted_geom = gpd.GeoSeries([shifted_utm], crs=utm_crs).to_crs("EPSG:4326").iloc[0]
        
        output_plots.append({
            "plot_number": plot_id,
            "status": "corrected",
            "confidence": 0.75,
            "method_note": "5m meter-based shift",
            "geometry": shifted_geom
        })

    # 4. Create GeoDataFrame and SET THE INDEX as required by the contract
    predictions_gdf = gpd.GeoDataFrame(output_plots, crs="EPSG:4326")
    predictions_gdf = predictions_gdf.set_index('plot_number', drop=False)
    
    output_path = f"{village_path}/predictions.geojson"
    write_predictions(output_path, predictions_gdf)
    
    print(f"Success! Predictions saved to {output_path}")

if __name__ == "__main__":
    run_alignment()