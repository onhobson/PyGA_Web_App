import type { OptimizationState } from "../../hooks/useOptimization";
import RouteMap from "./RouteMap";

type MapViewProps = {
    state: OptimizationState;
    isExpanded: boolean;
    className: string;
};


/**
 * Displays a MapLibre GL JS map component.
 * Draws waypoints for each location and route lines for route state or route_geo state, if not null.
 */
export default function MapView({
    state,
    isExpanded,
    className
}: MapViewProps) {

    return (
        <section className={`${className} flex flex-col rounded-xl border border-gray-200 bg-white p-4 text-gray-900 shadow-sm`}>
            <h2 className="text-lg font-semibold">Map</h2>
            <div 
                className={"flex flex-col flex-1 " + (isExpanded ? "visible" : "invisible pointer-events-none")}
            >
                <RouteMap
                    route={state.route}
                    locations={state.locations}
                    route_geo={state.route_geo}
                />
            </div>
        </section>
    )
}
