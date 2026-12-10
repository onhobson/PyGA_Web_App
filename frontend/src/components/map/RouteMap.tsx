
import { useEffect, useMemo, useRef } from "react";
import MapGL, { Layer, Marker, NavigationControl, Source } from "react-map-gl/maplibre";
import type { LayerProps, MapRef } from "react-map-gl/maplibre";
import 'maplibre-gl/dist/maplibre-gl.css';

import type { OptimizationLocation } from "../../types/optimization";

type Position = [number, number];

export type LineFeature = {
    type: "Feature";
    properties: Record<string, never>;
    geometry: {
        type: "LineString";
        coordinates: Position[];
    };
};

type RouteMapProps = {
    route: number[];
    locations: OptimizationLocation[];
    route_geo: LineFeature | null;
};

const provisionalRouteLayer: LayerProps = {
    id: "provisional-route",
    type: "line",
    paint: {
        "line-color": "#2563eb",
        "line-width": 3,
        "line-dasharray": [2, 1],
    },
};

const completedRouteLayer: LayerProps = {
    id: "completed-route",
    type: "line",
    paint: {
        "line-color": "#2563eb",
        "line-width": 4,
    },
};

export default function RouteMap({
    route,
    locations,
    route_geo
}: RouteMapProps) {
    const mapRef = useRef<MapRef>(null);

    /** Maps location ID to location object */
    const locationsById = useMemo(
        () => new Map(locations.map((location) => [location.id, location])),
        [locations]
    );

    /** Creates a basic, straight-line route between each location in route order */
    const provisionalRoute = useMemo<LineFeature | null>(() => {
        // Use route to retrieve ordered coordinates (stored in Positions)
        const coordinates = route
            .map((id) => locationsById.get(id)?.coordinates)
            .filter((coordinate): coordinate is OptimizationLocation["coordinates"] =>
                coordinate !== undefined
            )
            .map(({ lng, lat }) => [lng, lat] as Position);

        if (coordinates.length < 2) {
            return null;
        }

        // GeoJSON shape
        return {
            type: "Feature",
            properties: {},
            geometry: {
                type: "LineString",
                coordinates,
            },
        };
    }, [locationsById, route]);

    /** Detailed route, built when route_geo state attribute is created */
    const completedRoute = useMemo(() => {
        if (route_geo === null) {
            return { data: null, error: null };
        }

        try {
            return { data: route_geo, error: null };
        } catch (error) {
            console.error("Unable to parse completed route geometry:", error);
            return {
                data: null,
                error: "The completed route geometry could not be displayed.",
            };
        }
    }, [route_geo]);

    /** Assigns bounds of map to fit locations */
    useEffect(() => {
        const map = mapRef.current;
        if (!map || locations.length === 0) {
            return;
        }

        // Center on single location point
        if (locations.length === 1) {
            const { lng, lat } = locations[0].coordinates;
            map.flyTo({ center: [lng, lat], zoom: 12, duration: 0 });
            return;
        }

        // Center between lng/lat bounds of all locations
        const longitudes = locations.map(({ coordinates }) => coordinates.lng);
        const latitudes = locations.map(({ coordinates }) => coordinates.lat);
        map.fitBounds(
            [
                [Math.min(...longitudes), Math.min(...latitudes)],
                [Math.max(...longitudes), Math.max(...latitudes)],
            ],
            { padding: 48, duration: 0 }
        );
    }, [locations]);

    const firstLocation = locations[0];
    const routeData = completedRoute.data ?? provisionalRoute;

    return (
        <div className="relative mt-3 flex-1 min-h-96 w-full overflow-hidden rounded-lg">
            <MapGL
                ref={mapRef}
                initialViewState={{
                    longitude: firstLocation?.coordinates.lng ?? 0,
                    latitude: firstLocation?.coordinates.lat ?? 0,
                    zoom: firstLocation ? 10 : 1,
                }}
                mapStyle="https://tiles.openfreemap.org/styles/liberty"
                style={{ width: "100%", height: "100%" }}
                attributionControl={false}
            >
                <NavigationControl position="top-right" />

                {routeData && (
                    <Source id="route" type="geojson" data={routeData}>
                        <Layer {...(completedRoute.data ? completedRouteLayer : provisionalRouteLayer)} />
                    </Source>
                )}

                {locations.map((location) => (
                    <Marker
                        key={location.id}
                        longitude={location.coordinates.lng}
                        latitude={location.coordinates.lat}
                        anchor="center"
                    >
                        <div
                            className="flex h-7 min-w-7 items-center justify-center rounded-full border-2 border-white bg-blue-700 px-1 text-xs font-bold text-white shadow-md"
                            title={`Location ${location.id}`}
                        >
                            {location.id}
                        </div>
                    </Marker>
                ))}
            </MapGL>

            {completedRoute.error && (
                <p className="absolute bottom-3 left-3 rounded bg-white px-3 py-2 text-sm text-red-700 shadow">
                    {completedRoute.error}
                </p>
            )}
        </div>
    )
}
